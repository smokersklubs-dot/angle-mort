#!/usr/bin/env python3
"""Rebuild the V55 Carla voice workprint from the single approved-voice job.

No generation call. Preserves the provider PCM samples and the V52 video streams.
Requires Python, NumPy, SciPy, ffmpeg and ffprobe. Run from any working directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import subprocess
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.io import wavfile

VERSION = pathlib.Path(__file__).resolve().parents[1]
REPO = pathlib.Path(__file__).resolve().parents[5]
SR = 48000
N = 150 * SR
VOICE_ID = "980776d39aa34c288620ff31e298a333"
LINE_SPECS = [
    ("L01", "P01", "Non. Derrière l’épicerie, c’est bloqué.", 5, 105.9, 109.55, 106.16869, 109.1408),
    ("L02", "P03", "Faut voir.", 2, 113.1, 114.35, 113.3525, 114.0464),
    ("L03", "P05", "Tu vois le barrage ? Ils nous attendent au tournant.", 9, 122.25, 125.35, 122.51108, 125.08083),
    ("L04", "P07", "De réfléchir avant de foncer.", 5, 129.7, 132.35, 129.9796, 132.0816),
    ("L05", "P08", "Il sait déjà.", 3, 139.321, 140.7316, 139.463, 140.706),
]


def run(args, **kw):
    return subprocess.run([str(x) for x in args], check=True, **kw)


def sha(path):
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rel(path):
    return str(pathlib.Path(path).relative_to(REPO))


def dump(path, obj):
    pathlib.Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)
    ]))


def decode(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "f32le",
        "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "2", "pipe:1",
    ])
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).copy()


def rms(a):
    return float(np.sqrt(np.mean(np.asarray(a, dtype=np.float64) ** 2)))


def db(a):
    return 20 * math.log10(max(1e-12, rms(a)))


def corr(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def normalize_text(text):
    return "".join(c.lower() for c in text if c.isalnum())


def wav16(path, samples):
    """Wrap provider int16 samples unchanged: no resampling, gain or time stretch."""
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.asarray(samples, dtype="<i2").tobytes())


def write_float_audio(path, samples):
    run([
        "ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2",
        "-i", "pipe:0", "-c:a", "pcm_s24le", str(path),
    ], input=np.asarray(samples, dtype="<f4").tobytes())


def export(source, mixed_wav, destination):
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(source), "-i", str(mixed_wav),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "0:s?", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "320k", "-ar", str(SR), "-c:s", "copy",
        "-map_metadata", "0", "-metadata", "title=ANGLE MORT E01 V55 — voix Carla, montage de travail",
        "-metadata", "comment=Nouvelle voix CARLA STUDIO. Images V52 conservées. Synchronisation labiale à reprendre.",
        "-t", "150", "-movflags", "+faststart", str(destination),
    ])
    return probe(destination)


def video_hash(path):
    return subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-c:v", "copy",
        "-f", "hash", "-hash", "sha256", "pipe:1",
    ], text=True).strip()


def audio_hash(path):
    return subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-c:a", "copy",
        "-f", "hash", "-hash", "sha256", "pipe:1",
    ], text=True).strip()


def loudness(path):
    p = run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af",
        "loudnorm=I=-16:TP=-1:LRA=11:print_format=json", "-f", "null", "-",
    ], capture_output=True, text=True)
    text = p.stderr
    result = json.loads(text[text.rfind("{"):text.rfind("}") + 1])
    return {
        "integratedLufs": float(result["input_i"]),
        "truePeakDbtp": float(result["input_tp"]),
        "loudnessRangeLu": float(result["input_lra"]),
        "measurementOnly": True,
        "globalNormalizationApplied": False,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-video", action="store_true", help="Build WAVs, manifests and audio QA only")
    args = parser.parse_args()
    outputs = VERSION / "outputs"
    outputs.mkdir(parents=True, exist_ok=True)
    source_request = VERSION / "carla_synthesis.json"
    request = json.loads(source_request.read_text())
    assert request["voiceId"] == VOICE_ID
    assert request["returnedModel"] is None, "Do not infer a provider model."
    assert request["outputFormat"]["sample_rate_hertz"] == SR
    assert request["outputFormat"]["num_channels"] == 1
    pcm_path = outputs / "CARLA_STUDIO_V55_PROVIDER_ORIGINAL.pcm"
    if not pcm_path.exists():
        with urllib.request.urlopen(request["result"]["audio_url"], timeout=30) as response:
            pcm_path.write_bytes(response.read())
    raw = pcm_path.read_bytes()
    assert len(raw) % 2 == 0 and not raw.startswith(b"RIFF")
    sample_i16 = np.frombuffer(raw, dtype="<i2")
    actual_duration = len(sample_i16) / SR
    announced_duration = request["result"]["duration"]
    assert abs(actual_duration - announced_duration) < 1 / SR
    voice = sample_i16.astype(np.float64) / 32768
    saturated = (sample_i16 == -32768) | (sample_i16 == 32767)
    take = outputs / "CARLA_STUDIO_V55_TAKE01.wav"
    wav16(take, sample_i16)
    with wave.open(str(take), "rb") as reader:
        assert reader.readframes(reader.getnframes()) == raw

    source_dir = REPO / "episodes/ep01/versions/v52/outputs"
    originals = {
        "youtube": source_dir / "ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4",
        "tiktok": source_dir / "ANGLE_MORT_EP01_TIKTOK_9x16_V52.mp4",
    }
    source_mix = decode(originals["youtube"])
    assert len(source_mix) >= N
    source_mix = source_mix[:N]
    mix = source_mix.astype(np.float64).copy()
    voice_track = np.zeros_like(mix)
    modified = np.zeros(N, dtype=bool)
    stem_root = REPO / "episodes/ep01/source_v47/MONTAGE/AUDIO"
    stems = {}
    for key, filename in {
        "old_carla": "04_CARLA_ANCIENNE.wav",
        "ambience": "05_AMBIANCE_RECONSTITUEE.wav",
        "residual": "06_SON_SOURCE_RESIDUEL.wav",
        "marvin": "03_MARVIN.wav",
    }.items():
        sr, samples = wavfile.read(stem_root / filename)
        assert sr == SR and samples.shape == (N, 2)
        stems[key] = samples

    old, ambience, residual = [stems[k] for k in ("old_carla", "ambience", "residual")]
    words = request["result"]["original_words"]
    lines, audits = [], []
    cursor = 0
    for line_id, shot, text, count, win_start, win_end, old_start, old_end in LINE_SPECS:
        line_words = words[cursor:cursor + count]
        cursor += count
        assert normalize_text(" ".join(w["text"] for w in line_words)) == normalize_text(text)
        first, last = line_words[0]["start_time"], line_words[-1]["end_time"]
        cut_start = max(0, round((first - .080) * SR))
        cut_end = min(len(sample_i16), round((last + .120) * SR))
        clip = sample_i16[cut_start:cut_end]
        clip_path = outputs / f"CARLA_STUDIO_V55_{line_id}.wav"
        wav16(clip_path, clip)

        # Add 80 ms guard around the old dialogue window. Original mix is fully
        # removed in the entire supplied window, with 40 ms crossfades outside it.
        outer_start = round((win_start - .080) * SR)
        outer_end = round((win_end + .080) * SR)
        length = outer_end - outer_start
        fade_n = round(.040 * SR)
        weight = np.ones(length, dtype=np.float64)
        ramp = .5 - .5 * np.cos(np.linspace(0, math.pi, fade_n))
        weight[:fade_n] = ramp
        weight[-fade_n:] = ramp[::-1]

        core_start, core_end = round(win_start * SR), round(win_end * SR)
        original_stem_sum = old[core_start:core_end].astype(np.float64) + ambience[core_start:core_end] + residual[core_start:core_end]
        master = source_mix[core_start:core_end].astype(np.float64)
        master_gain = float(np.sum(master * original_stem_sum) / np.sum(original_stem_sum ** 2))

        # Match the ambience level on speech-free shoulders. A6 is not restored:
        # it demonstrably contains correlated old voice, and L05 is ambiguous.
        left_indices = np.arange(round((win_start - .300) * SR), round((win_start - .060) * SR))
        right_indices = np.arange(round((win_end + .060) * SR), round((win_end + .300) * SR))
        assert float(np.max(np.abs(old[left_indices]))) < 1e-6
        assert float(np.max(np.abs(old[right_indices]))) < 1e-6
        edge_gains = []
        for indices in (left_indices, right_indices):
            edge_gains.append(rms(source_mix[indices]) / max(1e-12, rms(ambience[indices])))
        ambience_gain = np.linspace(*edge_gains, length)
        bed = ambience[outer_start:outer_end].astype(np.float64) * ambience_gain[:, None]

        # Place the first new word at the first old word. Keep the provider rate
        # and pitch unchanged; shorter takes leave genuine silence afterwards.
        clip_global_start = round(old_start * SR) - (round(first * SR) - cut_start)
        offset = clip_global_start - outer_start
        assert offset >= 0 and offset + len(clip) <= length
        voice_local = np.zeros(length, dtype=np.float64)
        clean_clip = clip.astype(np.float64) / 32768
        handle_fade = min(round(.008 * SR), len(clean_clip) // 2)
        clean_clip[:handle_fade] *= np.linspace(0, 1, handle_fade)
        clean_clip[-handle_fade:] *= np.linspace(1, 0, handle_fade)
        voice_local[offset:offset + len(clip)] = clean_clip
        old_active = old[round(old_start * SR):round(old_end * SR)]
        new_active = voice[round(first * SR):round(last * SR)]
        desired_gain = rms(old_active) * master_gain / max(1e-12, rms(new_active))

        # Uniform gain only. Reserve headroom without changing articulation,
        # sample rate, pitch or the retained background. No global normalization.
        ceiling = .84
        allowed_gain = float("inf")
        for channel in range(2):
            positive = voice_local > 1e-8
            negative = voice_local < -1e-8
            if np.any(positive):
                allowed_gain = min(allowed_gain, float(np.min((ceiling - bed[positive, channel]) / voice_local[positive])))
            if np.any(negative):
                allowed_gain = min(allowed_gain, float(np.min((-ceiling - bed[negative, channel]) / voice_local[negative])))
        gain = min(desired_gain, max(0, allowed_gain))
        assert gain > 0
        replacement = bed + gain * voice_local[:, None]
        mix[outer_start:outer_end] = (1 - weight[:, None]) * source_mix[outer_start:outer_end] + weight[:, None] * replacement
        voice_track[outer_start:outer_end] += weight[:, None] * gain * voice_local[:, None]
        modified[outer_start:outer_end] |= weight > 0
        assert not np.any(stems["marvin"][outer_start:outer_end]), "Replacement overlaps Marvin."
        # The old A4 and A6 paths have coefficient exactly zero in all five cores.
        assert np.all(weight[core_start - outer_start:core_end - outer_start] == 1)

        line_words_global = [{
            "text": w["text"],
            "start": round(old_start + w["start_time"] - first, 6),
            "end": round(old_start + w["end_time"] - first, 6),
        } for w in line_words]
        entry = {
            "id": line_id, "shotId": shot, "speaker": "Carla", "text": text,
            "voiceId": VOICE_ID, "voiceChoiceStatus": "approved", "takeStatus": "review",
            "lipSyncStatus": "not_redone", "listeningReview": "pending", "pronunciationReview": "pending",
            "path": rel(clip_path), "sha256": sha(clip_path),
            "sampleRate": SR, "channels": 1, "sampleFormat": "pcm_s16le",
            "duration": len(clip) / SR, "sourceTake": rel(take),
            "sourceSampleStart": cut_start, "sourceSampleEnd": cut_end,
            "sourceWordStart": first, "sourceWordEnd": last,
            "globalClipStart": clip_global_start / SR,
            "globalClipEnd": (clip_global_start + len(clip)) / SR,
            "globalSpeechStart": old_start, "globalSpeechEnd": old_start + last - first,
            "oldSpeechStart": old_start, "oldSpeechEnd": old_end,
            "originalDialogueWindow": [win_start, win_end],
            "replacementOuterWindow": [outer_start / SR, outer_end / SR],
            "handleBeforeSeconds": first - cut_start / SR,
            "handleAfterSeconds": cut_end / SR - last,
            "mixGain": gain, "mixGainDb": 20 * math.log10(gain),
            "desiredRmsGain": desired_gain, "headroomGainCapped": gain < desired_gain - 1e-8,
            "ambienceEdgeGains": edge_gains, "originalMasterGain": master_gain,
            "speed": 1, "pitchShift": 0, "words": line_words_global,
        }
        lines.append(entry)
        audits.append({
            "id": line_id, "window": [win_start, win_end],
            "oldCarlaRmsDbfs": db(old[core_start:core_end]),
            "residualRmsDbfs": db(residual[core_start:core_end]),
            "ambienceRmsDbfs": db(ambience[core_start:core_end]),
            "oldCarlaResidualCorrelation": corr(old[core_start:core_end], residual[core_start:core_end]),
            "oldCarlaAmbienceCorrelation": corr(old[core_start:core_end], ambience[core_start:core_end]),
            "masterVersusStemSumCorrelation": corr(master, original_stem_sum),
            "excludedSources": ["A4 old Carla", "A6 residual"],
            "coefficientOfOriginalMixInDialogueWindow": 0,
            "newVoiceOnlySource": rel(clip_path),
        })

    assert cursor == len(words)
    outside_difference = float(np.max(np.abs(mix[~modified] - source_mix[~modified])))
    assert outside_difference == 0
    assert np.max(np.abs(mix)) < 1
    mix_path = outputs / "ANGLE_MORT_EP01_MIX_V55_VOIX_TRAVAIL.wav"
    voice_track_path = outputs / "CARLA_STUDIO_V55_PISTE_ALIGNEE.wav"
    write_float_audio(mix_path, mix)
    write_float_audio(voice_track_path, voice_track)

    timeline = {
        "version": "V55", "episode": "ANGLE MORT E01", "duration": 150, "fps": 24,
        "provider": "HeyGen", "voiceId": VOICE_ID, "voiceName": request["voiceName"],
        "providerModel": None, "providerModelNote": "Not returned by the provider; not inferred.",
        "voiceChoiceStatus": "approved", "takeStatus": "review", "lipSyncStatus": "not_redone",
        "listeningReview": "pending", "pronunciationReview": "pending",
        "takePath": rel(take), "mixPath": rel(mix_path), "voiceTrackPath": rel(voice_track_path),
        "sampleRate": SR, "lines": lines,
    }
    dump(VERSION / "carla_audio_timeline_v55.json", timeline)
    exports = {}
    if not args.skip_video:
        paths = {
            "youtube": outputs / "ANGLE_MORT_EP01_YOUTUBE_16x9_V55_VOIX_TRAVAIL.mp4",
            "tiktok": outputs / "ANGLE_MORT_EP01_TIKTOK_9x16_V55_VOIX_TRAVAIL.mp4",
        }
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = {key: pool.submit(export, originals[key], mix_path, path) for key, path in paths.items()}
            for key, future in futures.items():
                info = future.result()
                path = paths[key]
                video = next(s for s in info["streams"] if s["codec_type"] == "video")
                audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
                before_hash, after_hash = video_hash(originals[key]), video_hash(path)
                assert before_hash == after_hash
                run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"], capture_output=True)
                exports[key] = {
                    "path": rel(path), "sha256": sha(path), "duration": float(info["format"]["duration"]),
                    "width": video["width"], "height": video["height"], "frameCount": int(video["nb_frames"]),
                    "fps": video["avg_frame_rate"], "videoCodec": video["codec_name"],
                    "audioCodec": audio["codec_name"], "audioSampleRate": int(audio["sample_rate"]),
                    "audioChannels": audio["channels"], "videoBitstreamUnchanged": before_hash == after_hash,
                    "videoBitstreamHash": after_hash, "fullDecode": "passed", "lipSyncStatus": "not_redone",
                }
        timeline["exports"] = exports
        dump(VERSION / "carla_audio_timeline_v55.json", timeline)

    qa = {
        "version": "V55", "status": "voice_replaced_workprint_review_required",
        "listeningReview": "pending", "pronunciationReview": "pending",
        "synthesisCalls": 1, "sourceRequest": rel(source_request), "providerModel": None,
        "pcm": {
            "path": rel(pcm_path), "sha256": sha(pcm_path), "bytes": len(raw),
            "sampleCount": len(sample_i16), "sampleFormat": "signed 16-bit little-endian mono",
            "sampleRate": SR, "announcedDuration": announced_duration, "measuredDuration": actual_duration,
            "durationDifferenceSeconds": actual_duration - announced_duration,
            "formatEvidence": "Requested 48000 Hz mono PCM; byte count / 2 / 48000 agrees with provider duration within one sample. Float32 interpretation gives non-finite values. WAV payload checked byte-for-byte identical.",
            "wavEncapsulationPayloadIdentical": True,
            "sourceSaturatedSamples": int(saturated.sum()), "sourceSaturatedSampleRatio": float(saturated.mean()),
            "declipApplied": False, "speedChanged": False, "pitchChanged": False,
        },
        "mix": {
            "duration": 150, "sampleCount": N, "sampleRate": SR, "channels": 2,
            "outsideReplacementWindowsMaxDifferenceBeforeEncoding": outside_difference,
            "marvinOverlapSamples": 0, "oldCarlaAndResidualExcludedInAllFiveDialogueWindows": True,
            "mixSamplePeak": float(np.max(np.abs(mix))), "newClipGainOnly": True,
            "ambienceMethod": "A5 historical reconstructed ambience, level matched on speech-free shoulders. A4 and A6 excluded within five dialogue windows. Original V52 mix retained everywhere else, with short crossfades outside speech windows.",
            "ambienceLimitation": "A5 is a partial historical reconstruction, not an isolated complete effects master. Exact original effects are not guaranteed inside the five replacement windows, particularly L05. Listening review required.",
            "aacReencoded": True, "videoReencodedInFullExports": False,
        },
        "residualAudit": audits, "lines": lines, "exports": exports,
        "loudness": loudness(mix_path),
        "checksNotPerformed": [
            "Human/perceptual listening: no audio listening tool was used.",
            "ASR verification: no additional paid or generation job was submitted.",
            "Artistic voice-performance approval.",
            "New lip sync: V52 image streams are unchanged and do not match the new cadence yet.",
        ],
        "sourceHashes": {
            rel(path): sha(path) for path in [source_request, *originals.values(),
                stem_root / "04_CARLA_ANCIENNE.wav", stem_root / "05_AMBIANCE_RECONSTITUEE.wav",
                stem_root / "06_SON_SOURCE_RESIDUEL.wav", stem_root / "03_MARVIN.wav"]
        },
    }
    if exports:
        audio_hashes = {key: audio_hash(REPO / value["path"]) for key, value in exports.items()}
        assert len(set(audio_hashes.values())) == 1
        qa["encodedAudioQA"] = {
            "identicalAacBitstreamInBothExports": True,
            "hash": audio_hashes["youtube"],
            "loudness": loudness(REPO / exports["youtube"]["path"]),
        }
    dump(VERSION / "carla_audio_qa_v55.json", qa)
    dump(VERSION / "carla_audio_provenance_v55.json", {
        "version": "V55", "date": request["date"], "provider": request["provider"],
        "voiceId": VOICE_ID, "voiceName": request["voiceName"],
        "voiceChoiceStatus": "approved", "takeStatus": "review", "providerModel": None,
        "synthesisCalls": 1, "noAdditionalGenerationInBuild": True,
        "requestPath": rel(source_request), "rawPcmPath": rel(pcm_path),
        "sourceHashes": qa["sourceHashes"],
        "products": [
            {"path": rel(path), "bytes": path.stat().st_size, "sha256": sha(path)}
            for path in sorted(outputs.iterdir()) if path.is_file()
        ],
        "construction": "Provider PCM wrapped losslessly, five timestamp cuts, gain and placement only; V52 video streams copied. A4 and A6 excluded in five voice windows; A5 ambience used with speech-free level calibration.",
        "lipSyncStatus": "not_redone", "artisticApproval": "pending",
        "listeningReview": "pending", "pronunciationReview": "pending",
    })
    print(json.dumps({"status": qa["status"], "lines": len(lines), "exports": exports, "loudness": qa["loudness"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
