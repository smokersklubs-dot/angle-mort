"""Deterministic production checks. Artistic approval is deliberately separate."""
from __future__ import annotations

import hashlib
import math
from pathlib import Path


def _coverage(intervals, end):
    merged = []
    for start, stop in sorted(intervals):
        start, stop = max(0, start), min(end, stop)
        if stop <= start:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], stop)
        else:
            merged.append([start, stop])
    gaps, cursor = [], 0
    for start, stop in merged:
        if start > cursor:
            gaps.append([cursor, start])
        cursor = stop
    if cursor < end:
        gaps.append([cursor, end])
    return merged, gaps


def audit_project(project, assets, workspace=None, verify_hashes=False):
    """Inspect an immutable snapshot; never mistake proxies or whiteboards for film."""
    checks = []

    def add(level, code, message, **context):
        checks.append(dict(level=level, code=code, message=message, **context))

    fps = project.get('fps', 24)
    if not isinstance(fps, (int, float)) or not math.isfinite(fps) or fps <= 0:
        return {'status': 'blocked', 'checks': [{'level': 'error', 'code': 'fps_invalid', 'message': 'Cadence de projet invalide.'}]}
    total = max(0, int(project.get('totalFrames', 0)))
    asset_map = {a['id']: a for a in assets}
    tracks = {t['id']: t for t in project.get('timeline', {}).get('tracks', [])}
    video, audio = [], []
    root = Path(workspace).resolve() if workspace else None
    for asset in assets:
        if root:
            path = (root / asset.get('path', '')).resolve()
            if not path.is_relative_to(root / 'media') or not path.is_file():
                add('error', 'media_missing', 'Un média enregistré est absent du coffre local.', assetId=asset['id'])
            elif verify_hashes and asset.get('sha256'):
                digest = hashlib.sha256()
                with path.open('rb') as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b''):
                        digest.update(block)
                if digest.hexdigest() != asset['sha256']:
                    add('error', 'media_changed', 'L’empreinte du média ne correspond plus à l’import.', assetId=asset['id'])
    for clip in project.get('timeline', {}).get('clips', []):
        asset, track = asset_map.get(clip.get('assetId')), tracks.get(clip.get('trackId'))
        if not asset or not track:
            add('error', 'clip_reference_missing', 'Un clip référence une piste ou un média absent.', clipId=clip.get('id'))
            continue
        start = clip.get('startFrame', 0)
        duration = clip.get('durationFrames', 0)
        speed = clip.get('speed', 1)
        source_in = clip.get('inFrame', 0)
        if duration <= 0 or speed <= 0 or start < 0 or source_in < 0:
            add('error', 'clip_range_invalid', 'Plage ou vitesse de clip invalide.', clipId=clip.get('id'))
            continue
        source_duration = asset.get('metadata', {}).get('duration')
        if source_duration and (source_in + duration * speed) / fps > source_duration + 1 / fps:
            add('error', 'clip_source_exceeded', 'Le clip dépasse la durée du média source.', clipId=clip.get('id'))
        if start + duration > total:
            add('warning', 'clip_outside_project', 'Un clip dépasse la durée planifiée du projet.', clipId=clip.get('id'))
        if track.get('muted') or clip.get('muted'):
            continue
        interval = [start, start + duration]
        if track.get('kind') == 'video':
            video.append(interval)
        if track.get('kind') == 'audio':
            if not asset.get('metadata', {}).get('hasAudio'):
                add('error', 'silent_audio_source', 'Une piste audio utilise un média sans flux audio.', clipId=clip.get('id'))
            else:
                audio.append(interval)
    video_ranges, video_gaps = _coverage(video, total)
    audio_ranges, audio_gaps = _coverage(audio, total)
    if not video_ranges:
        add('error', 'no_film_clip', 'Le montage ne contient aucun clip vidéo actif.')
    elif video_gaps:
        add('warning', 'video_gaps', 'Des plages planifiées ne contiennent pas encore de clip vidéo. Elles seraient noires dans un export de cette plage.', rangesFrames=video_gaps)
    if audio_gaps:
        add('warning', 'audio_gaps', 'Des plages sont silencieuses dans le montage actuel.', rangesFrames=audio_gaps)
    shots = project.get('shots', [])
    missing_takes = [s['id'] for s in shots if not s.get('selectedTakeId')]
    if missing_takes:
        add('warning', 'shots_without_take', 'Des plans du conducteur n’ont pas encore de prise cinéma sélectionnée.', shotIds=missing_takes)
    for voice in project.get('voices', []):
        reference = voice.get('referenceAssetId')
        if reference and reference not in asset_map:
            add('error', 'voice_reference_missing', 'Une voix référence un média absent.', voiceId=voice['id'])
        if voice.get('status') != 'approved':
            add('info', 'voice_not_approved', 'Ce profil vocal reste à valider avant de remplacer la voix de référence.', voiceId=voice['id'])
    errors = sum(c['level'] == 'error' for c in checks)
    warnings = sum(c['level'] == 'warning' for c in checks)
    return {
        'status': 'blocked' if errors else 'needs_review' if warnings else 'ready_for_review',
        'fps': fps,
        'durations': {
            'plannedSeconds': total / fps,
            'videoCoveredSeconds': sum(b-a for a, b in video_ranges) / fps,
            'audioCoveredSeconds': sum(b-a for a, b in audio_ranges) / fps,
            'lastVideoFrame': max((b for a, b in video_ranges), default=0),
        },
        'counts': {'assets': len(assets), 'shots': len(shots), 'clips': len(project.get('timeline', {}).get('clips', [])), 'errors': errors, 'warnings': warnings},
        'checks': checks,
        'manualReview': [
            'Identité et vêtements conformes aux références MASTER.',
            'Marvin : lèvres mobiles, dents inférieures liées à la mâchoire, grillz articulés sans plaque dorée figée.',
            'Bouche au repos avant la réplique, fermeture naturelle après, synchronisation vérifiée avec la voix approuvée.',
            'Regards, positions, accessoires et raccords de caméras conservés.',
            'Écouter le mix exporté et vérifier toute la lecture des versions 16:9 et 9:16.',
        ],
        'note': 'Ces contrôles de structure et de fichiers ne constituent pas une validation visuelle, labiale ou artistique.'
    }
