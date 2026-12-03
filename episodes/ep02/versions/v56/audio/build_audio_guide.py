#!/usr/bin/env python3
"""Rebuild P02_S01's guide from the two existing, immutable HeyGen takes.

No speech synthesis, resampling, gain, speed or pitch processing is performed.
Python's standard library writes deterministic 16-bit, 48 kHz mono WAV files.
"""

from __future__ import annotations

import array
import hashlib
import json
import math
from pathlib import Path
import sys
import urllib.request
import wave


ROOT = Path(__file__).resolve().parent
RATE = 48000
DURATION = 8
TAKES = {
    "marvin": {
        "offset_samples": 35712,
        "expected_bytes": 196994,
        "sha256": "6dcc60d3e659e47aa186bee03dfac41c987167918a6bb0f890a85289b75f24b5",
    },
    "carla": {
        "offset_samples": 189648,
        "expected_bytes": 262754,
        "sha256": "812959e2cd81790a5ce0aac8b216940c046af46edaadd00086d248168d456ca6",
    },
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_wav(path: Path, data: bytes) -> None:
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(data)


def levels(data: bytes) -> dict:
    samples = array.array("h", data)
    if sys.byteorder != "little":
        samples.byteswap()
    peak = max(abs(s) for s in samples)
    mean = sum(samples) / len(samples)
    rms = math.sqrt(sum(s * s for s in samples) / len(samples))
    full_scale_indices = [i for i, s in enumerate(samples) if s in (-32768, 32767)]
    longest_run = current_run = 0
    previous = -2
    for index in full_scale_indices:
        current_run = current_run + 1 if index == previous + 1 else 1
        longest_run = max(longest_run, current_run)
        previous = index
    return {
        "sample_count": len(samples),
        "peak_sample": peak,
        "peak_dbfs": round(20 * math.log10(peak / 32768), 4) if peak else None,
        "rms_dbfs": round(20 * math.log10(rms / 32768), 4) if rms else None,
        "dc_offset_sample_units": round(mean, 6),
        "full_scale_sample_count": len(full_scale_indices),
        "longest_full_scale_run_samples": longest_run,
    }


def main() -> None:
    guide = bytearray(DURATION * RATE * 2)
    placements = []
    original_regions = []
    outputs = []
    for speaker, spec in TAKES.items():
        provenance = json.loads((ROOT / f"{speaker}_tts_provenance.json").read_text())
        pcm_path = ROOT / f"{speaker}_original.pcm"
        if not pcm_path.exists():
            data = urllib.request.urlopen(provenance["result"]["audio_url"], timeout=60).read()
            if len(data) != spec["expected_bytes"] or sha256(data) != spec["sha256"]:
                raise ValueError(f"Downloaded {speaker} take does not match the recorded original")
            pcm_path.write_bytes(data)
        data = pcm_path.read_bytes()
        if len(data) != spec["expected_bytes"] or sha256(data) != spec["sha256"]:
            raise ValueError(f"{speaker} original take has changed")
        if data[:4] in (b"RIFF", b"OggS", b"fLaC") or len(data) % 2:
            raise ValueError(f"{speaker} expected raw signed 16-bit little-endian PCM")

        start = spec["offset_samples"]
        count = len(data) // 2
        end = start + count
        if end > DURATION * RATE:
            raise ValueError("Take exceeds the eight-second guide")
        if any(start < prev_end and end > prev_start for prev_start, prev_end in original_regions):
            raise ValueError("Overlapping takes would replace samples")
        original_regions.append((start, end))
        guide[start * 2:end * 2] = data
        wav_path = ROOT / f"{speaker}_original.wav"
        write_wav(wav_path, data)
        offset = start / RATE

        def shifted(items: list[dict]) -> list[dict]:
            return [
                {
                    "text": item["text"],
                    "start_seconds": round(item["start_time"] + offset, 6),
                    "end_seconds": round(item["end_time"] + offset, 6),
                }
                for item in items
            ]

        placements.append({
            "speaker": speaker,
            "dialogue_id": f"P02_S01_L0{len(placements) + 1}",
            "text": provenance["request"]["text"],
            "provider": provenance["provider"],
            "voice_id": provenance["request"]["voiceId"],
            "voice_name": provenance["voiceName"],
            "original_pcm": pcm_path.name,
            "original_wav": wav_path.name,
            "source_sha256": sha256(data),
            "offset_samples": start,
            "offset_seconds": offset,
            "sample_count": count,
            "end_sample_exclusive": end,
            "end_seconds": end / RATE,
            "sample_duration_seconds": count / RATE,
            "provider_duration_seconds": provenance["result"]["duration"],
            "duration_difference_seconds": count / RATE - provenance["result"]["duration"],
            "aligned_words": shifted(provenance["result"]["original_words"]),
            "aligned_characters": shifted(provenance["result"]["original_characters"]),
            "levels": levels(data),
            "sample_identity_verified": bytes(guide[start * 2:end * 2]) == data,
        })
        for path in (pcm_path, wav_path):
            payload = path.read_bytes()
            outputs.append({"path": path.name, "bytes": len(payload), "sha256": sha256(payload)})

    guide_path = ROOT / "guide.wav"
    write_wav(guide_path, bytes(guide))
    with wave.open(str(guide_path), "rb") as check:
        assert check.getnchannels() == 1 and check.getsampwidth() == 2
        assert check.getframerate() == RATE and check.getnframes() == DURATION * RATE
        assert check.readframes(DURATION * RATE) == bytes(guide)
    payload = guide_path.read_bytes()
    outputs.append({"path": guide_path.name, "bytes": len(payload), "sha256": sha256(payload)})
    report = {
        "version": "V56",
        "shot_id": "P02_S01",
        "date": "2026-12-03",
        "format": {"encoding": "pcm_s16le", "sample_rate": RATE, "channels": 1,
                   "sample_count": DURATION * RATE, "duration_seconds": DURATION},
        "picture_fps": 24,
        "picture_frame_count": 192,
        "processing": "Original PCM samples copied without gain, fade, resampling, time stretch, pitch shift or speech synthesis; zero padding only.",
        "ambience": "none",
        "timing_source": "Provider word and character timestamps shifted by sample-exact source offsets; not an independently measured phoneme alignment.",
        "spoken_windows_provider_seconds": [
            {"speaker": p["speaker"], "start": p["aligned_words"][0]["start_seconds"],
             "end": p["aligned_words"][-1]["end_seconds"]} for p in placements
        ],
        "zero_padding_seconds": [
            [0, original_regions[0][0] / RATE],
            [original_regions[0][1] / RATE, original_regions[1][0] / RATE],
            [original_regions[1][1] / RATE, DURATION],
        ],
        "placements": placements,
        "guide_levels": levels(bytes(guide)),
        "technical_status": "Sample identity, WAV format, duration and non-overlap verified. Carla's source and the unchanged guide contain 10 positive full-scale samples; audible clipping has not been assessed.",
        "source_peak_review": "Carla reaches +32767 in the original provider PCM. No clipping is introduced by this assembly, which copies samples unchanged and never overlaps voices. Source peaks require listening review; no corrective gain or resynthesis has been applied.",
        "listening_review": "pending",
        "artistic_approval": "pending",
        "outputs": outputs,
    }
    (ROOT / "audio_assembly.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"guide": str(guide_path), "sha256": outputs[-1]["sha256"],
                      "duration": DURATION, "spoken_windows": report["spoken_windows_provider_seconds"],
                      "technical_status": report["technical_status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
