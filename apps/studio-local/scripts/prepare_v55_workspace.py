#!/usr/bin/env python3
"""Create the V55 working copy through the studio store and versioned commands.

Existing workspaces are never replaced. Reopening an already prepared V55 copy
keeps every subsequent user edit. No network or provider generation is involved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[1]
sys.path.insert(0, str(APP_ROOT))

from studio.store import Store, StudioError
from studio.quality import audit_project

CONTENT = REPO_ROOT / 'projects/studio-v55/content'


def repo_file(relative):
    path = (REPO_ROOT / relative).resolve()
    if not path.is_relative_to(REPO_ROOT) or not path.is_file():
        raise ValueError('Fichier V55 absent du dépôt : ' + str(relative))
    return path


def prepare(workspace):
    workspace = Path(workspace).expanduser().resolve()
    manifest_path = CONTENT / 'media-integration-v55.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    signature = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    marker = workspace / 'v55-initialization.json'
    database = workspace / 'studio.sqlite3'

    # Do not let a convenient launcher overwrite the user's current project.
    if database.exists():
        with sqlite3.connect(database.as_uri() + '?mode=ro', uri=True) as db:
            row = db.execute('SELECT revision,data FROM current_project WHERE id=1').fetchone()
        if not row or json.loads(row[1]).get('id') != manifest['projectId']:
            raise ValueError('Ce dossier contient déjà un autre projet. Choisir un nouveau dossier pour V55.')
        if marker.is_file():
            saved = json.loads(marker.read_text(encoding='utf-8'))
            if saved.get('manifestSha256') != signature:
                raise ValueError('Le dossier V55 utilise un autre lot de médias. Choisir une nouvelle copie de travail.')
            return {'workspace': str(workspace), 'revision': row[0], 'status': 'existing_v55_preserved'}
        raise ValueError('Une préparation V55 incomplète existe dans ce dossier. Le conserver et choisir un nouveau dossier.')
    if workspace.exists() and any(workspace.iterdir()):
        raise ValueError('Préparer V55 dans un dossier vide ou nouveau.')

    # Verify inputs before creating a database or copying large files.
    seed = repo_file('projects/studio-v55/content/project.json')
    paths = {key: repo_file(manifest[key]) for key in ('episodeYoutube', 'episodeTiktok', 'voiceReference', 'voiceTake')}
    clips = [(entry, repo_file(entry['path'])) for entry in manifest['dialogueClips']]
    project_seed = json.loads(seed.read_text(encoding='utf-8'))
    if project_seed['id'] != manifest['projectId']:
        raise ValueError('Identité du conducteur incompatible avec le lot V55.')
    known_shots = {s['id']: s for s in project_seed['shots']}
    for entry, _ in clips:
        line = known_shots[entry['shotId']]['dialogue'][entry['dialogueIndex']]
        if line['speaker'] != 'carla' or line['text'] != entry['text']:
            raise ValueError('Réplique Carla incompatible : ' + entry['shotId'])

    store = Store(workspace, repo_root=REPO_ROOT, seed_path=seed)
    state = store.get_project()

    def command(kind, payload):
        nonlocal state
        state = store.command(state['revision'], kind, payload, actor='codex-v55')
        return state

    reference = store.import_asset(paths['voiceReference'], label='Carla — référence du clone approuvé', role='voice_reference', characterId='carla')
    take_audio = store.import_asset(paths['voiceTake'], label='Carla STUDIO — cinq répliques V55', role='voice_take', characterId='carla')
    voice = dict(manifest['voiceProfile'], referenceAssetId=reference['id'])
    command('voice.upsert', {'voice': voice})
    command('character.update', {'characterId': 'carla', 'patch': {'voiceId': voice['id']}})

    film = store.import_asset(paths['episodeYoutube'], label='Épisode 01 V55 — nouvelle voix Carla, lèvres à reprendre', role='working_edit')
    vertical = store.import_asset(paths['episodeTiktok'], label='Épisode 01 V55 vertical — voix de travail', role='working_edit_vertical')

    # The old montage remains in the media vault and in revision 0.
    for old in list(state['project']['timeline']['clips']):
        if old.get('sourceVersion') == 'V52' and old['trackId'] in ('V1', 'A1'):
            command('timeline.clip.remove', {'clipId': old['id']})
    for track in ('V1', 'A1'):
        command('timeline.clip.add', {'clip': {
            'id': 'clip_v55_' + track.lower(), 'trackId': track, 'assetId': film['id'],
            'label': 'Épisode 01 V55 — ' + ('image V52 conservée' if track == 'V1' else 'Carla STUDIO / mix de travail'),
            'startFrame': 0, 'inFrame': 0, 'durationFrames': 3600,
            'gainDb': 0, 'speed': 1, 'muted': False, 'fadeInFrames': 0, 'fadeOutFrames': 0,
            'crop': {'mode': 'fit', 'x': .5, 'y': .5}, 'sourceVersion': 'V55_VOIX_TRAVAIL'
        }})

    for entry, path in clips:
        audio = store.import_asset(path, label='Carla STUDIO — ' + entry['text'], role='dialogue_audio', characterId='carla')
        command('dialogue.update', {'shotId': entry['shotId'], 'index': entry['dialogueIndex'], 'patch': {
            'audioAssetId': audio['id'],
            'notes': 'Texte approuvé conservé. Prise HeyGen V55 avec la voix demandée ; vitesse et hauteur conservées. Synchronisation labiale cinéma à reprendre.'
        }})
        shot = next(s for s in state['project']['shots'] if s['id'] == entry['shotId'])
        take_id = 'take_v55_carla_' + entry['shotId'].lower()
        command('take.add', {'shotId': shot['id'], 'take': {
            'id': take_id, 'assetId': film['id'], 'provider': 'local_edit', 'status': 'received',
            'inFrame': shot['startFrame'], 'durationFrames': shot['durationFrames'],
            'notes': 'Version de travail retenue pour entendre la nouvelle Carla ; images V52 conservées. Aucune validation labiale nouvelle.',
            'checks': {'requestedVoiceIdMatched': True, 'lipSyncApproved': False, 'artisticReviewComplete': False}
        }})
        command('take.select', {'shotId': shot['id'], 'takeId': take_id})

    mission_id = 'mission_v55_carla_review'
    command('mission.add', {'mission': {
        'id': mission_id, 'assignedTo': 'any', 'shotIds': [entry['shotId'] for entry, _ in clips],
        'text': 'Contrôler la nouvelle Carla dans les cinq interventions E1, resynchroniser les lèvres et vérifier les ambiances reconstruites avant validation finale.'
    }})
    command('mission.update', {'missionId': mission_id, 'patch': {'status': 'review',
        'result': 'Cinq prises du clone demandé importées ; montage V55 placé sur V1/A1 ; les images et le lipsync restent à reprendre.'}})
    report = audit_project(state['project'], store.get_assets(), workspace, verify_hashes=True)
    result = {'workspace': str(workspace), 'revision': state['revision'], 'status': 'prepared_for_review',
              'manifestSha256': signature, 'voiceTakeAssetId': take_audio['id'], 'filmAssetId': film['id'],
              'verticalAssetId': vertical['id'], 'audit': report}
    marker.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description='Préparer le studio V55 : nouvelle Carla et dialogues P02–P04.')
    parser.add_argument('--workspace', type=Path, default=APP_ROOT / 'workspace-v55')
    args = parser.parse_args()
    try:
        result = prepare(args.workspace)
    except (OSError, ValueError, KeyError, sqlite3.Error, StudioError) as error:
        parser.exit(2, 'Préparation V55 : ' + str(error) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
