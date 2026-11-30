#!/usr/bin/env python3
"""Reassemble verified media bytes from the repository's transfer queue."""
from __future__ import annotations

import hashlib
import gzip
import json
import os
import re
import shutil
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_GIT_FILE = 100 * 1024 * 1024
ALLOWED_TARGET_ROOTS = {"assets", "episodes", "projects", "archives", "production", "docs", "web"}
ALLOWED_SOURCE_HOSTS = {"d2ol7oe51mr4n9.cloudfront.net"}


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


def verify_file(path: Path, size: int, sha: str) -> None:
    if path.stat().st_size != size or digest(path) != sha:
        raise ValueError(f"Size or checksum mismatch: {path.relative_to(ROOT)}")


def bounded_copy(source, output, limit: int) -> int:
    count = 0
    for block in iter(lambda: source.read(1024 * 1024), b""):
        count += len(block)
        if count > limit:
            raise ValueError("Source exceeds the declared file size")
        output.write(block)
    return count


def materialize(entry: dict, target: Path) -> set[Path]:
    """Read public media or verified multipart bytes, optionally gzip compressed."""
    expected_size, expected_sha = entry["size_bytes"], entry["sha256"]
    parts = [safe_path(p["path"], part=True) for p in entry.get("parts", [])]
    for part, metadata in zip(parts, entry.get("parts", [])):
        verify_file(part, metadata["size_bytes"], metadata["sha256"])
    if target.exists():
        verify_file(target, expected_size, expected_sha)
        return set(parts)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".assembling")
    packed = target.with_name(target.name + ".transport")
    try:
        if "source_url" in entry:
            parsed = urllib.parse.urlsplit(entry["source_url"])
            if (parsed.scheme != "https" or parsed.hostname not in ALLOWED_SOURCE_HOSTS
                    or parsed.username or parsed.password or parsed.query or parsed.fragment):
                raise ValueError("Only known public CDN URLs without credentials are accepted")
            if parts or entry.get("compression"):
                raise ValueError("A CDN download cannot also use transfer parts")
            with urllib.request.urlopen(entry["source_url"], timeout=120) as source, temporary.open("wb") as output:
                final_url = urllib.parse.urlsplit(source.url)
                if final_url.scheme != "https" or final_url.hostname not in ALLOWED_SOURCE_HOSTS:
                    raise ValueError("Unexpected CDN redirect")
                bounded_copy(source, output, expected_size)
        else:
            if not parts:
                raise ValueError("No media source or transfer parts supplied")
            encoding = entry.get("compression", "none")
            if encoding not in {"none", "gzip"}:
                raise ValueError("Unsupported transfer compression")
            transport_limit = sum(p["size_bytes"] for p in entry["parts"])
            with (packed if encoding == "gzip" else temporary).open("wb") as output:
                for part in parts:
                    with part.open("rb") as source:
                        bounded_copy(source, output, transport_limit)
            if encoding == "gzip":
                with gzip.open(packed, "rb") as source, temporary.open("wb") as output:
                    bounded_copy(source, output, expected_size)
        verify_file(temporary, expected_size, expected_sha)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
        packed.unlink(missing_ok=True)
    return set(parts)


def publish_release(entry: dict, target: Path) -> dict:
    """Archive an oversized original ZIP as a native GitHub release asset."""
    release = entry["release"]
    tag = release["tag"]
    name = release["asset_name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", tag) or not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError("Unsafe release tag or filename")
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    if repository != "smokersklubs-dot/angle-mort":
        raise ValueError("Unexpected release repository")

    def gh(*args: str, check: bool = True):
        return subprocess.run(["gh", *args], text=True, capture_output=True, check=check)

    details = gh("api", f"repos/{repository}/releases/tags/{tag}", check=False)
    if details.returncode:
        gh("release", "create", tag, "--repo", repository,
           "--title", "ANGLE MORT — archives sources originales",
           "--notes", "Archives originales conservées avec empreintes SHA256 et sources extraites dans le dépôt.",
           "--latest=false")
        details = gh("api", f"repos/{repository}/releases/tags/{tag}")
    release_data = json.loads(details.stdout)
    matching = [a for a in release_data.get("assets", []) if a["name"] == name]
    if not matching:
        gh("release", "upload", tag, str(target), "--repo", repository)
        release_data = json.loads(gh("api", f"repos/{repository}/releases/tags/{tag}").stdout)
        matching = [a for a in release_data.get("assets", []) if a["name"] == name]
    if len(matching) != 1:
        raise ValueError("Expected one release asset")
    asset = matching[0]
    if asset["size"] != entry["size_bytes"]:
        raise ValueError("Release asset size mismatch")
    remote_digest = asset.get("digest")
    if remote_digest:
        if remote_digest != "sha256:" + entry["sha256"]:
            raise ValueError("Release asset digest mismatch")
    else:
        verification = target.parent / "release-verification"
        verification.mkdir(exist_ok=True)
        gh("release", "download", tag, "--repo", repository, "--pattern", name,
           "--dir", str(verification), "--clobber")
        verify_file(verification / name, entry["size_bytes"], entry["sha256"])
        shutil.rmtree(verification)
    target.unlink()
    return {"release_url": release_data["html_url"], "download_url": asset["browser_download_url"],
            "release_asset_id": asset["id"], "status": "release_asset_verified"}


def restore_batch(queue_file: Path) -> int:
    data = json.loads(queue_file.read_text(encoding="utf-8"))
    if data.get("schema_version") not in {1, 2}:
        raise ValueError("Unsupported archive manifest schema")
    batch_id = data["batch_id"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", batch_id):
        raise ValueError("Unsafe batch identifier")
    reports = []
    consumed_parts = set()
    seen_targets = set()
    for entry in data["files"]:
        is_release = "release" in entry
        if is_release:
            asset_name = entry["release"]["asset_name"]
            if not re.fullmatch(r"[A-Za-z0-9_.-]+", asset_name):
                raise ValueError("Unsafe release filename")
            target = ROOT / ".archive-release" / asset_name
        else:
            target = safe_path(entry["path"])
        if target in seen_targets:
            raise ValueError("Duplicate target in batch")
        seen_targets.add(target)
        expected_size = entry["size_bytes"]
        expected_sha = entry["sha256"]
        size_limit = 2 * 1024**3 if is_release else MAX_GIT_FILE
        if not isinstance(expected_size, int) or not 0 <= expected_size < size_limit:
            raise ValueError(f"File exceeds its storage limit: {entry['path']}")
        if not re.fullmatch(r"[a-f0-9]{64}", expected_sha):
            raise ValueError("Invalid SHA-256")
        consumed_parts.update(materialize(entry, target))
        report = {"path": entry["path"], "size_bytes": expected_size, "sha256": expected_sha,
                  "git_blob_sha": entry.get("git_blob_sha"), "status": "restored_and_verified"}
        if is_release:
            report.update(publish_release(entry, target))
        else:
            aliases = entry.get("aliases", [])
            for alias in aliases:
                alias_path = safe_path(alias)
                if alias_path in seen_targets:
                    raise ValueError("Duplicate alias target in batch")
                seen_targets.add(alias_path)
                if alias_path.exists():
                    verify_file(alias_path, expected_size, expected_sha)
                else:
                    alias_path.parent.mkdir(parents=True, exist_ok=True)
                    os.link(target, alias_path)
            if aliases:
                report["aliases"] = aliases
        reports.append(report)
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
