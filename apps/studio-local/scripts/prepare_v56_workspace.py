#!/usr/bin/env python3
"""Import the real P02_S01 review take into a NEW V55-based workspace.

No provider request, automatic take selection or timeline change is made here.
An existing prepared workspace is reopened without rewriting the user's edits.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sqlite3

from prepare_v55_workspace import APP_ROOT, REPO_ROOT, prepare as prepare_v55
from studio import media
from studio.store import Store, StudioError
from studio.quality import audit_project

DEFAULT_MANIFEST = REPO_ROOT / 'projects/studio-v56/content/media-integration-v56.json'


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def repo_file(relative):
    path = (REPO_ROOT / relative).resolve()
    if not path.is_relative_to(REPO_ROOT) or not path.is_file():
        raise ValueError('Fichier V56 absent du dépôt : ' + str(relative))
    return path


def prepare(workspace, manifest_path=DEFAULT_MANIFEST):
    workspace = Path(workspace).expanduser().resolve()
    manifest_path = Path(manifest_path).expanduser().resolve()
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    signature = sha256(manifest_path)
    if manifest.get('version') != 'V56' or manifest.get('shotId') != 'P02_S01':
        raise ValueError('Le manifeste doit décrire P02_S01, version V56.')
    marker = workspace / 'v56-initialization.json'
    database = workspace / 'studio.sqlite3'

    # Check before Store opens SQLite or the V55 initializer copies any assets.
    if database.exists():
        with sqlite3.connect(database.as_uri() + '?mode=ro', uri=True) as db:
            row = db.execute('SELECT revision,data FROM current_project WHERE id=1').fetchone()
        if not row or json.loads(row[1]).get('id') != manifest['baseProjectId']:
            raise ValueError('Ce dossier contient déjà un autre projet. Choisir un nouveau dossier pour V56.')
        if not marker.is_file():
            raise ValueError('Ce dossier contient déjà un travail. Le conserver et choisir une nouvelle copie V56.')
        saved = json.loads(marker.read_text(encoding='utf-8'))
        if saved.get('manifestSha256') != signature:
            raise ValueError('Ce dossier utilise un autre lot V56. Choisir une nouvelle copie de travail.')
        return {'workspace': str(workspace), 'revision': row[0], 'status': 'existing_v56_preserved'}
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError('Préparer V56 dans un dossier vide ou nouveau.')

    seed = json.loads(repo_file('projects/studio-v55/content/project.json').read_text(encoding='utf-8'))
    if seed['id'] != manifest['baseProjectId']:
        raise ValueError('Le conducteur V55 ne correspond pas au manifeste V56.')
    source_shot = next(s for s in seed['shots'] if s['id'] == manifest['shotId'])
    if seed['fps'] != manifest['fps'] or source_shot['durationFrames'] != manifest['durationFrames']:
        raise ValueError('Durée ou cadence incompatible avec le découpage V55.')

    entries = manifest['files']
    keys = [entry['key'] for entry in entries]
    if len(keys) != len(set(keys)) or not {'marvin', 'carla', 'guide', 'take'} <= set(keys):
        raise ValueError('Le lot doit contenir les deux auditions, le guide et la vidéo réelle.')
    paths = {}
    for entry in entries:
        path = repo_file(entry['path'])
        if sha256(path) != entry['sha256']:
            raise ValueError('Empreinte différente du lot annoncé : ' + entry['path'])
        paths[entry['key']] = path
    assembly_path = repo_file(manifest['audioAssembly'])
    assembly = json.loads(assembly_path.read_text(encoding='utf-8'))
    if assembly['shot_id'] != source_shot['id'] or assembly['format']['duration_seconds'] != 8:
        raise ValueError('Guide audio incompatible avec P02_S01.')
    if len(assembly['placements']) != len(source_shot['dialogue']):
        raise ValueError('Le guide doit contenir exactement les deux répliques V55.')
    output_hashes = {entry['path']: entry['sha256'] for entry in assembly['outputs']}
    for key in ('marvin', 'carla', 'guide'):
        if sha256(paths[key]) != output_hashes.get(paths[key].name):
            raise ValueError('Le média audio ne correspond pas au guide contrôlé : ' + key)
        audio_meta = media.probe(paths[key], 'audio')
        if not audio_meta.get('hasAudio'):
            raise ValueError('Le média audio ne contient pas de son : ' + key)
    movie_meta = media.probe(paths['take'], 'video')
    if (abs(movie_meta.get('duration', 0) - 8) > 1 / manifest['fps'] or
            abs(movie_meta.get('fps', 0) - manifest['fps']) > 0.01):
        raise ValueError('La vidéo de revue doit durer huit secondes à la cadence du conducteur.')
    take_info = manifest['take']
    if not take_info.get('providerJobId') or take_info.get('model') != 'magi_2':
        raise ValueError('Le vrai job MAGI-2 doit être indiqué dans le manifeste.')
    generation_path = repo_file(take_info['generationPath'])
    for index, placement in enumerate(assembly['placements']):
        line = source_shot['dialogue'][index]
        if line['speaker'] != placement['speaker'] or line['text'] != placement['text']:
            raise ValueError('La prise audio ne correspond pas au texte V55.')

    base = prepare_v55(workspace)
    store = Store(workspace, repo_root=REPO_ROOT)
    state = store.get_project()
    original_timeline = json.dumps(state['project']['timeline'], sort_keys=True)
    original_shot = next(s for s in state['project']['shots'] if s['id'] == source_shot['id'])
    original_shot = json.loads(json.dumps(original_shot))
    assets = {}
    for entry in entries:
        assets[entry['key']] = store.import_asset(paths[entry['key']], label=entry['label'],
            role=entry.get('role', 'reference'), characterId=entry.get('characterId'))
    for key in ('marvin', 'carla', 'guide'):
        if not assets[key].get('metadata', {}).get('hasAudio'):
            raise ValueError('Le média audio importé ne contient pas de son : ' + key)
    movie = assets['take']
    meta = movie.get('metadata', {})
    if movie['kind'] != 'video' or abs(meta.get('duration', 0) - 8) > 1 / manifest['fps']:
        raise ValueError('La prise de revue doit être une vraie vidéo de huit secondes.')

    def command(kind, payload):
        nonlocal state
        state = store.command(state['revision'], kind, payload, actor='codex-v56')

    take = {
        'id': take_info['id'], 'assetId': movie['id'], 'status': 'received',
        'provider': take_info['provider'], 'model': take_info['model'],
        'providerJobId': take_info['providerJobId'], 'inFrame': 0,
        'durationFrames': manifest['durationFrames'],
        'audioGuideAssetId': assets['guide']['id'],
        'auditionAssetIds': {speaker: assets[speaker]['id'] for speaker in ('marvin', 'carla')},
        'generationRecord': {'path': take_info['generationPath'], 'sha256': sha256(generation_path)},
        'audioAssemblyRecord': {'path': manifest['audioAssembly'], 'sha256': sha256(assembly_path)},
        'notes': take_info['notes'],
        'checks': {'selectedForEdit': False, 'artisticReviewComplete': False,
                   'lipSyncApproved': False, 'integratedIntoEpisode': False},
    }
    if 'raw' in assets:
        take['sourceVideoAssetId'] = assets['raw']['id']
    if 'reviewMix' in assets:
        take['reviewMixAssetId'] = assets['reviewMix']['id']
    command('take.add', {'shotId': source_shot['id'], 'take': take})

    # The untrimmed WAVs retain their original lead-in. Associating them with a
    # word's startFrame would introduce 0.256/0.299 s of delay in the UI helper.
    # Keep the dialogue links/timings untouched; the complete guide is the
    # sample-exact montage reference attached to the take above.
    for index, placement in enumerate(assembly['placements']):
        words = placement['aligned_words']
        existing = original_shot['dialogue'][index].get('notes', '')
        detail = (
            f"V56 : nouvelle audition {placement['voice_name']} importée ({assets[placement['speaker']]['id']}). "
            f"WAV source entier à placer à {placement['offset_seconds']:.3f} s dans le plan ; "
            f"mots annoncés par le fournisseur de {words[0]['start_seconds']:.3f} à {words[-1]['end_seconds']:.3f} s. "
            "Ne pas placer ce WAV entier au début du premier mot. Le guide de huit secondes lié à la prise fait foi. "
            "Texte, profil de voix, fenêtres V55 et liaison audio de la réplique conservés ; écoute et lèvres à contrôler."
        )
        command('dialogue.update', {'shotId': source_shot['id'], 'index': index,
                                  'patch': {'notes': (existing + '\n' + detail).strip()}})
    command('shot.update', {'shotId': source_shot['id'], 'patch': {'userNotes': (
        original_shot.get('userNotes', '') + '\nV56 : première prise cinéma reçue pour revue, non sélectionnée. '
        'Auditions séparées et guide exact de huit secondes disponibles dans les médias. '
        'La présence de cette prise ne termine pas le plan ni l’épisode.'
    ).strip()}})
    mission_id = 'mission_v56_p02_s01_review'
    review_summary = manifest.get('reviewSummary', 'Contrôle artistique en attente.')
    command('mission.add', {'mission': {'id': mission_id, 'assignedTo': 'any', 'shotIds': [source_shot['id']],
        'text': review_summary + '\nContrôler P02_S01 V56 : raccord E1, visages MASTER, voix et décalages audio, lèvres et grillz, '
                'regards, vêtements, axe caméra, départ vers le véhicule et lecture. Comparer à la source ; '
                'sélectionner et placer la prise dans la timeline seulement après la revue.'}})
    command('mission.update', {'missionId': mission_id, 'patch': {'status': 'review',
        'result': review_summary + '\nVraie vidéo MAGI-2, deux auditions et guide audio importés. Prise received ; aucune sélection '
                  'ni insertion dans le montage. Les plans et dialogues V55 restent conservés.'}})
    if json.dumps(state['project']['timeline'], sort_keys=True) != original_timeline:
        raise RuntimeError('La préparation V56 ne doit pas modifier la timeline.')
    report = audit_project(state['project'], store.get_assets(), workspace, verify_hashes=True)
    result = {'workspace': str(workspace), 'revision': state['revision'], 'baseRevision': base['revision'],
              'status': 'received_for_review', 'manifestSha256': signature, 'shotId': source_shot['id'],
              'takeId': take['id'], 'selected': False, 'timelineChanged': False,
              'assetIds': {key: asset['id'] for key, asset in assets.items()}, 'audit': report}
    marker.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description='Préparer une copie V56 avec le premier plan E2 à contrôler.')
    parser.add_argument('--workspace', type=Path, default=APP_ROOT / 'workspace-v56')
    parser.add_argument('--manifest', type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    try:
        result = prepare(args.workspace, args.manifest)
    except (OSError, ValueError, KeyError, StopIteration, sqlite3.Error, StudioError) as error:
        parser.exit(2, 'Préparation V56 : ' + str(error) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
