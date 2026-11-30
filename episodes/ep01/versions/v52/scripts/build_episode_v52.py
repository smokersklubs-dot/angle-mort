#!/usr/bin/env python3
"""Build the 150-second ANGLE MORT V52 exports from the frame-exact EDL.

Default execution only validates the plan and probes available inputs. It does
not render or publish anything. After the production go, examples:

  python3 build_episode_v52.py --render --format both --soft-subs \
      --override DYLAN=v52/synced/DYLAN_FINAL.mp4 \
      --override JI=v52/synced/JI_FINAL.mp4 \
      --override M4=v52/synced/P04_FINAL.mp4 \
      --override M6=v52/synced/P06_FINAL.mp4

Overrides use input IDs from the EDL; M4 and M6 alias P04 and P06. Relative paths
are resolved from --project-root (the angle_mort directory by default). A graded
input must keep the approved frame timing and 1280x720 dimensions. The original
V49 AAC mix is mapped independently of all video-input overrides.

Silent video segments are encoded once, concatenated with video stream copy,
then muxed with the original AAC packets. No audio filter, re-encoding, -t or
-shortest is used. Final checks include decoded frame count/cadence, duration,
dimensions, SAR, codec/pixel/color tags, complete decode, MP4 faststart and the
AAC packet payloads, timestamps and priming metadata. These are technical
checks; they do not assert artistic or phonetic approval of a candidate.

The render_work directory and individual proof frames are temporary. Preserve
this script, episode_v52_edl.json, final exports and the final QA report.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import struct
import subprocess
import sys
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path


class BuildError(RuntimeError):
    pass


def run(command: list[str]) -> str:
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise BuildError(f"Command failed ({result.returncode}): {shlex.join(command)}\n{result.stderr[-5000:]}")
    return result.stdout


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def resolve_path(root: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def probe(path: Path, *, count_frames: bool = False) -> dict:
    command = ["ffprobe", "-v", "error"]
    if count_frames:
        command += ["-count_frames"]
    return json.loads(run(command + ["-show_streams", "-show_format", "-of", "json", str(path)]))


def first_stream(metadata: dict, kind: str) -> dict:
    streams = [stream for stream in metadata.get("streams", []) if stream["codec_type"] == kind]
    if not streams:
        raise BuildError(f"Missing {kind} stream")
    return streams[0]


def compact_video(stream: dict) -> dict:
    keys = ("codec_name", "width", "height", "pix_fmt", "r_frame_rate", "avg_frame_rate", "time_base",
            "start_time", "duration", "nb_frames", "nb_read_frames", "sample_aspect_ratio",
            "color_range", "color_space", "color_primaries", "color_transfer")
    return {key: stream[key] for key in keys if key in stream}


def validate_edl(edl: dict) -> None:
    if edl.get("schema_version") != 1 or edl.get("fps") != 24 or edl.get("total_frames") != 3600:
        raise BuildError("This build expects EDL schema 1, 24 fps and exactly 3600 frames")
    if Fraction(edl["total_frames"], edl["fps"]) != edl["duration_seconds"]:
        raise BuildError("EDL duration does not equal frame count / fps")
    cursor, identifiers = 0, set()
    for segment in edl["segments"]:
        if segment["id"] in identifiers:
            raise BuildError("Duplicate segment ID")
        identifiers.add(segment["id"])
        start, end, count = segment["source_start_frame"], segment["source_end_frame"], segment["frames"]
        if any(type(value) is not int for value in (start, end, count)) or start < 0 or end - start != count or count <= 0:
            raise BuildError(f"Invalid source frame interval: {segment['id']}")
        if segment["timeline_start_frame"] != cursor or segment["timeline_end_frame"] != cursor + count:
            raise BuildError(f"Timeline gap or overlap at {segment['id']}")
        if segment["input"] not in edl["inputs"]:
            raise BuildError(f"Unknown input: {segment['input']}")
        vertical = segment["tiktok"]
        if vertical["mode"] == "crop":
            if (vertical["width"], vertical["height"], vertical["exact"]) != (405, 720, 1):
                raise BuildError("Vertical crops must be exactly 405x720, exact=1")
            part_cursor = 0
            for part in vertical["parts"]:
                if part["start_frame"] != part_cursor or part["end_frame"] <= part_cursor:
                    raise BuildError(f"Vertical crop gap or overlap in {segment['id']}")
                if not 0 <= part["x"] <= 1280 - 405 or vertical["y"] != 0:
                    raise BuildError(f"Invalid crop window in {segment['id']}")
                part_cursor = part["end_frame"]
            if part_cursor != count:
                raise BuildError(f"Vertical crop duration differs in {segment['id']}")
        elif vertical["mode"] == "original_vertical":
            if vertical["input"] not in edl["inputs"] or vertical["source_start_frame"] != start:
                raise BuildError("Original vertical segment must keep the same source frame interval")
        else:
            raise BuildError("Unknown vertical treatment")
        cursor += count
    if cursor != 3600:
        raise BuildError(f"EDL contains {cursor} frames instead of 3600")


def pieces_for(edl: dict, format_name: str) -> list[dict]:
    pieces = []
    for segment in edl["segments"]:
        source_start = segment["source_start_frame"]
        if format_name == "youtube":
            parts = [{"input": segment["input"], "start": source_start, "frames": segment["frames"], "crop": None}]
        else:
            vertical = segment["tiktok"]
            if vertical["mode"] == "original_vertical":
                parts = [{"input": vertical["input"], "start": vertical["source_start_frame"], "frames": segment["frames"], "crop": None}]
            else:
                parts = [{"input": segment["input"], "start": source_start + part["start_frame"],
                          "frames": part["end_frame"] - part["start_frame"],
                          "crop": [part["x"], vertical["y"], vertical["width"], vertical["height"]]}
                         for part in vertical["parts"]]
        offset = 0
        for number, part in enumerate(parts, 1):
            part.update({"id": segment["id"] + (f"_{number}" if len(parts) > 1 else ""),
                         "shot": segment["id"], "timeline_start_frame": segment["timeline_start_frame"] + offset})
            part["end"] = part["start"] + part["frames"]
            part["timeline_end_frame"] = part["timeline_start_frame"] + part["frames"]
            pieces.append(part)
            offset += part["frames"]
    if sum(piece["frames"] for piece in pieces) != 3600:
        raise BuildError(f"Incorrect total for {format_name}")
    return pieces


def parse_overrides(values: list[str], edl: dict, root: Path) -> dict[str, Path]:
    overrides = {}
    for value in values:
        if "=" not in value:
            raise BuildError("An override must have the form INPUT_ID=PATH")
        key, path = value.split("=", 1)
        key = {"M4": "P04", "M6": "P06"}.get(key.upper(), key.upper())
        if key not in edl["inputs"] or not path:
            raise BuildError(f"Invalid input override: {key}")
        overrides[key] = resolve_path(root, path)
    return overrides


def preflight(edl: dict, root: Path, formats: list[str], overrides: dict[str, Path], audio_master: Path) -> dict:
    requirements = {}
    for name in formats:
        for piece in pieces_for(edl, name):
            key = piece["input"]
            requirements[key] = max(requirements.get(key, 0), piece["end"])
    inputs, missing = {}, []
    for key, minimum_frames in requirements.items():
        path = overrides.get(key, resolve_path(root, edl["inputs"][key]))
        if not path.is_file():
            missing.append({"input": key, "path": str(path)})
            continue
        metadata = probe(path)
        video = first_stream(metadata, "video")
        if Fraction(video["avg_frame_rate"]) != edl["fps"] or Fraction(video["r_frame_rate"]) != edl["fps"]:
            raise BuildError(f"{key}: source must already be 24 fps; no implicit frame conversion is permitted")
        expected_dimensions = (1080, 1920) if key == "ORIGINAL_VERTICAL" else (1280, 720)
        if (video["width"], video["height"]) != expected_dimensions:
            raise BuildError(f"{key}: expected {expected_dimensions}, received {(video['width'], video['height'])}")
        if video.get("sample_aspect_ratio", "1:1") not in {"1:1", "N/A", "0:1"}:
            raise BuildError(f"{key}: non-square input pixels require an explicit source correction")
        frames = video.get("nb_frames")
        if frames in {None, "N/A"}:
            video = first_stream(probe(path, count_frames=True), "video")
            frames = video.get("nb_read_frames")
        if frames in {None, "N/A"} or int(frames) < minimum_frames:
            raise BuildError(f"{key}: at least {minimum_frames} frames are required, found {frames}")
        for field in ("color_space", "color_transfer", "color_primaries"):
            if video.get(field, "unknown") not in {"unknown", "unspecified", "bt709"}:
                raise BuildError(f"{key}: unexpected {field}={video[field]}; supply an approved BT.709 source")
        inputs[key] = {"path": str(path), "minimum_frames": minimum_frames, "video": compact_video(video),
                       "override": key in overrides,
                       "untagged_hd_color_assumption": any(field not in video for field in ("color_space", "color_transfer", "color_primaries"))}
    if not audio_master.is_file():
        missing.append({"input": "V49_AUDIO_MASTER", "path": str(audio_master)})
        audio_metadata = None
    else:
        audio_probe = probe(audio_master)
        audio = first_stream(audio_probe, "audio")
        if audio["codec_name"] != "aac" or int(audio["sample_rate"]) != 48000 or audio["channels"] != 2:
            raise BuildError("The fixed V49 audio master must contain stereo AAC at 48 kHz")
        if abs(float(audio["duration"]) - 150) > 1 / 48000:
            raise BuildError("The V49 audio master does not have the expected 150-second duration")
        audio_metadata = {"path": str(audio_master), "audio": audio,
                          "has_soft_subtitles": any(s["codec_type"] == "subtitle" for s in audio_probe["streams"])}
    return {"status": "awaiting_inputs" if missing else "inputs_available",
            "inputs": inputs, "audio_master": audio_metadata, "missing": missing}


def video_filter(piece: dict, fmt: dict, source: dict) -> str:
    filters = [f"trim=start_frame={piece['start']}:end_frame={piece['end']}", "setpts=N/(24*TB)"]
    if piece["crop"]:
        x, y, width, height = piece["crop"]
        if Fraction(width, height) != Fraction(fmt["width"], fmt["height"]):
            raise BuildError("Crop and output aspect ratios differ")
        filters.append(f"crop=w={width}:h={height}:x={x}:y={y}:exact=1")
    elif Fraction(source["width"], source["height"]) != Fraction(fmt["width"], fmt["height"]):
        raise BuildError("Direct video resize would stretch the source")
    in_range = "pc" if source.get("color_range") == "pc" else "tv"
    filters += [f"scale=w={fmt['width']}:h={fmt['height']}:flags=lanczos:in_range={in_range}:out_range=tv",
                "setsar=1", "format=yuv420p",
                "setparams=field_mode=prog:range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"]
    return ",".join(filters)


def encode_command(path: Path, destination: Path, piece: dict, fmt: dict, source: dict, enc: dict, preset: str) -> list[str]:
    return ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostdin", "-y", "-threads", "2", "-filter_threads", "2",
            "-i", str(path), "-map", "0:v:0", "-an", "-sn", "-dn", "-vf", video_filter(piece, fmt, source),
            "-frames:v", str(piece["frames"]), "-r", "24", "-fps_mode", "cfr", "-c:v", "libx264",
            "-preset", preset, "-crf", str(fmt["crf"]), "-profile:v", "high", "-level:v", "4.1",
            "-pix_fmt", "yuv420p", "-threads", "2", "-g", str(enc["gop"]), "-keyint_min", str(enc["gop"]),
            "-sc_threshold", "0", "-bf", str(enc["bframes"]), "-x264-params", "open-gop=0",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-tag:v", "avc1", "-video_track_timescale", str(enc["video_track_timescale"]),
            "-map_metadata", "-1", "-map_chapters", "-1", "-movflags", "+faststart", str(destination)]


def verify_video(path: Path, fmt: dict, frames: int, *, silent: bool) -> dict:
    metadata = probe(path, count_frames=True)
    video = first_stream(metadata, "video")
    expected = {"codec_name": "h264", "width": fmt["width"], "height": fmt["height"], "pix_fmt": "yuv420p",
                "sample_aspect_ratio": "1:1", "color_range": "tv", "color_space": "bt709",
                "color_transfer": "bt709", "color_primaries": "bt709"}
    mismatches = {key: {"expected": value, "actual": video.get(key)} for key, value in expected.items() if video.get(key) != value}
    if mismatches:
        raise BuildError(f"Video parameters differ in {path.name}: {mismatches}")
    if int(video.get("nb_read_frames", -1)) != frames or Fraction(video["avg_frame_rate"]) != 24 or Fraction(video["r_frame_rate"]) != 24:
        raise BuildError(f"Incorrect decoded frame count or fps in {path.name}: {compact_video(video)}")
    if abs(float(video["duration"]) - frames / 24) > 1 / 12288:
        raise BuildError(f"Incorrect video duration in {path.name}")
    if silent and any(stream["codec_type"] == "audio" for stream in metadata["streams"]):
        raise BuildError(f"Intermediate video is not silent: {path.name}")
    return metadata


def audio_signature(path: Path) -> dict:
    metadata = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_streams", "-show_packets",
                               "-show_data_hash", "sha256", "-of", "json", str(path)]))
    stream = metadata["streams"][0]
    rows = [{key: packet[key] for key in ("pts", "dts", "duration", "size", "data_hash", "side_data_list") if key in packet}
            for packet in metadata["packets"]]
    if not rows or any("data_hash" not in row for row in rows):
        raise BuildError("ffprobe did not return AAC packet hashes")
    parameters = {key: stream.get(key) for key in ("codec_name", "profile", "sample_rate", "channels", "channel_layout",
                                                  "time_base", "start_time", "duration", "extradata_hash")}
    encoded = json.dumps({"stream": parameters, "packets": rows}, sort_keys=True, separators=(",", ":")).encode()
    return {"signature_sha256": hashlib.sha256(encoded).hexdigest(), "packet_count": len(rows), "stream": parameters,
            "first_packet": rows[0], "last_packet": rows[-1]}


def verify_cadence(path: Path, metadata: dict, expected_frames: int) -> dict:
    video = first_stream(metadata, "video")
    data = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
                          "-show_entries", "frame=best_effort_timestamp", "-of", "json", str(path)]))
    frames = data["frames"]
    if len(frames) != expected_frames:
        raise BuildError("Cadence scan returned a different number of frames")
    time_base = Fraction(video["time_base"])
    for number, frame in enumerate(frames):
        if Fraction(int(frame["best_effort_timestamp"])) * time_base != Fraction(number, 24):
            raise BuildError(f"Non-contiguous 24 fps timestamp at frame {number} in {path.name}")
    return {"frames": len(frames), "start_pts_seconds": 0, "last_pts_seconds": (expected_frames - 1) / 24,
            "constant_frame_duration": "1/24", "status": "verified"}


def verify_faststart(path: Path) -> dict:
    atoms = []
    file_size = path.stat().st_size
    with path.open("rb") as source:
        position = 0
        while position + 8 <= file_size:
            source.seek(position)
            size, kind = struct.unpack(">I4s", source.read(8))
            header = 8
            if size == 1:
                size = struct.unpack(">Q", source.read(8))[0]
                header = 16
            elif size == 0:
                size = file_size - position
            if size < header or position + size > file_size:
                raise BuildError("Invalid MP4 atom size")
            atoms.append({"type": kind.decode("ascii", errors="replace"), "offset": position, "size": size})
            position += size
    moov = next((atom["offset"] for atom in atoms if atom["type"] == "moov"), None)
    mdat = next((atom["offset"] for atom in atoms if atom["type"] == "mdat"), None)
    if moov is None or mdat is None or moov > mdat:
        raise BuildError("MP4 is not faststart (moov must precede mdat)")
    return {"faststart": True, "moov_offset": moov, "mdat_offset": mdat}


def concat_file_line(path: Path) -> str:
    return "file '" + str(path).replace("'", "'\\''") + "'"


def build_format(edl: dict, name: str, info: dict, audio_master: Path, master_signature: dict,
                 work: Path, output_dir: Path, preset: str, soft_subs: bool, overwrite: bool,
                 ffmpeg_version: str, edl_sha: str) -> dict:
    fmt, enc = edl["formats"][name], edl["encoding"]
    destination = output_dir / fmt["filename"]
    if destination.exists() and not overwrite:
        raise BuildError(f"Output already exists: {destination}. Use --overwrite for an intentional rebuild")
    folder = work / name
    folder.mkdir(parents=True, exist_ok=True)
    segment_records = []
    pieces = pieces_for(edl, name)
    for index, piece in enumerate(pieces, 1):
        source = info["inputs"][piece["input"]]
        payload = {"piece": piece, "format": fmt, "encoding": enc, "preset": preset,
                   "source_sha256": source["sha256"], "source_video": source["video"], "ffmpeg_version": ffmpeg_version,
                   "builder_sha256": sha256_file(Path(__file__))}
        signature = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        target = folder / f"{index:02d}_{piece['id']}_{signature[:12]}.mp4"
        sidecar = target.with_suffix(".json")
        command = encode_command(Path(source["path"]), target, piece, fmt, source["video"], enc, preset)
        cached = False
        if target.exists() and sidecar.exists():
            cached_info = json.loads(sidecar.read_text())
            cached = cached_info.get("signature") == signature and cached_info.get("sha256") == sha256_file(target)
        print(f"[{name} {index}/{len(pieces)}] {'reuse' if cached else 'encode'} {piece['id']} — {piece['frames']} frames", flush=True)
        if not cached:
            run(command)
            metadata = verify_video(target, fmt, piece["frames"], silent=True)
            write_json(sidecar, {"signature": signature, "sha256": sha256_file(target), "video": compact_video(first_stream(metadata, "video")), "command": command})
        else:
            metadata = verify_video(target, fmt, piece["frames"], silent=True)
        segment_records.append({**piece, "path": str(target), "source_path": source["path"], "source_sha256": source["sha256"],
                                "video": compact_video(first_stream(metadata, "video")), "cache_reused": cached})
    concat = folder / "segments.ffconcat"
    lines = ["ffconcat version 1.0"]
    for segment in segment_records:
        lines += [concat_file_line(Path(segment["path"])), f"duration {segment['frames'] / 24:.12f}"]
    concat.write_text("\n".join(lines) + "\n", encoding="utf-8")
    mux = folder / "final_mux.mp4"
    command = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
               "-i", str(audio_master), "-map", "0:v:0", "-map", "1:a:0"]
    if soft_subs:
        command += ["-map", "1:s:0?", "-c:s", "copy"]
    command += ["-c:v", "copy", "-c:a", "copy", "-copytb", "1", "-avoid_negative_ts", "disabled", "-use_editlist", "1",
                "-video_track_timescale", str(enc["video_track_timescale"]), "-map_metadata", "-1", "-map_chapters", "-1",
                "-metadata:s:a:0", "language=fra", "-movflags", "+faststart", str(mux)]
    print(f"[{name}] concatenate video, copy original AAC packets, verify complete export", flush=True)
    run(command)
    metadata = verify_video(mux, fmt, 3600, silent=False)
    if abs(float(metadata["format"]["duration"]) - 150) > 1 / 48000:
        raise BuildError("Final container duration is not 150 seconds")
    copied_signature = audio_signature(mux)
    if copied_signature != master_signature:
        raise BuildError(f"AAC packet payloads, timestamps or priming metadata differ from V49 in {name}")
    cadence = verify_cadence(mux, metadata, 3600)
    faststart = verify_faststart(mux)
    run(["ffmpeg", "-hide_banner", "-v", "error", "-xerror", "-nostdin", "-threads", "2", "-i", str(mux),
         "-map", "0:v:0", "-map", "0:a:0", "-sn", "-f", "null", "-"])
    output_dir.mkdir(parents=True, exist_ok=True)
    os.replace(mux, destination)
    return {"path": str(destination), "sha256": sha256_file(destination), "size_bytes": destination.stat().st_size,
            "format": name, "video": compact_video(first_stream(metadata, "video")), "container_duration": metadata["format"]["duration"],
            "audio_packets_identical_to_v49": True, "audio_signature": copied_signature, "cadence": cadence, "faststart": faststart,
            "full_audio_video_decode": "passed", "soft_subtitles_requested": soft_subs,
            "subtitle_streams": sum(s["codec_type"] == "subtitle" for s in metadata["streams"]),
            "edl_sha256": edl_sha, "segments": segment_records, "mux_command": command}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--edl", type=Path, default=Path(__file__).resolve().parent.parent / "episode_v52_edl.json")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--render", action="store_true", help="Execute the build after the production go")
    mode.add_argument("--plan-only", action="store_true", help="Probe available sources and print the plan (default)")
    parser.add_argument("--format", choices=("both", "youtube", "tiktok"), default="both")
    parser.add_argument("--override", action="append", default=[], metavar="INPUT_ID=PATH")
    parser.add_argument("--audio-source", help="Alternative path to the same fixed V49 master file")
    parser.add_argument("--soft-subs", action="store_true", help="Copy optional V49 mov_text subtitles")
    parser.add_argument("--preset", default="fast", choices=("ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow"))
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--work-dir", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--plan-json", type=Path, help="Optionally save the preflight and piece plan")
    args = parser.parse_args()
    root, edl_path = args.project_root.resolve(), args.edl.resolve()
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    validate_edl(edl)
    formats = ["youtube", "tiktok"] if args.format == "both" else [args.format]
    overrides = parse_overrides(args.override, edl, root)
    master = resolve_path(root, args.audio_source or edl["audio_master"]["path"])
    info = preflight(edl, root, formats, overrides, master)
    plan = {"edl": str(edl_path), "frames": 3600, "fps": 24, "duration_seconds": 150, "render_requested": args.render,
            "artistic_approval": "not inferred by this technical build script", "preflight": info,
            "pieces": {name: pieces_for(edl, name) for name in formats}}
    if args.plan_json:
        write_json(args.plan_json.resolve(), plan)
    print(json.dumps({"mode": "render" if args.render else "plan_only", "frames": 3600, "duration_seconds": 150,
                      "pieces": {name: len(plan["pieces"][name]) for name in formats}, "preflight": info["status"],
                      "missing": info["missing"], "overrides": {key: str(path) for key, path in overrides.items()}}, ensure_ascii=False), flush=True)
    if not args.render:
        return
    if info["missing"]:
        raise BuildError("Required inputs are missing; no rendering has started")
    expected_master_sha = edl["audio_master"].get("expected_source_sha256")
    master_sha = sha256_file(master)
    if expected_master_sha and master_sha != expected_master_sha:
        raise BuildError("The audio-source file is not the recorded V49 master")
    for source in info["inputs"].values():
        source["sha256"] = sha256_file(Path(source["path"]))
    master_signature = audio_signature(master)
    ffmpeg_version = run(["ffmpeg", "-version"]).splitlines()[0]
    work = (args.work_dir or root / "v52/render_work").resolve()
    outputs = (args.output_dir or root / "v52/outputs").resolve()
    for name in formats:
        if (outputs / edl["formats"][name]["filename"]).exists() and not args.overwrite:
            raise BuildError("A requested final export exists; use --overwrite for an intentional rebuild")
    report = {"schema_version": 1, "version": "V52", "started_at_utc": datetime.now(timezone.utc).isoformat(),
              "status": "rendering", "artistic_approval": "external to this technical report", "ffmpeg_version": ffmpeg_version,
              "edl_sha256": sha256_file(edl_path), "builder_sha256": sha256_file(Path(__file__)),
              "audio_master": {"path": str(master), "sha256": master_sha, "packet_signature": master_signature},
              "input_overrides": {key: str(path) for key, path in overrides.items()}, "inputs": info["inputs"], "exports": []}
    report_path = outputs / "ANGLE_MORT_EP01_QA_V52.json"
    write_json(report_path, report)
    try:
        for name in formats:
            result = build_format(edl, name, info, master, master_signature, work, outputs, args.preset,
                                  args.soft_subs, args.overwrite, ffmpeg_version, report["edl_sha256"])
            report["exports"].append(result)
            write_json(report_path, report)
        report["status"] = "technical_checks_passed"
        report["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        write_json(report_path, report)
        print(json.dumps({"status": report["status"], "outputs": [item["path"] for item in report["exports"]], "report": str(report_path)}), flush=True)
    except Exception as error:
        report["status"] = "failed"
        report["error"] = str(error)
        write_json(report_path, report)
        raise


if __name__ == "__main__":
    try:
        main()
    except (BuildError, OSError, ValueError) as error:
        print(f"BUILD ERROR: {error}", file=sys.stderr)
        raise SystemExit(2)
