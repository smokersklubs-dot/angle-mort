"""Contract tests: MCP wire protocol, provider provenance, managed Blender jobs."""
import copy
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio.blender_bridge import camera_preset, build_blender_job
from studio.mcp_server import StudioClient
from studio.providers import build_shot_package, build_cli_generation_plan, write_shot_package

APP = Path(__file__).resolve().parents[1]
REPO = APP.parents[1]


def project_fixture():
    p = json.loads((REPO/"projects/studio-v53/content/project.json").read_text())
    p["timeline"] = {"tracks": [], "clips": []}
    p["voices"] = []
    p["missions"] = []
    p["settings"] = {}
    return p


class CameraTests(unittest.TestCase):
    def setUp(self):
        self.shot = copy.deepcopy(project_fixture()["shots"][0])

    def test_orbit_keys_and_no_mutation(self):
        original = copy.deepcopy(self.shot)
        result = camera_preset(self.shot, "drone_orbit", {"radius": 12, "height": 8, "angleDegrees": 110})
        self.assertEqual(self.shot, original)
        self.assertEqual(result["keyframes"][0]["frame"], 0)
        self.assertEqual(result["keyframes"][-1]["frame"], self.shot["durationFrames"]-1)
        self.assertGreater(len(result["keyframes"]), 8)
        self.assertNotEqual(result["keyframes"][0]["position"], result["keyframes"][-1]["position"])
        for key in result["keyframes"]:
            self.assertEqual(key["focalMm"], self.shot["camera"]["focalMm"])

    def test_follow_moves_with_vehicle(self):
        self.shot["props"] = [{"id": "van", "type": "vehicle", "position": [0,0,0],
                              "keyframes": [{"frame": 0, "position": [0,0,0]}, {"frame": 287, "position": [10,0,4]}]}]
        result = camera_preset(self.shot, "follow_vehicle", {"propId": "van", "offset": [0,3,-7]})
        self.assertEqual(result["keyframes"][-1]["position"], [10,3,-3])
        self.assertEqual(result["keyframes"][-1]["target"], [10,1,4])
        with self.assertRaises(ValueError):
            camera_preset(self.shot, "drone_orbit", {"radius": float("nan")})

    def test_blender_snapshot_and_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = project_fixture()
            job = build_blender_job(p, tmp, REPO, {"type": "blender_frame", "jobId": "test_safe", "shotId": "E01_FINAL_P02", "frame": 24, "width": 192, "height": 108})
            self.assertIn("--disable-autoexec", job["command"])
            self.assertNotIn("--python-expr", job["command"])
            self.assertTrue(Path(job["outputPath"]).is_relative_to(Path(tmp)))
            frozen = json.loads((Path(job["cwd"])/"request.json").read_text())
            self.assertEqual(frozen["project"]["shots"], p["shots"])
            with self.assertRaises(ValueError):
                build_blender_job(p, tmp, REPO, {"type": "blender_project", "jobId": "../../escape"})


class ProviderTests(unittest.TestCase):
    def test_packet_records_unknown_voice_and_budget(self):
        p = project_fixture()
        source = {"id": "edit", "role": "reference_edit", "kind": "video", "path": "media/edit.mp4", "sha256": "0"*64}
        packet = build_shot_package(p, "E01_FINAL_P02", [source], 17)
        self.assertEqual(packet["revision"], 17)
        self.assertFalse(packet["budget"]["generationAllowed"])
        self.assertFalse(packet["handoff"]["connected"])
        self.assertEqual(packet["voices"][0]["status"], "approved_edit_audio_requires_extraction")
        self.assertTrue(any(x["type"] == "isolated_dialogue_audio" for x in packet["missingInputs"]))
        self.assertTrue(any("bloc doré" in x for x in packet["constraints"]))
        with tempfile.TemporaryDirectory() as tmp:
            write_shot_package(packet, tmp)
            self.assertTrue((Path(tmp)/"camera.json").is_file())
            with self.assertRaises(ValueError):
                write_shot_package(packet, tmp)

    def test_cli_plan_requires_real_hashed_assets_and_known_flags(self):
        packet = build_shot_package(project_fixture(), "E01_FINAL_P02", [], 4)
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp)/"media"; media.mkdir()
            path = media/"still.png"; path.write_bytes(b"bounded-test-image")
            a = {"id": "still", "path": "media/still.png", "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "kind": "image", "role": "master"}
            plan = build_cli_generation_plan(packet, "kling3_0", {"duration": 5, "sound": "off"}, {"start-image": ["still"]}, tmp, [a])
            self.assertEqual(plan["costCommand"][:4], ["higgsfield", "generate", "cost", "kling3_0"])
            self.assertFalse(plan["executed"])
            with self.assertRaises(ValueError):
                build_cli_generation_plan(packet, "MAGI-2", {}, {}, tmp, [a])
            path.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                build_cli_generation_plan(packet, "kling3_0", {}, {"start-image": ["still"]}, tmp, [a])


class MCPWireTests(unittest.TestCase):
    def test_handshake_routes_and_notifications(self):
        project = project_fixture()
        requests = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass
            def reply(self, body, status=200):
                data = json.dumps(body).encode(); self.send_response(status)
                self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
            def do_GET(self):
                if self.path == "/api/session": self.reply({"token": "test-secret"})
                elif self.path == "/api/project": self.reply({"project": project, "revision": 4})
                else: self.reply({"error": "missing"}, 404)
            def do_POST(self):
                self.server.headers_seen = dict(self.headers)
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                requests.append((self.path, body))
                if self.headers.get("X-Studio-Token") != "test-secret": self.reply({"error": "token"}, 403)
                elif body.get("expectedRevision") != 4: self.reply({"error": "revision_conflict"}, 409)
                elif self.path == "/api/jobs": self.reply({"job": {"id": "local-test", "status": "queued", "type": body["type"]}})
                else: self.reply({"revision": 5, "event": {"type": body["type"], "actor": body["actor"]}})
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        url = "http://127.0.0.1:" + str(server.server_port)
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "get_project"}},
            {"jsonrpc": "2.0", "method": "tools/call", "params": {"name": "apply_command", "arguments": {"expectedRevision": 4, "actor": "codex", "type": "shot.update", "payload": {}}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "queue_job", "arguments": {"type": "blender_frame", "shotId": "E01_FINAL_P02", "frame": 0, "expectedRevision": 4}}},
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "apply_command", "arguments": {"expectedRevision": 1, "actor": "claude", "type": "shot.update", "payload": {"shotId": "E01_FINAL_P02", "patch": {}}}}},
        ]
        try:
            result = subprocess.run([sys.executable, "-m", "studio.mcp_server", "--url", url],
                cwd=APP, input="\n".join(json.dumps(m) for m in messages)+"\n", text=True, capture_output=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            replies = [json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual([r["id"] for r in replies], [1,2,3,4,5])
            self.assertGreaterEqual(len(replies[1]["result"]["tools"]), 18)
            self.assertEqual(replies[2]["result"]["structuredContent"]["revision"], 4)
            self.assertEqual(replies[3]["result"]["structuredContent"]["job"]["status"], "queued")
            self.assertTrue(replies[4]["result"]["isError"])
            self.assertIn("409", replies[4]["result"]["content"][0]["text"])
            self.assertEqual(len(requests), 2, "Notification must not mutate")
            self.assertEqual(server.headers_seen["X-Studio-Token"], "test-secret")
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=3)

    def test_only_local_http(self):
        for url in ("https://example.com", "http://127.0.0.1@evil.example", "http://localhost:8765/other"):
            with self.assertRaises(ValueError):
                StudioClient(url)


if __name__ == "__main__":
    unittest.main()
