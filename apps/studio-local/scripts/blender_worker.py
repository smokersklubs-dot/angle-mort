"""Trusted Blender worker. Invoked only by studio.blender_bridge, not arbitrary scripts.

Preserves the native V53 set geometry; applies a frozen local project to a new
file or frame. White proxies and technical jaw motion never imply cinema QA.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Euler, Matrix, Vector


def load_builder(path):
    spec = importlib.util.spec_from_file_location("angle_mort_v53_builder", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.MATS.update({m.name: m for m in bpy.data.materials})
    return module


def sample(keys, frame, defaults):
    keys = sorted(keys, key=lambda x: x["frame"])
    if not keys:
        return defaults
    left = keys[0]
    right = keys[-1]
    if frame <= left["frame"]:
        return {**defaults, **left}
    if frame >= right["frame"]:
        return {**defaults, **right}
    for a, b in zip(keys, keys[1:]):
        if a["frame"] <= frame <= b["frame"]:
            left, right = a, b
            break
    t = (frame-left["frame"]) / max(1, right["frame"]-left["frame"])
    out = dict(defaults)
    for key in ("position", "target", "rotation", "scale"):
        a = left.get(key, defaults.get(key))
        b = right.get(key, a)
        if a is not None:
            out[key] = [x+(y-x)*t for x, y in zip(a, b)]
    for key in ("focalMm", "amount", "pucker"):
        if key in defaults or key in left:
            a = left.get(key, defaults.get(key, 0))
            out[key] = a+(right.get(key, a)-a)*t
    return out


def apply_cameras(base, project):
    """Use target interpolation identical to Three.js, including animated lens."""
    for shot in project["shots"]:
        cam = bpy.data.objects["SHOTCAM_" + shot["id"]]
        data = shot["camera"]
        keys = data.get("keyframes", [])
        if not keys:
            continue
        cam.animation_data_clear()
        cam.data.animation_data_clear()
        offset = Vector(base.SET_OFFSETS[shot["setId"]])
        previous = cam.rotation_euler.copy()
        for frame in range(int(shot["durationFrames"])):
            state = sample(keys, frame, data)
            cam.location = base.B(Vector(state["position"]) + offset)
            direction = base.B(Vector(state["target"]) + offset) - cam.location
            if direction.length < .00001:
                raise ValueError("Camera position equals target for " + shot["id"])
            cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler("XYZ", previous)
            previous = cam.rotation_euler.copy()
            cam.data.lens = state.get("focalMm", data.get("focalMm", 40))
            absolute = shot["startFrame"] + frame + 1
            cam.keyframe_insert("location", frame=absolute)
            cam.keyframe_insert("rotation_euler", frame=absolute)
            cam.data.keyframe_insert("lens", frame=absolute)


def rotation_three_to_blender(values):
    # Basis change, not naive Euler-axis swapping: handles all rotations.
    basis = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    rotation = Euler(tuple(values), "XYZ").to_matrix()
    return (basis @ rotation @ basis.inverted()).to_euler("XYZ")


def require_self_contained_glb(path):
    """Vault models must not pull textures/buffers from outside the vault."""
    with Path(path).open("rb") as stream:
        header = stream.read(20)
        if len(header) != 20:
            raise ValueError("Incomplete binary glTF")
        magic, version, total, json_size, chunk_type = struct.unpack("<4sIIII", header)
        if magic != b"glTF" or version != 2 or chunk_type != 0x4E4F534A or total != Path(path).stat().st_size or json_size > 8*1024*1024:
            raise ValueError("Invalid or oversized binary glTF metadata")
        data = json.loads(stream.read(json_size))
    for resource in data.get("buffers", []) + data.get("images", []):
        uri = resource.get("uri")
        if uri and not uri.startswith("data:"):
            raise ValueError("GLB must embed its textures and buffers; external references are unsupported")


def add_props(base, project, assets):
    for obj in list(bpy.data.objects):
        if obj.name.startswith("LOCAL_PROP_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    count = 0
    for shot in project["shots"]:
        for prop in shot.get("props", []):
            prefix = "LOCAL_PROP_" + shot["id"] + "_" + prop["id"]
            root = base.empty(prefix)
            root["local_prop_id"] = prop["id"]
            root["shot_id"] = shot["id"]
            root["asset_status"] = "PLACEMENT_PROXY"
            asset_id = prop.get("assetId")
            if asset_id:
                path = assets.get(asset_id)
                if not path or not Path(path).is_file():
                    raise ValueError("GLB asset missing from managed vault: " + str(asset_id))
                require_self_contained_glb(path)
                before = set(bpy.data.objects)
                bpy.ops.import_scene.gltf(filepath=path)
                imported = set(bpy.data.objects) - before
                for obj in imported:
                    if obj.parent not in imported:
                        obj.parent = root
                    obj.name = prefix + "__" + obj.name
                root["asset_status"] = "IMPORTED_GLB"
                root["asset_id"] = asset_id
            elif prop.get("type") == "vehicle":
                base.car(prefix + "__VEHICLE", root, bpy.context.scene.collection, van=True)
            else:
                base.box(prefix + "__PLACEMENT", (0, .5, 0), (1, 1, 1), parent=root)
            offset = Vector(base.SET_OFFSETS[shot["setId"]])
            defaults = {"position": prop.get("position", [0, 0, 0]),
                        "rotation": prop.get("rotation", [0, 0, 0]),
                        "scale": prop.get("scale", [1, 1, 1])}
            keys = prop.get("keyframes", [])
            frames = range(shot["durationFrames"]) if keys else [0, shot["durationFrames"]-1]
            previous = None
            for frame in frames:
                state = sample(keys, frame, defaults)
                root.location = base.B(Vector(state["position"]) + offset)
                rotation = rotation_three_to_blender(state["rotation"])
                if previous is not None:
                    rotation.make_compatible(previous)
                root.rotation_euler = rotation
                previous = rotation.copy()
                sx, sy, sz = state["scale"]
                root.scale = (sx, sz, sy)
                for channel in ("location", "rotation_euler", "scale"):
                    root.keyframe_insert(channel, frame=shot["startFrame"]+frame+1)
            start, end = shot["startFrame"]+1, shot["endFrame"]
            visibility = {1: True, max(1, start-1): True, start: False, end: False, end+1: True}
            for obj in base.descendants(root):
                for frame, hidden in sorted(visibility.items()):
                    obj.hide_render = obj.hide_viewport = hidden
                    obj.keyframe_insert("hide_render", frame=frame)
                    obj.keyframe_insert("hide_viewport", frame=frame)
            count += 1
    return count


def apply_performance_overrides(base, project):
    """Optional hand-authored jaw curves; never creates a phoneme alignment."""
    for shot in project["shots"]:
        for actor in shot.get("actors", []):
            name = base.actor_name(actor["id"])
            if not name:
                continue
            curve = actor.get("mouthKeyframes", [])
            if curve:
                for frame in range(shot["durationFrames"]):
                    state = sample(curve, frame, {"amount": 0, "pucker": 0})
                    base.set_mouth(name, state["amount"], shot["startFrame"]+frame+1, state["pucker"])
            for joint, rotation in actor.get("jointOverrides", {}).items():
                if joint not in {"Head", "Shoulder_L", "Shoulder_R", "Elbow_L", "Elbow_R", "Hip_L", "Hip_R", "Knee_L", "Knee_R"}:
                    raise ValueError("Unsupported joint override: " + joint)
                obj = bpy.data.objects[name + "_" + joint]
                for frame in range(shot["startFrame"]+1, shot["endFrame"]+1):
                    obj.rotation_euler = rotation_three_to_blender(rotation)
                    obj.keyframe_insert("rotation_euler", frame=frame)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    request_path = Path(args.request).resolve()
    request = json.loads(request_path.read_text(encoding="utf-8"))
    output = Path(request["output"]).resolve()
    if output.parent != request_path.parent or output.name not in {"frame.png", "ANGLE_MORT_LOCAL.blend"}:
        raise ValueError("Output must be a managed job artifact")
    if output.exists():
        raise ValueError("Refusing to overwrite an existing job artifact")
    base = load_builder(request["sourceBuilder"])
    scene = bpy.data.scenes.get("ANGLE_MORT_S01_PREVIS")
    if scene is None:
        raise ValueError("V53 production scene not found")
    bpy.context.window.scene = scene
    project = request["project"]
    timeline = base.integrate_timeline(project)
    apply_cameras(base, project)
    prop_count = add_props(base, project, request.get("assets", {}))
    apply_performance_overrides(base, project)
    base.key_interpolation()
    raw = json.dumps(project, ensure_ascii=False, sort_keys=True)
    embedded = bpy.data.texts.get("ANGLE_MORT_PROJECT_JSON") or bpy.data.texts.new("ANGLE_MORT_PROJECT_JSON")
    embedded.clear()
    embedded.write(raw)
    scene["sourceProjectSha256"] = hashlib.sha256(raw.encode()).hexdigest()
    scene["localJobId"] = request["jobId"]
    scene["cinema_qa_status"] = "TECHNICAL_PREVIS_NOT_FINAL_CINEMA"
    scene["jaw_timing_status"] = "PROCEDURAL_OR_MANUAL_NOT_APPROVED_PHONEME_ALIGNMENT"
    scene.render.resolution_x = request["width"]
    scene.render.resolution_y = request["height"]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 64
    # Some distribution builds omit OpenImageDenoise. CPU previs must still run.
    scene.cycles.use_denoising = False
    for layer in scene.view_layers:
        layer.cycles.use_denoising = False
    if request["type"] == "blender_frame":
        shot = next(s for s in project["shots"] if s["id"] == request["shotId"])
        scene.frame_set(shot["startFrame"]+request["frame"]+1)
        scene.camera = bpy.data.objects["SHOTCAM_" + shot["id"]]
        scene.render.filepath = str(output)
        bpy.ops.render.render(write_still=True)
    else:
        scene.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
    report = {"jobId": request["jobId"], "output": output.name, "shots": len(timeline),
              "cameras": len([o for o in scene.objects if o.name.startswith("SHOTCAM_")]),
              "scenes": len(bpy.data.scenes), "props": prop_count,
              "frame": scene.frame_current, "blenderVersion": bpy.app.version_string,
              "status": scene["cinema_qa_status"], "projectSha256": scene["sourceProjectSha256"]}
    output.with_suffix(".report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ANGLE_MORT_LOCAL_COMPLETE " + json.dumps(report))


if __name__ == "__main__":
    main()
