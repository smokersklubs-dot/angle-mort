#!/usr/bin/env python3
"""Compile the editorial V55 copy and its auditable before/after register.

No provider calls, no changes to V53/V52 and no modification of a user workspace.
Frames are local to each shot; generated speech timings are distinct from the
estimated timings of the future scenes.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FPS = 24
DATE = '2026-12-03'
VOICE_ID = 'voice_carla_studio'
PROVIDER_VOICE_ID = '980776d39aa34c288620ff31e298a333'
WORDS = re.compile(r"[^\W_]+(?:[’'‑-][^\W_]+)*", re.UNICODE)


def read(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf-8'))


def write(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def count(lines):
    return sum(len(WORDS.findall(line['text'])) for line in lines)


def source(relative, label, status):
    path = ROOT / relative
    return {'path': relative, 'label': label, 'status': status, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    original = read('projects/studio-v53/content/project.json')
    proposal = read('projects/studio-v55/content/dialogues-proposition-v55.json')
    audio = read('episodes/ep01/versions/v55/carla_audio_timeline_v55.json')
    project = copy.deepcopy(original)
    project.update(id='angle-mort-studio-s1-v55', title='ANGLE MORT · À sec · V55 voix et dialogues',
                   version='55.0-working-copy', status='editorial_and_voice_review')
    project['scope'] = '150 s cinéma avec nouvelle voix Carla en montage de travail ; 450 s de suite dialoguée à produire.'
    project['editorialRevision'] = {'version': 'V55', 'date': DATE,
        'basedOn': 'projects/studio-v53/content/project.json', 'futureDialogueStatus': 'proposed',
        'futureVoiceProductionStatus': 'not_recorded', 'scriptEventsSource': 'Bible V22, conservée dans V48',
        'request': 'Nouvelle voix Carla demandée ; davantage d’échanges et de jeu dès P02, scénario de départ conservé.'}
    voice = {'id': VOICE_ID, 'label': 'CARLA STUDIO — ANGLE MORT', 'characterId': 'carla',
             'provider': 'heygen', 'providerVoiceId': PROVIDER_VOICE_ID, 'status': 'approved',
             'notes': 'Choix demandé et documenté V48. Clone instant ACTIVE vérifié le 3 décembre 2026. Cinq prises E1 produites ; interprétation et lèvres à contrôler.'}
    project['voices'] = [voice]
    next(c for c in project['characters'] if c['id'] == 'carla')['voiceId'] = VOICE_ID
    by_id = {shot['id']: shot for shot in project['shots']}
    original_by_id = {shot['id']: shot for shot in original['shots']}
    expected = {s['id'] for s in original['shots'] if s['chapterId'] in ('P02', 'P03', 'P04')}
    assert {s['id'] for s in proposal['shots']} == expected and len(expected) == 42
    comparisons = []
    for edit in proposal['shots']:
        shot = by_id[edit['id']]
        before = original_by_id[shot['id']]
        for field in ('startFrame', 'endFrame', 'durationFrames', 'chapterId', 'setId'):
            assert shot[field] == edit[field], (shot['id'], field)
        assert before['camera'] == shot['camera']
        shot['action'] = edit['action']
        shot['dialogue'] = copy.deepcopy(edit['dialogue'])
        shot['editorialStatus'] = 'draft_v55'
        shot['dialogueBeforeV55'] = copy.deepcopy(before['dialogue'])
        shot['editorialTiming'] = {'estimatedSpokenSeconds': edit['estimatedSpokenSeconds'],
                                  'restWindows': edit['restWindows'], 'status': edit['timingStatus']}
        last_end = 0
        for line in shot['dialogue']:
            assert 0 <= line['startFrame'] < line['endFrame'] <= shot['durationFrames']
            assert line['startFrame'] >= last_end
            last_end = line['endFrame']
            line['status'] = 'proposed'
            line['timingStatus'] = 'editorial_estimate_not_recorded_audio_or_phoneme_alignment'
            if line['speaker'] == 'carla': line['voiceId'] = VOICE_ID
        for actor in shot['actors']:
            actor['speechWindows'] = [{'startFrame': line['startFrame'], 'endFrame': line['endFrame']}
                                      for line in shot['dialogue'] if line['speaker'] == actor['id']]
            actor['mouthRestOutsideSpeech'] = True
        comparisons.append({'id': shot['id'], 'chapterId': shot['chapterId'],
            'startFrame': shot['startFrame'], 'endFrame': shot['endFrame'],
            'startSeconds': shot['startFrame']/FPS, 'endSeconds': shot['endFrame']/FPS,
            'durationSeconds': shot['durationFrames']/FPS, 'cameraId': shot['camera']['id'],
            'before': {'action': before['action'], 'dialogue': before['dialogue'], 'wordCount': count(before['dialogue'])},
            'after': {'action': shot['action'], 'dialogue': shot['dialogue'], 'wordCount': count(shot['dialogue'])},
            'estimatedSpokenSeconds': edit['estimatedSpokenSeconds'], 'restWindows': edit['restWindows'],
            'sourceRefs': shot['sourceRefs'], 'editorialStatus': 'draft', 'audioStatus': 'not_recorded',
            'cinemaStatus': 'not_produced'})

    for pivot in proposal['pivotsPreserved']:
        assert any(d['text'] == pivot['text'] and d['speaker'] == pivot['speaker'] for d in by_id[pivot['shotId']]['dialogue'])

    carla = []
    for segment in audio['lines']:
        shot_id = 'E01_FINAL_' + segment['shotId']
        shot = by_id[shot_id]
        index = next(i for i, d in enumerate(shot['dialogue']) if d['speaker'] == 'carla')
        line = shot['dialogue'][index]
        assert line['text'] == segment['text'] and segment['voiceId'] == PROVIDER_VOICE_ID
        line['previousAudioSource'] = line['audioSource']
        line['audioSource'] = 'CARLA_STUDIO_V55_' + segment['id']
        line['audioRepoPath'] = segment['path']
        line['voiceId'] = VOICE_ID
        line['audioUrl'] = None  # The local initializer imports and binds a real asset.
        line['previousTiming'] = {'startFrame': line['startFrame'], 'endFrame': line['endFrame']}
        line['startFrame'] = round(segment['globalSpeechStart'] * FPS) - shot['startFrame']
        line['endFrame'] = round(segment['globalSpeechEnd'] * FPS) - shot['startFrame']
        line['timingStatus'] = 'provider_word_timestamps_placed_in_edit_pending_listening_and_lipsync'
        line['audioStatus'] = 'generated_and_integrated_workprint'
        line['takeStatus'] = 'review'
        line['lipSyncStatus'] = 'not_redone'
        line['audioPlacement'] = {'clipStartSeconds': segment['globalClipStart'],
                                  'clipEndSeconds': segment['globalClipEnd'],
                                  'handleBeforeSeconds': segment['handleBeforeSeconds'],
                                  'handleAfterSeconds': segment['handleAfterSeconds'],
                                  'speed': 1, 'pitchShift': 0, 'mixGainDb': segment['mixGainDb']}
        for actor in shot['actors']:
            if actor['id'] == 'carla':
                actor['speechWindows'] = [{'startFrame': line['startFrame'], 'endFrame': line['endFrame']}]
                actor['mouthRestOutsideSpeech'] = True
        item = copy.deepcopy(segment)
        item.update(shotId=shot_id, dialogueIndex=index, synthesisStatus='produced',
                    integrationStatus='integrated_workprint', listeningReview='pending',
                    pronunciationReview='pending', lipSyncStatus='not_redone')
        carla.append(item)

    project['media']['previousEpisode'] = copy.deepcopy(project['media']['existingEpisode'])
    project['media']['previousEpisode']['audioStatus'] = 'historical_mix_contains_old_carla'
    project['media']['existingEpisode'] = {'id': 'EP01_V55_VOIX_TRAVAIL', 'durationFrames': 3600,
        'videoRepoPath': audio['exports']['youtube']['path'], 'videoUrl': None,
        'verticalVideoRepoPath': audio['exports']['tiktok']['path'],
        'audioStatus': 'carla_requested_voice_integrated_workprint',
        'visualApprovalStatus': 'v52_picture_unchanged_lipsync_not_redone',
        'listeningReview': 'pending', 'pronunciationReview': 'pending'}
    for shot in project['shots']:
        if shot['chapterId'] == 'P01': shot['mediaRef'] = 'EP01_V55_VOIX_TRAVAIL'
    for revised, previous in zip(project['shots'], original['shots']):
        assert revised['id'] == previous['id'] and revised['camera'] == previous['camera']
        staging = lambda s: [(a.get('id'), a.get('position'), a.get('yaw'), a.get('pose'), a.get('gaze')) for a in s['actors']]
        assert staging(revised) == staging(previous)
        if revised['chapterId'] == 'P01':
            assert [d['text'] for d in revised['dialogue']] == [d['text'] for d in previous['dialogue']]
    project['productionNotes'] = [
        'Les cinq répliques Carla E1 ont été produites avec le clone exact CARLA STUDIO et intégrées dans un mix de travail V55.',
        'Les textes E1 et les images V52 sont conservés. Les lèvres Carla ne sont pas resynchronisées sur la nouvelle interprétation.',
        'L’ancienne Carla est exclue des cinq fenêtres avec le résiduel vocal A6 ; l’ambiance A5 y est reconstruite et reste à écouter.',
        'Les dialogues P02–P04 sont une version de travail : 42 plans, 103 répliques, 723 mots ; leurs voix et plans cinéma restent à produire.',
        'Le minutage de la suite est estimé ; aucune distribution de mots ne prétend à un alignement phonétique enregistré.',
        'Les personnages blancs et leurs bouches servent à la mise en scène ; ils ne sont pas les visages MASTER.',
        'Les caméras, durées, sièges, costumes et événements de V53/V22 sont conservés ; les nouveaux gestes et échanges restent révisables.',
        'La correction cinéma de la bouche et des grillz de Marvin reste une reprise distincte.',
        'Le contenu de la caisse, l’identité du contact et le passé de Ji ne sont pas révélés.'
    ]
    chapters = []
    for chapter in proposal['chapters']:
        rows = [r for r in comparisons if r['chapterId'] == chapter['id']]
        after = sum(r['after']['wordCount'] for r in rows)
        before = sum(r['before']['wordCount'] for r in rows)
        assert after == chapter['wordCount'] and before == chapter['baselineV53WordCount']
        chapters.append({**chapter, 'title': next(c['title'] for c in project['chapters'] if c['id']==chapter['id']),
            'wordCountBefore': before, 'wordCountAfter': after,
            'lineCountBefore': sum(len(r['before']['dialogue']) for r in rows),
            'lineCountAfter': sum(len(r['after']['dialogue']) for r in rows)})
    sources = [
        source('projects/studio-v53/content/project.json', 'Conducteur de départ V53', 'preserved'),
        source('projects/studio-v53/content/CANON_CONTINUITE.md', 'Continuité et arbitrages V53', 'preserved'),
        source('archives/sources/ANGLE_MORT_BIBLE_COMPLETE_V22_EP01_GUIDELINES_STORYBOARD.xlsx', 'Bible V22 — trame et pivots', 'canonical_current_format'),
        source('episodes/ep01/bibles/ANGLE_MORT_BIBLE_COMPLETE_V48_VALIDATION.xlsx', 'Bible V48 — voix Carla et contrôle', 'canonical_voice_and_media'),
        source('archives/sources/ANGLE_MORT_Bible_V20_Saison1_Synopsis_Sequencier.xlsx', 'Synopsis de saison V20', 'historical_format_superseded'),
        source('archives/sources/ANGLE_MORT_Saison1_VERSION_COMPATIBLE.xlsx', 'Version compatible', 'proposal_not_approved'),
        source('episodes/ep01/versions/v55/carla_synthesis.json', 'Requête et réponse HeyGen V55', 'produced'),
        source('episodes/ep01/versions/v55/carla_audio_timeline_v55.json', 'Placement réel des cinq prises', 'working_mix'),
    ]
    register = {'version': 'V55', 'date': DATE, 'fps': FPS, 'status': 'working_copy_for_review',
        'summary': {'plannedSeconds': 600, 'existingFilmSeconds': 150, 'futureFilmSeconds': 450,
                    'futureShots': 42, 'wordsBefore': sum(c['wordCountBefore'] for c in chapters),
                    'wordsAfter': sum(c['wordCountAfter'] for c in chapters),
                    'linesBefore': sum(c['lineCountBefore'] for c in chapters),
                    'linesAfter': sum(c['lineCountAfter'] for c in chapters),
                    'estimatedSpokenSeconds': sum(r['estimatedSpokenSeconds'] for r in comparisons),
                    'carlaLinesProduced': 5, 'carlaLinesIntegratedWorkprint': 5,
                    'cinemaLipsyncApproved': False, 'futureDialoguesRecorded': False},
        'countingRule': {'pythonPattern': WORDS.pattern, 'scope': 'dialogue.text, locuteurs exclus'},
        'chapters': chapters, 'shots': comparisons, 'carla': carla, 'voiceProfile': voice,
        'exports': audio['exports'], 'pivots': proposal['pivotsPreserved'],
        'continuityRules': proposal['continuityRules'], 'sources': sources,
        'reviewLimitations': ['Nouvelle voix choisie retrouvée et synthétisée ; interprétation à écouter.',
            'Images cinéma V52 conservées : aucune nouvelle validation des lèvres Carla ou Marvin.',
            'Bruits A5 reconstruits pendant les répliques Carla ; ambiances à écouter.',
            'Les 450 s de suite sont un conducteur dialogué, pas encore des plans cinéma.']}
    write('project.json', project)
    write('revision-v55.json', register)
    write('media-integration-v55.json', {'version': 'V55', 'projectId': project['id'], 'voiceProfile': voice,
        'episodeYoutube': audio['exports']['youtube']['path'], 'episodeTiktok': audio['exports']['tiktok']['path'],
        'voiceReference': 'archives/sources/CARLA_VOICE_SOURCE.wav', 'voiceTake': audio['takePath'],
        'dialogueClips': [{'shotId': item['shotId'], 'dialogueIndex': item['dialogueIndex'], 'path': item['path'], 'text': item['text']} for item in carla]})
    write('validation-content-v55.json', {'version': 'V55', 'passed': True,
        'checks': {'futureShotCount': 42, 'futureDurationSeconds': 450, 'totalDurationSeconds': 600,
                   'originalShotDurationsPreserved': True, 'camerasPreserved': True,
                   'futureDialogueWindowsWithinShots': True, 'futureDialogueWindowsDoNotOverlap': True,
                   'fourPivotsPreservedVerbatim': True, 'fiveE1CarlaTextsUnchanged': True,
                   'allEpisode1DialogueTextsPreserved': True, 'allActorPositionsPosesAndGazesPreserved': True,
                   'requestedCarlaVoiceIdExact': True, 'wordCountsIndependentlyRecomputed': True},
        'limits': register['reviewLimitations']})
    with (HERE / 'dialogues-v55.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['partie', 'plan', 'debut_secondes', 'fin_secondes', 'locuteur', 'replique', 'statut', 'jeu'])
        for shot in project['shots']:
            for line in shot['dialogue']:
                writer.writerow([shot['chapterId'], shot['id'], (shot['startFrame']+line['startFrame'])/FPS,
                    (shot['startFrame']+line['endFrame'])/FPS, line['speaker'], line['text'], line['status'], shot['action']])
    print(json.dumps(register['summary'], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
