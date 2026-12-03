#!/usr/bin/env python3
"""Make a short, clearly labelled before/after voice review clip (no generation)."""
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_carla_voice_v55 import VERSION, REPO, rel, sha, probe, loudness


def main():
    out = VERSION / "outputs"
    before = REPO / "episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4"
    after = out / "ANGLE_MORT_EP01_YOUTUBE_16x9_V55_VOIX_TRAVAIL.mp4"
    target = out / "ANGLE_MORT_CARLA_AVANT_APRES_V55.mp4"
    labels = VERSION / "scripts" / "comparison_labels"
    labels.mkdir(exist_ok=True)
    text = {
        "before_title": "AVANT · ANCIENNE VOIX DE CARLA",
        "before_note": "Épisode 1 · image et son de la version V52",
        "after_title": "APRÈS · CARLA STUDIO",
        "after_note": "Nouvelle voix intégrée · lèvres du plan V52 à reprendre",
    }
    for name, value in text.items():
        (labels / f"{name}.txt").write_text(value)
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    chains = []
    for index, name in enumerate(("before", "after")):
        chains.append(
            f"[{index}:v]trim=start=105.25:end=110.125,setpts=PTS-STARTPTS,"
            f"drawbox=x=0:y=0:w=iw:h=74:color=black@0.78:t=fill,"
            f"drawtext=fontfile={font}:textfile={labels / (name + '_title.txt')}:fontcolor=white:fontsize=28:x=30:y=23,"
            f"drawbox=x=0:y=660:w=iw:h=60:color=black@0.78:t=fill,"
            f"drawtext=fontfile={font}:textfile={labels / (name + '_note.txt')}:fontcolor=white:fontsize=22:x=30:y=680[v{index}]"
        )
        chains.append(
            f"[{index}:a]atrim=start=105.25:end=110.125,asetpts=PTS-STARTPTS,"
            "afade=t=in:st=0:d=0.015,afade=t=out:st=4.86:d=0.015"
            f"[a{index}]"
        )
    chains.append("[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(before), "-i", str(after),
        "-filter_complex", ";".join(chains), "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-threads", "2",
        "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "256k",
        "-ar", "48000", "-movflags", "+faststart", str(target),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-v", "error", "-xerror", "-i", str(target), "-f", "null", "-"
    ], check=True, capture_output=True)
    info = probe(target)
    thumb = out / "CARLA_COMPARAISON_V55_APRES.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-ss", "6.5", "-i", str(target),
        "-frames:v", "1", "-q:v", "2", str(thumb),
    ], check=True)
    result = {
        "path": rel(target), "sha256": sha(target),
        "duration": float(info["format"]["duration"]),
        "sourceEpisodeWindow": [105.25, 110.125],
        "beforeWindow": [0, 4.875], "afterWindow": [4.875, 9.75],
        "voiceId": "980776d39aa34c288620ff31e298a333",
        "imageSource": "V52", "lipSyncStatus": "not_redone", "fullDecode": "passed",
        "listeningReview": "pending", "pronunciationReview": "pending",
        "posterPath": rel(thumb), "loudness": loudness(target),
    }
    (VERSION / "carla_comparison_qa_v55.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
