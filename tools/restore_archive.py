#!/usr/bin/env python3
"""Reassemble verified media bytes from the repository's transfer queue."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_GIT_FILE = 100 * 1024 * 1024
ALLOWED_TARGET_ROOTS = {"assets", "episodes", "projects", "archives", "production", "docs"}


def safe_path(value: str, *, part: bool = False) -> Path:
    rel = Path(value)
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        raise ValueError(f"Unsafe relative path: {value}")
    if part:
        if rel.parts[0] != ".archive-parts":
            raise ValueError(f"Part outside transfer directory: {value}")
    elif rel.parts[0] not in ALLOWED_TARGET_ROOTS:
        raise ValueError(f"Target outside media directories: {value}")
    target = ROOT / rel
    if not target.resolve().is_relative_to(ROOT):
        raise ValueError(f"Path leaves repository: {value}")
    return target


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def restore_batch(queue_file: Path) -> int:
    data = json.loads(queue_file.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        raise ValueError("Unsupported archive manifest schema")
    batch_id = data["batch_id"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", batch_id):
        raise ValueError("Unsafe batch identifier")
    reports = []
    consumed_parts = set()
    seen_targets = set()
    for entry in data["files"]:
        target = safe_path(entry["path"])
        if target in seen_targets:
            raise ValueError("Duplicate target in batch")
        seen_targets.add(target)
        expected_size = entry["size_bytes"]
        expected_sha = entry["sha256"]
        if not isinstance(expected_size, int) or not 0 <= expected_size < MAX_GIT_FILE:
            raise ValueError(f"File must be smaller than 100 MiB: {entry['path']}")
        if not re.fullmatch(r"[a-f0-9]{64}", expected_sha):
            raise ValueError("Invalid SHA-256")
        parts = [safe_path(p["path"], part=True) for p in entry["parts"]]
        for part, metadata in zip(parts, entry["parts"]):
            if part.stat().st_size != metadata["size_bytes"] or digest(part) != metadata["sha256"]:
                raise ValueError(f"Part checksum mismatch: {metadata['path']}")
        if target.exists():
            if target.stat().st_size != expected_size or digest(target) != expected_sha:
                raise ValueError(f"Refusing to overwrite different existing bytes: {entry['path']}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + ".assembling")
            with temporary.open("wb") as output:
                for part in parts:
                    with part.open("rb") as stream:
                        for block in iter(lambda: stream.read(1024 * 1024), b""):
                            output.write(block)
            if temporary.stat().st_size != expected_size or digest(temporary) != expected_sha:
                temporary.unlink(missing_ok=True)
                raise ValueError(f"Reassembled checksum mismatch: {entry['path']}")
            temporary.replace(target)
        consumed_parts.update(parts)
        reports.append({"path": entry["path"], "size_bytes": expected_size, "sha256": expected_sha,
                        "git_blob_sha": entry.get("git_blob_sha"), "status": "restored_and_verified"})
    report = {"schema_version": 1, "batch_id": batch_id, "status": "restored_and_verified", "files": reports}
    report_dir = ROOT / "production/manifests/restored"
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / f"{batch_id}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for part in consumed_parts:
        part.unlink()
        if not any(part.parent.iterdir()):
            part.parent.rmdir()
    queue_file.unlink()
    print(f"Restored {len(reports)} verified files for {batch_id}")
    return len(reports)


def main() -> None:
    queue = ROOT / ".archive-queue"
    count = sum(restore_batch(p) for p in sorted(queue.glob("*.json"))) if queue.exists() else 0
    print(f"Total restored files: {count}")


if __name__ == "__main__":
    main()
