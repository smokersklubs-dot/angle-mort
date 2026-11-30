"""Bounded camera directions and a trusted, snapshot-based Blender worker.

Coordinates are Three.js Y-up metres; conversion happens only in Blender.
No project JSON can supply a Python script, executable, or output path.
"""
from __future__ import annotations

import copy
import json
import math
import os
from pathlib import Path
import re
import shutil

PRESETS = ("locked", "drone_reveal", "drone_orbit", "dolly_in", "follow_vehicle")


def _number(value, name, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return float(value)


def _vec(value, name):
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"{name} requires [x,y,z]")
    return [_number(v, name, -10000, 10000) for v in value]


def camera_preset(shot, preset, options=None):
    """Return editable camera keyframes, not an opaque motion preset.

    All frame numbers are local, including the final frame durationFrames - 1.
    Options: height/lift/radius/distance (metres), angleDegrees, propId, offset.
    """
    if preset not in PRESETS:
        raise ValueError("Unknown camera preset: " + str(preset))
    options = options or {}
    if not isinstance(options, dict):
        raise ValueError("Camera options must be an object")
    unknown = set(options) - {"height", "lift", "radius", "distance", "angleDegrees", "propId", "offset"}
    if unknown:
        raise ValueError("Unknown camera options: " + ", ".join(sorted(unknown)))
    camera = copy.deepcopy(shot["camera"])
    pos = _vec(camera["position"], "camera.position")
    target = _vec(camera["target"], "camera.target")
    focal = _number(camera.get("focalMm", 40), "focalMm", 8, 400)
    duration = shot.get("durationFrames") or (shot["endFrame"] - shot["startFrame"])
    final = max(1, int(duration) - 1)
    camera.update(movement=preset, geometryStatus="edited_previsualization", keyframes=[])

    def key(frame, position, aim):
        return {"frame": int(frame), "position": [round(x, 6) for x in position],
                "target": [round(x, 6) for x in aim], "focalMm": focal}

    if preset == "locked":
        return camera
    if preset == "drone_reveal":
        lift = _number(options.get("lift", 9), "lift", .1, 150)
        distance = _number(options.get("distance", 5), "distance", 0, 100)
        dx, dz = pos[0] - target[0], pos[2] - target[2]
        length = math.hypot(dx, dz) or 1
        end = [pos[0] + distance * dx / length, pos[1] + lift, pos[2] + distance * dz / length]
        camera["keyframes"] = [key(0, pos, target), key(final, end, target)]
    elif preset == "drone_orbit":
        radius = _number(options.get("radius", max(2, math.hypot(pos[0]-target[0], pos[2]-target[2]))), "radius", .5, 200)
        height = _number(options.get("height", max(4, pos[1]-target[1])), "height", .2, 150)
        sweep = math.radians(_number(options.get("angleDegrees", 100), "angleDegrees", -360, 360))
        start = math.atan2(pos[2] - target[2], pos[0] - target[0])
        steps = min(final, max(8, math.ceil(abs(sweep) / math.radians(10))))
        for i in range(steps + 1):
            angle = start + sweep * i / steps
            camera["keyframes"].append(key(round(final*i/steps),
                [target[0]+radius*math.cos(angle), target[1]+height, target[2]+radius*math.sin(angle)], target))
    elif preset == "dolly_in":
        length = math.dist(pos, target)
        if length < .1:
            raise ValueError("A camera cannot dolly from its look target")
        distance = _number(options.get("distance", min(2, length*.4)), "distance", .01, 200)
        distance = min(distance, length - .1)
        end = [p+(t-p)*distance/length for p,t in zip(pos, target)]
        camera["keyframes"] = [key(0, pos, target), key(final, end, target)]
    elif preset == "follow_vehicle":
        vehicles = [p for p in shot.get("props", []) if p.get("type") == "vehicle"]
        vehicle = next((p for p in vehicles if p["id"] == options.get("propId")), None) if options.get("propId") else next(iter(vehicles), None)
        if vehicle is None:
            raise ValueError("Add a vehicle prop, with a path, before applying follow_vehicle")
        origin = _vec(vehicle.get("position", [0,0,0]), "vehicle.position")
        offset = _vec(options.get("offset", [0,3,-7]), "offset")
        height = _number(options.get("height", 1), "height", 0, 15)
        raw = [{"frame": 0, "position": origin}]
        raw += sorted(vehicle.get("keyframes", []), key=lambda k: k["frame"])
        if int(raw[-1]["frame"]) < final:
            raw.append({"frame": final, "position": raw[-1].get("position", origin)})
        by_frame = {}
        for k in raw:
            p = _vec(k.get("position", origin), "vehicle.keyframe.position")
            frame = max(0, min(final, int(k["frame"])))
            by_frame[frame] = key(frame, [p[i]+offset[i] for i in range(3)], [p[0], p[1]+height, p[2]])
        camera["keyframes"] = [by_frame[f] for f in sorted(by_frame)]
    if camera["keyframes"]:
        camera["position"] = camera["keyframes"][0]["position"]
        camera["target"] = camera["keyframes"][0]["target"]
    return camera


def build_blender_job(project, workspace, repo_root, params, assets=None):
    """Freeze a request and return argv for the bundled worker (never a shell)."""
    workspace, repo_root = Path(workspace).resolve(), Path(repo_root).resolve()
    job_id = str(params.get("jobId", ""))
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", job_id):
        raise ValueError("A managed jobId is required")
    kind = params.get("type")
    if kind not in {"blender_frame", "blender_project"}:
        raise ValueError("Unsupported Blender job type")
    blend = repo_root / "projects/studio-v53/blender/ANGLE_MORT_STUDIO_V53.blend"
    source = repo_root / "projects/studio-v53/blender/scripts/build_studio.py"
    worker = Path(__file__).resolve().parents[1] / "scripts/blender_worker.py"
    for path in (blend, source, worker):
        if not path.is_file():
            raise ValueError(f"Bundled Blender dependency missing: {path.name}")
    executable = os.environ.get("ANGLE_MORT_BLENDER") or shutil.which("blender")
    if not executable or not Path(executable).is_file():
        raise ValueError("Blender is unavailable; install it or set ANGLE_MORT_BLENDER")
    width = int(_number(params.get("width", 960), "width", 64, 4096))
    height = int(_number(params.get("height", 540), "height", 64, 4096))
    shot_id = params.get("shotId")
    shot = next((s for s in project["shots"] if s["id"] == shot_id), None)
    if kind == "blender_frame" and shot is None:
        raise ValueError("A valid shotId is required for a frame render")
    frame = int(params.get("frame", 0))
    if shot and not 0 <= frame < int(shot["durationFrames"]):
        raise ValueError("frame is local to the shot and must be within its duration")
    job_dir = (workspace / "jobs" / job_id).resolve()
    if not job_dir.is_relative_to(workspace / "jobs"):
        raise ValueError("Job path escapes the workspace")
    job_dir.mkdir(parents=True, exist_ok=True)
    output = job_dir / ("frame.png" if kind == "blender_frame" else "ANGLE_MORT_LOCAL.blend")
    if output.exists():
        raise ValueError("Blender output already exists; create a new job")
    vault = (workspace / "media").resolve()
    if not vault.is_relative_to(workspace):
        raise ValueError("The media vault must remain inside the managed workspace")
    asset_list = list(assets.values()) if isinstance(assets, dict) else (assets or [])
    allowed_assets = {}
    for asset in asset_list:
        raw = Path(asset.get("path", ""))
        path = (raw if raw.is_absolute() else workspace / raw).resolve()
        if path.suffix.lower() == ".glb" and path.is_relative_to(vault) and path.is_file():
            allowed_assets[str(asset["id"])] = str(path)
    request = {"schemaVersion": 1, "jobId": job_id, "type": kind,
               "project": copy.deepcopy(project), "shotId": shot_id, "frame": frame,
               "width": width, "height": height, "output": str(output),
               "sourceBuilder": str(source), "assets": allowed_assets,
               "status": "TECHNICAL_PREVIS_NOT_FINAL_CINEMA"}
    request_path = job_dir / "request.json"
    request_path.write_text(json.dumps(request, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    return {"command": [str(executable), "--background", "--disable-autoexec", str(blend),
                        "--threads", "4", "--python-exit-code", "1", "--python", str(worker), "--", "--request", str(request_path)],
            "cwd": str(job_dir), "outputPath": str(output),
            "kind": "image" if kind == "blender_frame" else "blend"}
