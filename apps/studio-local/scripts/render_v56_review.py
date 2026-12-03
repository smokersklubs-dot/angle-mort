#!/usr/bin/env python3
"""Render the received P02_S01 image and review mix through the studio job queue.

This temporary montage is separate from the season workspace. It does not
select a take, change V55 or call a generation provider.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
sys.path.insert(0, str(APP_ROOT))

from studio import media
from studio.jobs import Jobs, TERMINAL
from studio.store import Store

VERSION = REPO_ROOT / 'episodes/ep02/versions/v56'


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def render(workspace=None):
    raw = VERSION / 'raw/P02_S01_MAGI2_RAW.mp4'
    mix = VERSION / 'audio/review_mix.wav'
    target = VERSION / 'outputs/ANGLE_MORT_EP02_P02_S01_V56_REVIEW_16x9.mp4'
    for path in (raw, mix):
        if not path.is_file():
            raise ValueError('Média de revue absent : ' + str(path))
    if target.exists():
        raise ValueError('La revue V56 existe déjà ; la conserver et créer une autre version pour une reprise.')
    mix_meta = media.probe(mix, 'audio')
    if not mix_meta.get('hasAudio') or abs(mix_meta['duration'] - 8) > 1 / 48000:
        raise ValueError('Le mix de revue doit durer exactement huit secondes.')
    workspace = Path(workspace).expanduser().resolve() if workspace else Path(tempfile.mkdtemp(prefix='angle-mort-v56-render-'))
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError('La revue exige un espace temporaire vide ou nouveau.')
    store = Store(workspace, repo_root=REPO_ROOT,
                  seed_path=REPO_ROOT / 'projects/studio-v55/content/project.json', seed_media=False)
    state = store.get_project()
    picture = store.import_asset(raw, label='P02_S01 — MAGI-2 brut', role='cinema_take_raw')
    sound = store.import_asset(mix, label='P02_S01 — mix de revue V56', role='review_mix')
    for track, asset, label in [('V1', picture, 'Image reçue, revue uniquement'),
                                ('A1', sound, 'Mix de revue, vitesse originale')]:
        state = store.command(state['revision'], 'timeline.clip.add', {'clip': {
            'id': 'clip_v56_review_' + track.lower(), 'trackId': track, 'assetId': asset['id'],
            'label': label, 'shotId': 'P02_S01', 'startFrame': 3600, 'inFrame': 0,
            'durationFrames': 192, 'speed': 1, 'gainDb': 0, 'muted': False,
            'fadeInFrames': 0, 'fadeOutFrames': 0, 'crop': {'mode': 'fit', 'x': .5, 'y': .5},
        }}, actor='codex-v56-review')
    queue = Jobs(store, workers=1)
    try:
        job = queue.enqueue({'type': 'export', 'expectedRevision': state['revision'],
            'profile': 'youtube', 'startFrame': 3600, 'endFrame': 3792,
            'width': 1920, 'height': 1080, 'fps': 24})
        print(json.dumps({'jobId': job['id'], 'revision': job['revision'], 'workspace': str(workspace),
                          'status': 'queued'}, ensure_ascii=False), flush=True)
        deadline = time.monotonic() + 300
        while time.monotonic() < deadline:
            job = store.get_job(job['id'])
            if job['status'] in TERMINAL:
                break
            time.sleep(.25)
        else:
            queue.cancel(job['id'])
            raise RuntimeError('Le rendu de revue a dépassé cinq minutes et a été annulé.')
        if job['status'] != 'completed':
            raise RuntimeError(job.get('error') or 'Rendu de revue non terminé : ' + job['status'])
        output = store.asset_path(job['outputAssets'][0])
        probe = json.loads(subprocess.run([media.executable('ffprobe'), '-v', 'error', '-show_streams',
            '-show_format', '-of', 'json', str(output)], capture_output=True, check=True).stdout)
        video = next(s for s in probe['streams'] if s['codec_type'] == 'video')
        audio = next(s for s in probe['streams'] if s['codec_type'] == 'audio')
        if (video['width'], video['height'], video['avg_frame_rate'], int(video['nb_frames'])) != (1920, 1080, '24/1', 192):
            raise RuntimeError('Cadence, dimensions ou nombre d’images inattendus dans le rendu.')
        if abs(float(probe['format']['duration']) - 8) > .001 or int(audio['sample_rate']) != 48000:
            raise RuntimeError('Durée ou fréquence audio inattendue dans le rendu.')
        subprocess.run([media.executable('ffmpeg'), '-v', 'error', '-i', str(output), '-map', '0:v:0',
                        '-map', '0:a:0', '-f', 'null', '-'], capture_output=True, check=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(output, target)
        report_dir = VERSION / 'qa/render_job'
        report_dir.mkdir(parents=True, exist_ok=True)
        job_dir = workspace / 'jobs' / job['id']
        for name in ('project.json', 'filtergraph.txt', 'export-manifest.json'):
            shutil.copy2(job_dir / name, report_dir / name)
        (report_dir / 'job.json').write_text(json.dumps(job, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (report_dir / 'ffprobe.json').write_text(json.dumps(probe, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        result = {
            'version': 'V56', 'shotId': 'P02_S01', 'status': 'completed', 'jobId': job['id'],
            'frozenRevision': job['revision'], 'isolatedReviewWorkspace': True,
            'seasonTimelineModified': False, 'takeSelected': False,
            'output': str(target.relative_to(REPO_ROOT)), 'outputSha256': sha256(target),
            'inputs': [{'path': str(path.relative_to(REPO_ROOT)), 'sha256': sha256(path),
                        'assetId': asset['id']} for path, asset in ((raw, picture), (mix, sound))],
            'video': {'width': 1920, 'height': 1080, 'fps': 24, 'frames': 192, 'durationSeconds': 8,
                      'sourceTrimSeconds': [0, 8], 'speed': 1},
            'audio': {'sampleRate': 48000, 'channels': audio['channels'], 'codec': audio['codec_name'],
                      'speed': 1, 'note': 'Studio audio-track mix, stereo conversion, safety limiter and AAC encoding. No time stretch or pitch change requested.'},
            'technicalChecks': {'fullDecode': 'passed', 'dimensions': 'passed', 'frameCount': 'passed',
                                'duration': 'passed', 'audioStream': 'passed'},
            'artisticApproval': False, 'listeningReview': 'pending',
        }
        (VERSION / 'qa/render_provenance.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        return result
    finally:
        queue.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Rendre la première prise E2 dans une file de revue séparée.')
    parser.add_argument('--workspace', type=Path)
    args = parser.parse_args()
    print(json.dumps(render(args.workspace), ensure_ascii=False, indent=2))
