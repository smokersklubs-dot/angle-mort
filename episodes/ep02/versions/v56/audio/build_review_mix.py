#!/usr/bin/env python3
"""Mix the immutable dialogue guide with a documented historical ambience bed."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import wave

import numpy as np

ROOT = Path(__file__).resolve().parent
RATE = 48000
SAMPLES = RATE * 8
GUIDE_SHA = "8bf3c2b23358ad394b8707fe45b7f831f263c2f564d9be34ff0a5d09bbf2bce6"
SOURCE_PATH = "episodes/ep01/source_v47/MONTAGE/AUDIO/05_AMBIANCE_RECONSTITUEE.wav"
SOURCE_COMMIT = "9cdcfb56656d6d5d37755f73f0c0d10284620575"
SOURCE_SHA = "d1dcde34169ee593e82e88b4588575ec9523913222d6d6fb21b2e55d491a1a32"
EXCERPT_SHA = "c0e1ea793c6004d567db363726a043fc3fbd252d020a64ab9ef057a29d2d2f12"
VOICE_GAIN_DB = -2.0
AMBIENCE_TARGET_RMS_DBFS = -38.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stats(samples: np.ndarray) -> dict:
    peak = float(np.max(np.abs(samples)))
    rms = float(np.sqrt(np.mean(samples.astype(np.float64) ** 2)))
    return {
        "sample_peak_dbfs": 20 * math.log10(max(peak, 1e-12)),
        "rms_dbfs": 20 * math.log10(max(rms, 1e-12)),
        "absolute_peak": peak,
        "samples_at_or_above_full_scale": int(np.count_nonzero(np.abs(samples) >= 1)),
    }


def decode(path: Path) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le",
        "-acodec", "pcm_f32le", "-ar", str(RATE), "-ac", "2", "pipe:1",
    ])
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).astype(np.float64)


def main() -> None:
    guide_path = ROOT / "guide.wav"
    ambience_path = ROOT / "ambience_A5_142_150.wav"
    out_path = ROOT / "review_mix.wav"
    assert sha(guide_path) == GUIDE_SHA, "The original dialogue guide must remain unchanged"
    assert sha(ambience_path) == EXCERPT_SHA, "The verified A5 excerpt must remain unchanged"
    with wave.open(str(guide_path), "rb") as reader:
        assert reader.getframerate() == RATE and reader.getnchannels() == 1
        assert reader.getsampwidth() == 2 and reader.getnframes() == SAMPLES
        voice = np.frombuffer(reader.readframes(SAMPLES), dtype="<i2").astype(np.float64) / 32768
    ambience = decode(ambience_path)
    assert ambience.shape == (SAMPLES, 2)
    before = stats(ambience)
    ambience_gain_db = min(0.0, AMBIENCE_TARGET_RMS_DBFS - before["rms_dbfs"])
    ambience_gain = 10 ** (ambience_gain_db / 20)
    voice_gain = 10 ** (VOICE_GAIN_DB / 20)
    envelope = np.ones(SAMPLES, dtype=np.float64)
    fade_in = round(0.03 * RATE)
    fade_out = round(0.05 * RATE)
    envelope[:fade_in] = np.linspace(0, 1, fade_in)
    envelope[-fade_out:] = np.linspace(1, 0, fade_out)
    bed = ambience * ambience_gain * envelope[:, None]
    vocal = np.repeat((voice * voice_gain)[:, None], 2, axis=1)
    mix = vocal + bed
    assert np.max(np.abs(mix)) < 1, "No clipping or limiting may be introduced"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(RATE),
        "-ac", "2", "-i", "pipe:0", "-c:a", "pcm_s24le", str(out_path),
    ], input=mix.astype("<f4").tobytes(), check=True)
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_name,sample_fmt,sample_rate,channels,duration:format=duration,size",
        "-of", "json", str(out_path),
    ]))
    decoded = decode(out_path)
    assert decoded.shape == (SAMPLES, 2)
    conversion_error = float(np.max(np.abs(decoded - mix)))
    assert conversion_error < 2 / (2 ** 23)
    measured = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(out_path), "-af",
        "loudnorm=I=-16:TP=-1:LRA=11:print_format=json", "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    match = re.search(r'\{\s*"input_i"[\s\S]+?\}', measured.stderr)
    assert match, "Loudness measurement must be present"
    loudness = json.loads(match.group(0))
    measurements = {
        "integrated_lufs": float(loudness["input_i"]),
        "true_peak_dbtp": float(loudness["input_tp"]),
        "loudness_range_lu": float(loudness["input_lra"]),
        "measurement_only": "FFmpeg loudnorm first-pass input values; no loudness normalization was written to review_mix.wav.",
    }
    assert measurements["true_peak_dbtp"] < -1.0, "Final review mix needs at least 1 dB of true-peak headroom"
    report = {
        "version": "V56", "shot_id": "P02_S01", "date": "2026-12-03",
        "status": "technical_review_mix_not_artistically_approved",
        "duration_seconds": 8, "sample_rate": RATE, "channels": 2,
        "samples_per_channel": SAMPLES, "output_codec": "pcm_s24le",
        "dialogue": {"source": "guide.wav", "sha256": GUIDE_SHA,
                     "gain_db": VOICE_GAIN_DB, "gain_linear": voice_gain,
                     "pan": "identical centre signal in left and right channels",
                     "timing_speed_pitch": "unchanged",
                     "source_peak_note": "Carla original PCM contains 10 isolated positive full-scale samples; lowering the mix gain adds headroom but does not restore any previously limited waveform."},
        "ambience": {
            "source_repository_path": SOURCE_PATH, "source_commit": SOURCE_COMMIT,
            "source_url": f"https://raw.githubusercontent.com/smokersklubs-dot/angle-mort/{SOURCE_COMMIT}/{SOURCE_PATH}",
            "source_sha256": SOURCE_SHA,
            "excerpt": ambience_path.name, "excerpt_sha256": sha(ambience_path),
            "source_start_seconds": 142, "source_end_seconds": 150,
            "source_start_sample": 6816000, "source_end_sample_exclusive": 7200000,
            "source_format": "pcm_f32le, 48000 Hz, stereo, 150 seconds",
            "excerpt_method": "FFmpeg atrim by exact sample indices; floating-point PCM preserved",
            "excerpt_sample_identity": "Byte-identical PCM verified against original source samples at extraction; current excerpt SHA matches that verified artifact.",
            "historical_evidence": [
                "source_v47/MONTAGE/LIRE_MOI.txt identifies A4 as old Carla and A6 as possibly voice-contaminated residual; neither is used.",
                "source_v47/MONTAGE/DIALOGUES.csv ends the last historical Carla line at 140.7316 seconds, before this excerpt.",
                "versions/v55/carla_audio_provenance_v55.json records this exact A5 source SHA-256.",
                "versions/v55/CARLA_V55_MIX_NOTES.md uses A5 as the reconstructed ambience excluding A4/A6 in voice replacement windows.",
            ],
            "asr_report": "ambience_independent_transcription.json",
            "rms_target_dbfs_before_boundary_fades": AMBIENCE_TARGET_RMS_DBFS,
            "gain_db": ambience_gain_db, "gain_linear": ambience_gain,
            "boundary_fades_seconds": {"in": 0.03, "out": 0.05},
            "original_excerpt_levels": before, "mixed_bed_levels": stats(bed),
            "limitation": "Historical partial reconstructed ambience, not a complete isolated effects master. Automatic checks support absence of intelligible dialogue; listening review remains pending.",
        },
        "mix_processing": "Fixed -2 dB dialogue gain, measured attenuation and short boundary fades on ambience, addition in float, PCM24 output. No time stretch, pitch change, compression, limiting or loudness normalization.",
        "mix_levels_before_pcm24": stats(mix), "mix_levels_after_pcm24": stats(decoded),
        "loudness": measurements, "probe": probe,
        "max_float_to_pcm24_error": conversion_error,
        "guide_sha256_after_mix": sha(guide_path),
        "output_sha256": sha(out_path), "output_bytes": out_path.stat().st_size,
        "listening_review": "pending", "lip_sync_review": "separate picture review",
    }
    (ROOT / "review_mix_qa.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"path": str(out_path), "sha256": report["output_sha256"],
                      "format": "48 kHz stereo PCM24", "duration": 8,
                      "voice_gain_db": VOICE_GAIN_DB, "ambience_gain_db": ambience_gain_db,
                      "loudness": measurements}, ensure_ascii=False))


if __name__ == "__main__":
    main()
