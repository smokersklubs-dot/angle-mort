"""MCP stdio adapter for the running local studio.

Transport: one JSON-RPC object per UTF-8 line; stdout contains protocol only.
All edits use the same HTTP service, revision checks and database as the UI.
No shell, Python evaluation, paid generation, or mutation via notifications.
"""
from __future__ import annotations

import json
import math
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request
import uuid

MAX_MESSAGE_BYTES = 2 * 1024 * 1024
MAX_REPLY_BYTES = 8 * 1024 * 1024
PROTOCOLS = {"2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"}
COMMAND_TYPES = ["shot.update", "camera.preset", "scene.prop.upsert", "scene.prop.remove",
                 "dialogue.update", "voice.upsert", "character.update", "timeline.clip.add",
                 "timeline.clip.update", "timeline.clip.remove", "timeline.clip.split",
                 "timeline.track.update", "take.add", "take.select", "revision.restore",
                 "mission.add", "mission.update"]
JOB_TYPES = ["proxy", "waveform", "export", "audio_normalize", "blender_frame", "blender_project"]


def string(description, maximum=1000):
    return {"type": "string", "description": description, "minLength": 1, "maxLength": maximum}


def integer(description, minimum=0, maximum=100000000):
    return {"type": "integer", "description": description, "minimum": minimum, "maximum": maximum}


def obj(properties=None, required=(), description=None, extra=False):
    result = {"type": "object", "properties": properties or {}, "required": list(required), "additionalProperties": extra}
    if description:
        result["description"] = description
    return result


REVISION = integer("Current revision from get_project; stale writes return HTTP 409")
ACTOR = {"type": "string", "enum": ["claude", "codex", "human"], "description": "Agent making this change, retained in the audit history"}
SHOT_ID = string("Existing shot ID, e.g. E01_FINAL_P02", 100)
PAGINATION = {"offset": integer("First row", 0), "limit": integer("Maximum rows; default 25", 1, 100)}


def tool(name, description, schema, read=True):
    return {"name": name, "description": description, "inputSchema": schema,
            "annotations": {"readOnlyHint": read, "destructiveHint": False,
                            "idempotentHint": read, "openWorldHint": False}}


TOOLS = [
    tool("get_project", "Read revision, project metadata, characters, voice records, tracks and counts. Use paged tools for shots, media and clips.", obj()),
    tool("list_shots", "Page the shot list. Returns timings, action, camera movement, selected take and status; optional chapter filter.", obj({**PAGINATION, "chapterId": string("Chapter ID", 100)})),
    tool("get_shot", "Read one full shot: actors, camera keyframes, props, dialogue, takes and continuity notes.", obj({"shotId": SHOT_ID}, ["shotId"])),
    tool("get_shot_package", "Prepare the provider-neutral generation packet for a shot: immutable reference IDs/hashes, voice, camera, prompt, missing inputs, budget gate. Does not upload or generate.", obj({"shotId": SHOT_ID}, ["shotId"])),
    tool("list_media", "Page imported immutable media, with paths, hashes, probe metadata and source roles.", obj({**PAGINATION, "kind": string("Optional image, video, audio, model or blend", 40), "characterId": string("Optional character ID", 100)})),
    tool("get_timeline", "Read timeline tracks and a page of clips, with trims, speed, gains, crops and fades.", obj(PAGINATION)),
    tool("apply_command", "Apply one validated, versioned studio command. Supports shot/actor/prop/dialogue/voice/take/timeline/mission edits. Read the relevant object first; use expectedRevision. JSON only, never executable code.", obj({"expectedRevision": REVISION, "actor": ACTOR, "type": {"type": "string", "enum": COMMAND_TYPES}, "payload": obj(description="Command payload from docs/CONTRACT.md. For shot.update: {shotId,patch}; timeline.clip.update: {clipId,patch}; take.select: {shotId,takeId}.", extra=True)}, ["expectedRevision", "actor", "type", "payload"]), False),
    tool("set_camera_preset", "Create editable local-frame camera keys for locked, drone reveal/orbit, dolly, or vehicle follow. follow_vehicle needs an existing vehicle prop. A new revision is recorded.", obj({"shotId": SHOT_ID, "expectedRevision": REVISION, "actor": ACTOR, "preset": {"type": "string", "enum": ["locked", "drone_reveal", "drone_orbit", "dolly_in", "follow_vehicle"]}, "options": obj(description="Optional height, lift, radius, distance (metres), angleDegrees, propId, offset:[x,y,z].", extra=True)}, ["shotId", "expectedRevision", "actor", "preset"]), False),
    tool("import_media", "Copy one local file into the immutable studio vault, hash and probe it. Source file remains intact. Does not publish or upload to a provider.", obj({"path": string("Absolute local path visible to the studio host", 4096), "label": string("Media label", 300), "role": string("Reference role, e.g. master, approved_voice, take, music, glb", 100), "characterId": string("Optional owning character ID", 100)}, ["path"]), False),
    tool("queue_job", "Queue an asynchronous local FFmpeg or Blender job from the current revision. export uses real timeline media; blender_frame is a whitebox preview. No paid provider jobs are exposed.", obj({"type": {"type": "string", "enum": JOB_TYPES}, "expectedRevision": REVISION, "shotId": SHOT_ID, "assetId": string("Imported asset ID", 150), "profile": {"type": "string", "enum": ["youtube", "tiktok", "preview"]}, "frame": integer("Local shot frame for Blender", 0), "startFrame": integer("Inclusive timeline start", 0), "endFrame": integer("Exclusive timeline end", 1), "width": integer("Output width", 64, 3840), "height": integer("Output height", 64, 3840), "fps": integer("Frames per second", 1, 60), "fitMode": {"type": "string", "enum": ["fit", "fill"], "description": "Export image fitting: fit letterboxes; fill crops to the frame, useful for full-screen TikTok"}}, ["type", "expectedRevision"]), False),
    tool("list_jobs", "Read a page of local jobs, failures, log tails and output asset IDs. Jobs are not finished until status says completed.", obj(PAGINATION)),
    tool("cancel_job", "Cancel a queued or running local job and terminate its process group. Source media and past outputs remain.", obj({"jobId": string("Local job ID", 150)}, ["jobId"]), False),
    tool("list_revisions", "Page the revision audit history. Restore adds a new revision and retains prior versions.", obj(PAGINATION)),
    tool("get_revision_shot", "Read one shot from a historical revision without changing current state.", obj({"revision": integer("Historical revision"), "shotId": SHOT_ID}, ["revision", "shotId"])),
    tool("restore_revision", "Restore an earlier project snapshot by creating a new revision; immutable media and audit history are retained. The whole project state is restored.", obj({"revision": integer("Snapshot to restore"), "expectedRevision": REVISION, "actor": ACTOR}, ["revision", "expectedRevision", "actor"]), False),
    tool("list_missions", "Read agent missions, scoped shot IDs, assignment, base revisions and review status.", obj(PAGINATION)),
    tool("create_mission", "Record a scoped instruction for Claude or Codex. Records the mission only; it does not pretend an external agent is running.", obj({"text": string("Actionable direction and acceptance criteria", 12000), "shotIds": {"type": "array", "items": SHOT_ID, "maxItems": 100}, "assignedTo": {"type": "string", "enum": ["claude", "codex", "any"]}, "expectedRevision": REVISION, "actor": ACTOR}, ["text", "shotIds", "assignedTo", "expectedRevision", "actor"]), False),
    tool("diagnostics", "Read installed-program diagnostics and current local service readiness. Installation does not prove provider authentication.", obj()),
    tool("studio_audit", "Audit actual cinema coverage, missing references, voices, takes and the explicit manual lip-sync checklist. An audit never approves a face or performance automatically.", obj()),
]
TOOLS_BY_NAME = {t["name"]: t for t in TOOLS}


class StudioHTTPError(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status = status
        self.detail = detail


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise StudioHTTPError(502, "The local studio API must not redirect requests")


class StudioClient:
    def __init__(self, url):
        parsed = urlparse(url)
        if (parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "::1"}
                or parsed.username or parsed.password or parsed.path not in {"", "/"}
                or parsed.query or parsed.fragment):
            raise ValueError("Studio MCP requires a loopback HTTP URL without credentials or a path")
        self.url = url.rstrip("/")
        self.token = None
        self.opener = build_opener(ProxyHandler({}), NoRedirects())

    def request(self, method, path, body=None, retry=True):
        if not path.startswith("/api/"):
            raise ValueError("Only the studio API is accessible")
        headers = {"Accept": "application/json"}
        if method != "GET":
            if self.token is None:
                self.token = self.request("GET", "/api/session")["token"]
            headers.update({"X-Studio-Token": self.token, "Content-Type": "application/json"})
        data = json.dumps(body, ensure_ascii=False, allow_nan=False).encode() if body is not None else None
        req = Request(self.url+path, data=data, headers=headers, method=method)
        try:
            with self.opener.open(req, timeout=30) as reply:
                raw = reply.read(MAX_REPLY_BYTES+1)
            if len(raw) > MAX_REPLY_BYTES:
                raise StudioHTTPError(413, "Studio response exceeded the bounded MCP reply size")
            return json.loads(raw)
        except HTTPError as exc:
            if exc.code == 403 and method != "GET" and retry:
                self.token = None
                return self.request(method, path, body, False)
            raw = exc.read(16000).decode("utf-8", "replace")
            try:
                detail = json.loads(raw)
            except json.JSONDecodeError:
                detail = {"error": raw}
            raise StudioHTTPError(exc.code, detail) from None
        except (URLError, TimeoutError) as exc:
            raise StudioHTTPError(503, "Local studio is unavailable. Start studio.py serve first. " + str(exc)) from None


def validate(value, schema, path="arguments"):
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, dict):
            raise ValueError(path + " must be an object")
        missing = set(schema.get("required", []))-set(value)
        if missing:
            raise ValueError(path + " missing: " + ", ".join(sorted(missing)))
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            unknown = set(value)-set(properties)
            if unknown:
                raise ValueError(path + " unknown: " + ", ".join(sorted(unknown)))
        for key in value:
            if key in properties:
                validate(value[key], properties[key], path+"."+key)
    elif kind == "array":
        if not isinstance(value, list) or len(value) > schema.get("maxItems", 10000):
            raise ValueError(path + " is not a bounded array")
        for item in value:
            validate(item, schema.get("items", {}), path+"[]")
    elif kind == "string":
        if not isinstance(value, str) or not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", 100000):
            raise ValueError(path + " is not a bounded string")
    elif kind in {"integer", "number"}:
        required_type = int if kind == "integer" else (int, float)
        if isinstance(value, bool) or not isinstance(value, required_type) or not math.isfinite(value):
            raise ValueError(path + " must be a finite " + kind)
        if value < schema.get("minimum", -math.inf) or value > schema.get("maximum", math.inf):
            raise ValueError(path + " is outside its allowed range")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(path + " is not an allowed value")


def page(rows, args):
    offset, limit = args.get("offset", 0), args.get("limit", 25)
    return {"items": rows[offset:offset+limit], "offset": offset, "limit": limit,
            "total": len(rows), "nextOffset": offset+limit if offset+limit < len(rows) else None}


def command(client, args, kind=None, payload=None):
    result = client.request("POST", "/api/command", {
        "expectedRevision": args["expectedRevision"], "actor": args["actor"],
        "type": kind or args["type"], "payload": payload if payload is not None else args["payload"]})
    return {k: result[k] for k in ("revision", "event") if k in result}


def call_tool(client, name, args):
    if name not in TOOLS_BY_NAME:
        raise ValueError("Unknown tool: " + str(name))
    validate(args, TOOLS_BY_NAME[name]["inputSchema"])
    if name == "get_project":
        result = client.request("GET", "/api/project")
        p = result["project"]
        return {"revision": result["revision"], "project": {k: p.get(k) for k in ("id", "title", "schemaVersion", "fps", "totalFrames", "chapters", "sets", "characters", "voices", "settings")},
                "counts": {"shots": len(p.get("shots", [])), "clips": len(p.get("timeline", {}).get("clips", [])), "missions": len(p.get("missions", []))},
                "tracks": p.get("timeline", {}).get("tracks", [])}
    if name in {"get_shot", "list_shots", "get_timeline", "list_missions"}:
        result = client.request("GET", "/api/project")
        p = result["project"]
        if name == "get_shot":
            shot = next((s for s in p["shots"] if s["id"] == args["shotId"]), None)
            if shot is None:
                raise ValueError("Shot not found")
            return {"revision": result["revision"], "shot": shot}
        if name == "list_shots":
            rows = [{k: s.get(k) for k in ("id", "chapterId", "setId", "startFrame", "endFrame", "durationFrames", "action", "status", "renderStatus", "selectedTakeId")} | {"cameraMovement": s.get("camera", {}).get("movement")}
                    for s in p["shots"] if not args.get("chapterId") or s.get("chapterId") == args["chapterId"]]
            return {"revision": result["revision"], **page(rows, args)}
        if name == "get_timeline":
            return {"revision": result["revision"], "tracks": p["timeline"]["tracks"], **page(p["timeline"]["clips"], args)}
        return {"revision": result["revision"], **page(p.get("missions", []), args)}
    if name == "get_shot_package":
        return client.request("GET", "/api/package/" + quote(args["shotId"], safe=""))
    if name in {"list_media", "list_revisions"}:
        state = client.request("GET", "/api/state")
        rows = state["assets" if name == "list_media" else "revisions"]
        if name == "list_media":
            rows = [r for r in rows if (not args.get("kind") or r.get("kind") == args["kind"]) and (not args.get("characterId") or r.get("characterId") == args["characterId"])]
        return {"revision": state["revision"], **page(rows, args)}
    if name == "apply_command":
        return command(client, args)
    if name == "set_camera_preset":
        return command(client, args, "camera.preset", {k: v for k,v in args.items() if k in {"shotId", "preset", "options"}})
    if name == "import_media":
        return client.request("POST", "/api/assets/import", args)
    if name == "queue_job":
        return client.request("POST", "/api/jobs", args)
    if name == "list_jobs":
        return page(client.request("GET", "/api/jobs")["jobs"], args)
    if name == "cancel_job":
        return client.request("POST", "/api/jobs/" + quote(args["jobId"], safe="") + "/cancel", {})
    if name == "get_revision_shot":
        result = client.request("GET", "/api/revisions/" + str(args["revision"]))
        shot = next((s for s in result["project"]["shots"] if s["id"] == args["shotId"]), None)
        if shot is None:
            raise ValueError("Shot not found in revision")
        return {"revision": result["revision"], "shot": shot}
    if name == "restore_revision":
        return command(client, args, "revision.restore", {"revision": args["revision"]})
    if name == "create_mission":
        mission = {"id": "mission_" + uuid.uuid4().hex[:16], "text": args["text"], "shotIds": args["shotIds"],
                   "assignedTo": args["assignedTo"], "status": "queued", "baseRevision": args["expectedRevision"]}
        return command(client, args, "mission.add", {"mission": mission})
    if name == "diagnostics":
        return client.request("GET", "/api/diagnostics")
    if name == "studio_audit":
        return client.request("GET", "/api/audit")
    raise ValueError("Tool not implemented")


def dispatch(message, client):
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
        return {"jsonrpc": "2.0", "id": message.get("id") if isinstance(message, dict) else None,
                "error": {"code": -32600, "message": "Invalid JSON-RPC request"}}
    # Notifications have no result and must never reach call_tool.
    if "id" not in message:
        return None
    request_id = message["id"]
    if request_id is None or isinstance(request_id, bool) or not isinstance(request_id, (str, int)):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request ID"}}
    response = {"jsonrpc": "2.0", "id": request_id}
    method, params = message["method"], message.get("params", {})
    try:
        if not isinstance(params, dict):
            raise ValueError("params must be an object")
        if method == "initialize":
            version = params.get("protocolVersion", "2025-11-25")
            response["result"] = {"protocolVersion": version if version in PROTOCOLS else "2025-11-25",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "angle-mort-local", "version": "0.1.0"},
                "instructions": "Read revision before edits. All mutations share the local studio history. Whitebox renders are previs, not corrected cinema. Provider generation is a separate budgeted operation."}
        elif method == "ping":
            response["result"] = {}
        elif method == "tools/list":
            response["result"] = {"tools": TOOLS}
        elif method == "tools/call":
            try:
                result = call_tool(client, params.get("name"), params.get("arguments", {}))
                response["result"] = {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, allow_nan=False)}],
                                      "structuredContent": result if isinstance(result, dict) else {"result": result}, "isError": False}
            except (ValueError, KeyError, StudioHTTPError) as exc:
                detail = {"error": str(exc)}
                if isinstance(exc, StudioHTTPError):
                    detail = {"httpStatus": exc.status, "error": exc.detail}
                response["result"] = {"content": [{"type": "text", "text": json.dumps(detail, ensure_ascii=False)}], "isError": True}
        else:
            response["error"] = {"code": -32601, "message": "Method not found"}
    except (ValueError, TypeError) as exc:
        response["error"] = {"code": -32602, "message": str(exc)}
    except Exception as exc:
        print("MCP error: " + type(exc).__name__, file=sys.stderr, flush=True)
        response["error"] = {"code": -32603, "message": "Internal studio adapter error; inspect local stderr"}
    return response


def serve(url="http://127.0.0.1:8765"):
    client = StudioClient(url)
    source = sys.stdin.buffer
    while True:
        raw = source.readline(MAX_MESSAGE_BYTES+1)
        if not raw:
            return 0
        if len(raw) > MAX_MESSAGE_BYTES:
            print("MCP message exceeds 2 MiB limit", file=sys.stderr, flush=True)
            return 1
        if not raw.strip():
            continue
        try:
            message = json.loads(raw, parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Non-finite JSON")))
            response = dispatch(message, client)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False, allow_nan=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    sys.exit(serve(parser.parse_args().url))
