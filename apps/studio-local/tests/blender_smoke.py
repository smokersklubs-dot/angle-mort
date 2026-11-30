#!/usr/bin/env python3
"""Opt-in real MCP -> HTTP -> SQLite -> Blender integration smoke.

Run with --workspace in a fresh disposable directory. Writes two drone frames
with an animated vehicle, a native .blend, and a report. Requires Blender.
Does not alter repository sources, call a provider, or need a browser.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading
import time

APP = Path(__file__).resolve().parents[1]
REPO = APP.parents[1]
sys.path.insert(0, str(APP))
from studio.store import Store
from studio.jobs import Jobs
from studio.server import make_server
from studio.media import executable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True)
    args = parser.parse_args()
    workspace = Path(args.workspace).resolve()
    if (workspace/"studio.sqlite3").exists():
        raise ValueError("Use a fresh disposable workspace")
    source = REPO/"projects/studio-v53/blender/ANGLE_MORT_STUDIO_V53.blend"
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    store = Store(workspace, repo_root=REPO, seed_media=False)
    jobs = Jobs(store)
    server = make_server(store, jobs, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
    process = subprocess.Popen([sys.executable, str(APP/"studio.py"), "mcp", "--url", f"http://127.0.0.1:{server.server_port}"],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    sequence = 0
    def call(method, params=None, allow_error=False):
        nonlocal sequence
        sequence += 1
        process.stdin.write(json.dumps({"jsonrpc": "2.0", "id": sequence, "method": method, "params": params or {}})+"\n")
        process.stdin.flush()
        response = json.loads(process.stdout.readline())
        if response.get("error") or (response["result"].get("isError") and not allow_error):
            raise RuntimeError(response)
        return response["result"]
    def tool(name, arguments=None, allow_error=False):
        result = call("tools/call", {"name": name, "arguments": arguments or {}}, allow_error)
        return result if allow_error else result["structuredContent"]
    try:
        call("initialize", {"protocolVersion": "2025-11-25", "clientInfo": {"name": "integration-smoke", "version": "1"}})
        process.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');process.stdin.flush()
        count = len(call("tools/list")["tools"])
        revision = tool("get_project")["revision"]
        prop = {"id": "qc-van", "label": "Véhicule de contrôle", "type": "vehicle", "position": [0,0,8],
                "rotation": [0,0,0], "scale": [1,1,1],
                "keyframes": [{"frame": 0, "position": [0,0,8]}, {"frame": 287, "position": [6,0,3]}]}
        result = tool("apply_command", {"expectedRevision": revision, "actor": "codex", "type": "scene.prop.upsert", "payload": {"shotId": "E01_S01", "prop": prop}})
        revision = result["revision"]
        result = tool("apply_command", {"expectedRevision": revision, "actor": "claude", "type": "shot.update", "payload": {"shotId": "E01_S01", "patch": {"camera": {"id": "station_service_A", "position": [12,10,14], "target": [3,1,5], "focalMm": 35, "sensorHeightMm": 20.25, "movement": "locked"}}}})
        revision = result["revision"]
        result = tool("set_camera_preset", {"expectedRevision": revision, "actor": "codex", "shotId": "E01_S01", "preset": "drone_orbit", "options": {"radius": 16, "height": 11, "angleDegrees": 90}})
        revision = result["revision"]
        stale = tool("set_camera_preset", {"expectedRevision": 0, "actor": "claude", "shotId": "E01_S01", "preset": "locked"}, True)
        assert stale["isError"] and "409" in stale["content"][0]["text"]
        package = tool("get_shot_package", {"shotId": "E01_FINAL_P02"})
        assert package["revision"] == revision and not package["budget"]["generationAllowed"]
        requested = []
        for frame in (0, 287):
            requested.append(tool("queue_job", {"type": "blender_frame", "shotId": "E01_S01", "frame": frame, "width": 480, "height": 270, "expectedRevision": revision})["job"]["id"])
        requested.append(tool("queue_job", {"type": "blender_project", "expectedRevision": revision})["job"]["id"])
        print(json.dumps({"phase": "queued", "toolCount": count, "revision": revision, "jobs": requested}), flush=True)
        deadline = time.monotonic()+900
        completed = {}
        while time.monotonic() < deadline:
            for job in tool("list_jobs", {"limit": 100})["items"]:
                if job["id"] in requested and job["id"] not in completed and job["status"] in {"completed", "failed", "cancelled"}:
                    print(json.dumps({"job": job["id"], "status": job["status"], "error": job["error"]}), flush=True)
                    if job["status"] != "completed":
                        raise RuntimeError(job["logTail"])
                    completed[job["id"]] = job
            if len(completed) == len(requested):
                break
            time.sleep(2)
        assert len(completed) == len(requested), "Blender smoke timed out"
        assert hashlib.sha256(source.read_bytes()).hexdigest() == before, "Source .blend was modified"
        image_assets = [asset for job in completed.values() if job["type"] == "blender_frame" for asset in job["outputAssets"]]
        assert len(image_assets) == 2 and image_assets[0]["sha256"] != image_assets[1]["sha256"]
        native = next(asset for job in completed.values() if job["type"] == "blender_project" for asset in job["outputAssets"])
        native_report = workspace/"native-inspection.json"
        with (workspace/"native-inspection.log").open("w") as log:
            inspected = subprocess.run([executable("blender"), "--background", "--disable-autoexec",
                str(workspace/native["path"]), "--python-exit-code", "1", "--python",
                str(APP/"tests/inspect_blender_smoke.py"), "--", "--report", str(native_report)],
                stdout=log, stderr=subprocess.STDOUT, timeout=90)
        assert inspected.returncode == 0, "Saved .blend failed native motion/rig inspection"
        report = {"status": "passed", "sourceBlendUnchanged": before, "toolCount": count,
                  "revision": revision, "conflict409": True, "sameProjectPacketRevision": package["revision"],
                  "generatedFilm": False, "images": image_assets, "blend": native, "jobs": requested,
                  "nativeInspection": json.loads(native_report.read_text())}
        (workspace/"pipeline-smoke.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
        print(json.dumps({"status": "passed", "report": str(workspace/"pipeline-smoke.json")}), flush=True)
    finally:
        process.stdin.close()
        process.wait(timeout=10)
        server.shutdown(); server.server_close(); thread.join(timeout=3)
        jobs.close()


if __name__ == "__main__":
    main()
