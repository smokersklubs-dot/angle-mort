"""Run inside Blender to verify the saved smoke .blend without writing to it."""
import argparse
import json
from pathlib import Path
import sys
import bpy

parser = argparse.ArgumentParser()
parser.add_argument("--report", required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
scene = bpy.data.scenes["ANGLE_MORT_S01_PREVIS"]
bpy.context.window.scene = scene
prop = bpy.data.objects["LOCAL_PROP_E01_S01_qc-van"]
camera = bpy.data.objects["SHOTCAM_E01_S01"]
positions = []
for frame in (1, 288):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    positions.append({"frame": frame, "vehicleBlender": list(prop.matrix_world.translation),
                      "cameraBlender": list(camera.matrix_world.translation), "focalMm": camera.data.lens})
assert all(abs(a-b) < .001 for a,b in zip(positions[0]["vehicleBlender"], (0,-8,0)))
assert all(abs(a-b) < .001 for a,b in zip(positions[1]["vehicleBlender"], (6,-3,0)))
assert positions[0]["cameraBlender"] != positions[1]["cameraBlender"]
assert bpy.data.objects["Marvin_LowerGrillz"].parent.name == "Marvin_Jaw"
assert bpy.data.objects["Marvin_UpperGrillz"].parent.name == "Marvin_Head"
cameras = [o for o in scene.objects if o.name.startswith("SHOTCAM_")]
assert len(cameras) == len(scene.timeline_markers) == 60
assert len(bpy.data.scenes) == 9
report = {"status": "passed", "scenes": len(bpy.data.scenes), "cameras": len(cameras),
          "timelineMarkers": len(scene.timeline_markers), "nativeVehicleAndCameraMotion": positions,
          "lowerGrillzParent": "Marvin_Jaw", "upperGrillzParent": "Marvin_Head",
          "cinemaStatus": scene["cinema_qa_status"]}
Path(args.report).write_text(json.dumps(report, indent=2))
print("ANGLE_MORT_NATIVE_INSPECTION " + json.dumps(report))
