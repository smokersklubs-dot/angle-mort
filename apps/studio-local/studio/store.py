"""Versioned local project store shared by the UI and all MCP clients."""
from __future__ import annotations
import copy
from contextlib import contextmanager
import json
import math
import os
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from . import media


def now(): return datetime.now(timezone.utc).isoformat(timespec='milliseconds')
def uid(prefix): return prefix + '_' + uuid.uuid4().hex[:16]
def dumps(value): return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


class StudioError(Exception):
    def __init__(self, message, status=400, code='invalid_request'):
        super().__init__(message); self.status = status; self.code = code


def number(value, name, low=-1e9, high=1e9, integer=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise StudioError(f'{name} doit être un nombre fini.')
    if value < low or value > high or (integer and int(value) != value):
        raise StudioError(f'{name} hors limites ({low} à {high}).')
    return int(value) if integer else value


def vector(value, name, low=-10000, high=10000):
    if not isinstance(value, list) or len(value) != 3: raise StudioError(name + ' doit avoir trois coordonnées.')
    return [number(v, name, low, high) for v in value]


def text(value, name, maximum=100000):
    if not isinstance(value, str) or len(value) > maximum: raise StudioError(name + ' invalide ou trop long.')
    return value


class Store:
    def __init__(self, workspace, repo_root=None, seed_path=None, seed_media=True):
        self.workspace = Path(workspace).expanduser().resolve()
        self.repo_root = Path(repo_root).resolve() if repo_root else Path(__file__).resolve().parents[3]
        self.workspace.mkdir(parents=True, exist_ok=True)
        for folder in ('media', 'proxies', 'exports', 'shots', 'snapshots', 'jobs'):
            (self.workspace / folder).mkdir(exist_ok=True)
        self.db_path = self.workspace / 'studio.sqlite3'
        self._ingest_lock = threading.Lock()
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS current_project(id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER NOT NULL, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS revisions(revision INTEGER PRIMARY KEY, created_at TEXT NOT NULL, actor TEXT NOT NULL, command TEXT NOT NULL, payload TEXT NOT NULL, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS assets(id TEXT PRIMARY KEY, sha256 TEXT NOT NULL UNIQUE, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS revision_time ON revisions(created_at);
            ''')
            exists = db.execute('SELECT 1 FROM current_project').fetchone()
        if not exists:
            seed = Path(seed_path) if seed_path else self.repo_root / 'projects/studio-v53/content/project.json'
            if not seed.is_file(): raise StudioError('Conducteur de départ manquant : '+str(seed), 500, 'seed_missing')
            project = json.loads(seed.read_text(encoding='utf-8'))
            project.update(schemaVersion='2.0', localStudioVersion='0.54.0')
            project['timeline'] = {'tracks': [
                {'id':'V1','name':'Image principale','kind':'video','muted':False,'gainDb':0},
                {'id':'V2','name':'Inserts et surimpressions','kind':'video','muted':False,'gainDb':0},
                {'id':'A1','name':'Voix / mix source','kind':'audio','muted':False,'gainDb':0},
                {'id':'A2','name':'Ambiances','kind':'audio','muted':False,'gainDb':0},
                {'id':'A3','name':'Musique','kind':'audio','muted':False,'gainDb':0},
                {'id':'A4','name':'Effets sonores','kind':'audio','muted':False,'gainDb':0}], 'clips': []}
            # A versioned seed can already contain the selected character voices.
            # Preserve them; only a new project without profiles starts empty.
            project.setdefault('voices', []); project.setdefault('missions', [])
            project['settings'] = {'previewResolution':'640x360','exportFps':24,'videoEncoder':'libx264',
                                   'originalsImmutable':True,'generationBudgetCredits':None}
            for shot in project['shots']:
                shot.setdefault('props', []); shot.setdefault('takes', [])
            if seed_media: self._seed_media(project)
            with self.connect() as db:
                db.execute('BEGIN IMMEDIATE')
                # Another startup process may have initialized while media was copying.
                if not db.execute('SELECT 1 FROM current_project').fetchone():
                    db.execute('INSERT INTO current_project VALUES(1,0,?)', (dumps(project),))
                    db.execute('INSERT INTO revisions VALUES(0,?,?,?,?,?)', (now(),'system','project.initialize','{}',dumps(project)))
                db.commit()
            self._snapshot_file(0, self.get_project(0)['project'])

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.db_path, timeout=30)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA journal_mode=WAL'); db.execute('PRAGMA foreign_keys=ON'); db.execute('PRAGMA busy_timeout=30000')
        try:
            with db:
                yield db
        finally:
            db.close()

    def _snapshot_file(self, revision, project):
        destination = self.workspace / 'snapshots' / f'project-{revision:06d}.json'
        temporary = destination.with_suffix('.tmp-' + uuid.uuid4().hex)
        try:
            temporary.write_text(json.dumps(project, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
            os.replace(temporary, destination)
        except OSError:
            # SQLite is authoritative; a failed auxiliary snapshot does not undo a committed edit.
            if temporary.exists(): temporary.unlink(missing_ok=True)

    def _seed_media(self, project):
        movie = self.repo_root / 'episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4'
        if movie.is_file():
            asset = self.import_asset(movie, label='Épisode 01 — montage cinéma V52', role='reference_edit')
            frames = min(3600, round((asset.get('metadata',{}).get('duration') or 150)*project['fps']))
            for track in ('V1','A1'):
                if track == 'A1' and not asset['metadata'].get('hasAudio'): continue
                project['timeline']['clips'].append({'id':uid('clip'),'trackId':track,'assetId':asset['id'],
                    'label':'Épisode 01 V52' + (' — mix historique, ancienne Carla' if track == 'A1' else ''),
                    'startFrame':0,'inFrame':0,'durationFrames':frames,'gainDb':0,'speed':1,'muted':False,
                    'fadeInFrames':0,'fadeOutFrames':0,'crop':{'mode':'fit','x':0.5,'y':0.5},'sourceVersion':'V52'})
            for shot in project['shots']:
                if shot.get('status') == 'existing_edit':
                    take_id = uid('take')
                    shot['takes'] = [{'id':take_id,'assetId':asset['id'],'createdAt':now(),'provider':'archive',
                       'status':'selected','inFrame':shot['startFrame'],'durationFrames':shot['durationFrames'],
                       'notes':'Sélection du montage existant V52, sans nouvelle validation artistique.'}]
                    shot['selectedTakeId'] = take_id
        sources = [
            ('web/studio-v53/public/legacy/assets/MARVIN_MASTER_APPROUVE.png','Marvin — MASTER approuvé','master','marvin'),
            ('web/studio-v53/public/legacy/assets/CARLA_REFERENCE_APPROUVEE.png','Carla — référence approuvée','master','carla'),
            ('web/studio-v53/public/references/JI_UTILITAIRE_V52_720.jpg','Ji — image de continuité V52','reference','ji'),
            ('web/studio-v53/public/references/DYLAN_UTILITAIRE_V52_720.jpg','Dylan — image de continuité V52','reference','dylan'),
            ('projects/studio-v53/blender/ANGLE_MORT_STUDIO_V53.blend','Plateaux Blender V53','scene',None),
        ]
        for relative, label, role, character in sources:
            path = self.repo_root / relative
            if path.is_file():
                asset = self.import_asset(path, label=label, role=role, characterId=character)
                if character:
                    actor = next(c for c in project['characters'] if c['id']==character)
                    actor.setdefault('referenceAssetIds', []).append(asset['id'])
        glb_root = self.repo_root / 'projects/studio-v53/blender/assets'
        if glb_root.is_dir():
            for path in sorted(glb_root.rglob('*.glb')):
                self.import_asset(path, role='vehicle' if 'props' in path.parts else 'set' if 'sets' in path.parts else 'character_model')
        voice_path = self.repo_root / 'assets/characters/marvin/references/MARVIN_LE_M_VOIX_REFERENCES_3_EXTRAITS.wav'
        if voice_path.is_file():
            reference = self.import_asset(voice_path, label='Marvin — trois extraits de référence', role='voice_reference', characterId='marvin')
            project['voices'].append({'id':'voice_marvin_reference','label':'Marvin — référence historique',
                'characterId':'marvin','provider':'local_reference','referenceAssetId':reference['id'],'status':'draft',
                'notes':'Extraits historiques conservés. Aucun modèle de voix ou clonage nouvellement approuvé.'})
        project['productionNotes'] = project.get('productionNotes', []) + [
            'Le montage local contient les 150 s cinéma existantes. Les 450 s proposées restent sans clips cinéma jusqu’à import de prises.',
            'Un clip vidéo ne double pas automatiquement son audio : placer le son sur une piste audio pour le monter et le mixer.']

    def get_project(self, revision=None):
        with self.connect() as db:
            if revision is None: row = db.execute('SELECT revision,data FROM current_project WHERE id=1').fetchone()
            else: row = db.execute('SELECT revision,data FROM revisions WHERE revision=?', (revision,)).fetchone()
        if not row: raise StudioError('Révision introuvable.',404,'not_found')
        return {'project':json.loads(row['data']),'revision':row['revision']}

    def revisions(self):
        with self.connect() as db:
            rows = db.execute('SELECT revision,created_at,actor,command,payload FROM revisions ORDER BY revision DESC LIMIT 500').fetchall()
        return [{'revision':r['revision'],'createdAt':r['created_at'],'actor':r['actor'],'type':r['command'],'payload':json.loads(r['payload'])} for r in rows]

    def get_assets(self):
        with self.connect() as db: rows = db.execute('SELECT data FROM assets ORDER BY rowid DESC').fetchall()
        return [json.loads(r['data']) for r in rows]

    def get_asset(self, asset_id):
        with self.connect() as db: row = db.execute('SELECT data FROM assets WHERE id=?',(asset_id,)).fetchone()
        if not row: raise StudioError('Média introuvable.',404,'asset_not_found')
        return json.loads(row['data'])

    def asset_path(self, asset_or_id):
        asset = self.get_asset(asset_or_id) if isinstance(asset_or_id,str) else asset_or_id
        path = (self.workspace / asset['path']).resolve()
        root = (self.workspace / 'media').resolve()
        if not path.is_relative_to(root) or not path.is_file(): raise StudioError('Média absent du coffre local.',404,'media_missing')
        return path

    def register_asset(self, asset, **metadata):
        # Content addressing makes repeated imports and retried jobs idempotent.
        with self.connect() as db:
            old = db.execute('SELECT data FROM assets WHERE sha256=?',(asset['sha256'],)).fetchone()
            if old: return json.loads(old['data'])
            asset.update({k:v for k,v in metadata.items() if v is not None})
            asset.setdefault('createdAt',now())
            db.execute('INSERT INTO assets VALUES(?,?,?)',(asset['id'],asset['sha256'],dumps(asset)))
        return asset

    def import_asset(self, path, **metadata):
        with self._ingest_lock: return self.register_asset(media.ingest_path(path,self.workspace),**metadata)

    def upload_asset(self, stream, filename, length, **metadata):
        with self._ingest_lock: return self.register_asset(media.ingest_stream(stream,filename,self.workspace,length),**metadata)

    def update_asset_derivatives(self, asset_id, **values):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT data FROM assets WHERE id=?',(asset_id,)).fetchone()
            if not row: raise StudioError('Média introuvable.',404)
            asset=json.loads(row['data']); asset.update(values)
            db.execute('UPDATE assets SET data=? WHERE id=?',(dumps(asset),asset_id));db.commit()
        return asset

    def get_jobs(self):
        with self.connect() as db: rows=db.execute('SELECT data FROM jobs ORDER BY rowid DESC LIMIT 300').fetchall()
        return [json.loads(r['data']) for r in rows]

    def get_job(self, job_id):
        with self.connect() as db: row=db.execute('SELECT data FROM jobs WHERE id=?',(job_id,)).fetchone()
        if not row: raise StudioError('Tâche introuvable.',404,'job_not_found')
        return json.loads(row['data'])

    def put_job(self, job):
        with self.connect() as db: db.execute('INSERT INTO jobs(id,data) VALUES(?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data',(job['id'],dumps(job)))
        return job

    def update_job(self, job_id, **changes):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE');row=db.execute('SELECT data FROM jobs WHERE id=?',(job_id,)).fetchone()
            if not row: raise StudioError('Tâche introuvable.',404)
            job=json.loads(row['data']);job.update(changes)
            db.execute('UPDATE jobs SET data=? WHERE id=?',(dumps(job),job_id));db.commit()
        return job

    def command(self, expected_revision, command_type, payload, actor='manual'):
        number(expected_revision,'expectedRevision',0,1e9,True)
        if not isinstance(payload,dict): raise StudioError('payload doit être un objet.')
        text(actor,'actor',100);text(command_type,'type',100)
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT revision,data FROM current_project WHERE id=1').fetchone()
            if row['revision'] != expected_revision: raise StudioError('Le projet a changé. Relire la dernière révision avant de modifier.',409,'revision_conflict')
            project=json.loads(row['data'])
            try:
                self._apply(project, command_type, copy.deepcopy(payload), db)
                self._validate_project(project,db)
            except (KeyError, TypeError, AttributeError, IndexError) as exc:
                raise StudioError('Structure de commande ou de propriété invalide : '+str(exc)) from exc
            revision=expected_revision+1;stamp=now()
            serialized=dumps(project)
            db.execute('INSERT INTO revisions VALUES(?,?,?,?,?,?)',(revision,stamp,actor,command_type,dumps(payload),serialized))
            db.execute('UPDATE current_project SET revision=?,data=? WHERE id=1',(revision,serialized));db.commit()
        self._snapshot_file(revision,project)
        return {'project':project,'revision':revision,'event':{'revision':revision,'createdAt':stamp,'actor':actor,'type':command_type}}

    def _find(self, items, item_id, label):
        found=next((x for x in items if x['id']==item_id),None)
        if found is None: raise StudioError(label+' introuvable.',404,'not_found')
        return found

    def _apply(self, project, operation, p, db):
        shots=project['shots'];timeline=project['timeline']
        def shot(): return self._find(shots,p.get('shotId'),'Plan')
        def patch(allowed):
            value=p.get('patch',{})
            if not isinstance(value,dict) or not set(value)<=set(allowed): raise StudioError('Champs de modification non acceptés.')
            return value
        if operation=='shot.update':
            s=shot();values=patch(('camera','actors','props','setId','action','userNotes','prompt','continuityNotes','soundNotes','lighting','title'))
            if 'camera' in values: values['camera']={**s['camera'],**values['camera']}
            s.update(values)
        elif operation=='camera.preset':
            from .blender_bridge import camera_preset
            s=shot();s['camera']=camera_preset(s,p.get('preset'),p.get('options'))
        elif operation=='scene.prop.upsert':
            s=shot();prop=p.get('prop')
            if not isinstance(prop,dict): raise StudioError('Accessoire invalide.')
            prop.setdefault('id',uid('prop'))
            old=next((x for x in s.setdefault('props',[]) if x['id']==prop['id']),None)
            if old: old.update(prop)
            else:
                prop.setdefault('label','Accessoire');prop.setdefault('type','prop')
                prop.setdefault('position',[0,0,0]);prop.setdefault('rotation',[0,0,0]);prop.setdefault('scale',[1,1,1])
                s['props'].append(prop)
        elif operation=='scene.prop.remove':
            s=shot();self._find(s.get('props',[]),p.get('propId'),'Accessoire')
            s['props']=[x for x in s['props'] if x['id']!=p['propId']]
        elif operation=='dialogue.update':
            s=shot();index=number(p.get('index'),'index',0,len(s['dialogue'])-1,True)
            values=patch(('text','startFrame','endFrame','speaker','voiceId','audioAssetId','notes'))
            old=s['dialogue'][index]
            if any(key in values and values[key]!=old.get(key) for key in ('text','speaker','voiceId')):
                old.setdefault('originalText',old['text']);old['status']='proposed';old['timingStatus']='edited_requires_audio_review'
                old['audioUrl']=None;old.pop('audioAssetId',None)
            if any(key in values and values[key]!=old.get(key) for key in ('startFrame','endFrame')):
                old['timingStatus']='edited_requires_audio_review'
            old.update(values)
        elif operation=='voice.upsert':
            voice=p.get('voice')
            if not isinstance(voice,dict): raise StudioError('Voix invalide.')
            voice.setdefault('id',uid('voice'))
            old=next((x for x in project['voices'] if x['id']==voice['id']),None)
            if old: old.update(voice)
            else:
                voice.setdefault('status','draft');project['voices'].append(voice)
        elif operation=='character.update':
            character=self._find(project['characters'],p.get('characterId'),'Personnage')
            character.update(patch(('name','notes','voiceId','referenceAssetIds','visualRules','modelAssetId')))
        elif operation=='timeline.clip.add':
            clip=p.get('clip')
            if not isinstance(clip,dict): raise StudioError('Clip invalide.')
            clip.setdefault('id',uid('clip'));clip.setdefault('gainDb',0);clip.setdefault('speed',1);clip.setdefault('muted',False)
            clip.setdefault('fadeInFrames',0);clip.setdefault('fadeOutFrames',0);clip.setdefault('inFrame',0)
            clip.setdefault('label',self.get_asset(clip.get('assetId'))['label'])
            if any(x['id']==clip['id'] for x in timeline['clips']): raise StudioError('Identifiant de clip déjà utilisé.',409)
            timeline['clips'].append(clip)
        elif operation=='timeline.clip.update':
            clip=self._find(timeline['clips'],p.get('clipId'),'Clip')
            clip.update(patch(('trackId','assetId','label','startFrame','inFrame','durationFrames','gainDb','speed','muted','shotId','crop','fadeInFrames','fadeOutFrames','color')))
        elif operation=='timeline.clip.remove':
            self._find(timeline['clips'],p.get('clipId'),'Clip');timeline['clips']=[x for x in timeline['clips'] if x['id']!=p['clipId']]
        elif operation=='timeline.clip.split':
            clip=self._find(timeline['clips'],p.get('clipId'),'Clip')
            frame=number(p.get('frame'),'frame',clip['startFrame']+1,clip['startFrame']+clip['durationFrames']-1,True)
            offset=frame-clip['startFrame'];right=copy.deepcopy(clip);right['id']=uid('clip');right['startFrame']=frame
            right['durationFrames']=clip['durationFrames']-offset;right['inFrame']=clip['inFrame']+offset*clip.get('speed',1)
            right['fadeInFrames']=0;clip['durationFrames']=offset;clip['fadeOutFrames']=0
            clip['fadeInFrames']=min(clip.get('fadeInFrames',0),offset);right['fadeOutFrames']=min(right.get('fadeOutFrames',0),right['durationFrames'])
            timeline['clips'].append(right)
        elif operation=='timeline.track.update':
            track=self._find(timeline['tracks'],p.get('trackId'),'Piste');track.update(patch(('name','muted','gainDb')))
        elif operation=='take.add':
            s=shot();take=p.get('take')
            if not isinstance(take,dict): raise StudioError('Prise invalide.')
            self.get_asset(take.get('assetId'));take.setdefault('id',uid('take'));take.setdefault('status','received');take.setdefault('createdAt',now())
            if any(t['id']==take['id'] for t in s['takes']): raise StudioError('Prise déjà enregistrée.',409)
            if take['status']!='received':raise StudioError('Une nouvelle prise doit entrer au statut received.')
            s['takes'].append(take)
        elif operation=='take.select':
            s=shot();take=self._find(s['takes'],p.get('takeId'),'Prise')
            for old in s['takes']:
                if old.get('status')=='selected':old['status']='received'
            take['status']='selected';s['selectedTakeId']=take['id']
        elif operation=='take.update':
            s=shot();take=self._find(s['takes'],p.get('takeId'),'Prise');take.update(patch(('notes','checks','status')))
            if take.get('status')=='selected':
                for other in s['takes']:
                    if other['id']!=take['id'] and other.get('status')=='selected':other['status']='received'
                s['selectedTakeId']=take['id']
            elif s.get('selectedTakeId')==take['id']:s.pop('selectedTakeId',None)
        elif operation=='mission.add':
            mission=p.get('mission')
            if not isinstance(mission,dict): raise StudioError('Mission invalide.')
            mission.setdefault('id',uid('mission'));mission.setdefault('shotIds',[]);mission.setdefault('assignedTo','any')
            if any(m['id']==mission['id'] for m in project['missions']):raise StudioError('Mission déjà enregistrée.',409)
            mission.update(status='queued',createdAt=now(),baseRevision=self.get_project()['revision'])
            project['missions'].append(mission)
        elif operation=='mission.update':
            mission=self._find(project['missions'],p.get('missionId'),'Mission');mission.update(patch(('text','shotIds','assignedTo','status','result')))
            mission['updatedAt']=now()
        elif operation=='revision.restore':
            target=number(p.get('revision'),'revision',0,1e9,True)
            row=db.execute('SELECT data FROM revisions WHERE revision=?',(target,)).fetchone()
            if not row:raise StudioError('Révision à restaurer introuvable.',404)
            restored=json.loads(row['data']);project.clear();project.update(restored)
        elif operation=='project.update':
            project.update(patch(('title','totalFrames','settings')))
        else: raise StudioError('Commande inconnue : '+str(operation),400,'unknown_command')

    def _validate_project(self, project, db):
        fps=number(project.get('fps'),'fps',1,120)
        total=number(project.get('totalFrames'),'totalFrames',1,4*3600*fps,True)
        if len(project.get('shots',[]))>2000:raise StudioError('Maximum 2000 plans par projet.')
        text(project.get('title',''),'title',500)
        assets={r['id']:json.loads(r['data']) for r in db.execute('SELECT id,data FROM assets')}
        def asset_exists(asset_id):
            if asset_id not in assets:raise StudioError('Un média référencé est introuvable : '+str(asset_id))
            return assets[asset_id]
        character_ids={c['id'] for c in project['characters']}
        voice_ids={v['id'] for v in project.get('voices',[])}
        if len(voice_ids)!=len(project.get('voices',[])):raise StudioError('Identifiants de voix dupliqués.')
        for character in project['characters']:
            if character.get('voiceId') and character['voiceId'] not in voice_ids:raise StudioError('Profil de voix inconnu.')
            for aid in character.get('referenceAssetIds',[]):asset_exists(aid)
            if character.get('modelAssetId'):asset_exists(character['modelAssetId'])
        for s in project['shots']:
            if s.get('setId') not in {setting['id'] for setting in project['sets']}:raise StudioError('Décor inconnu.')
            for field in ('action','title','prompt','userNotes'):
                if field in s:text(s[field],'shot.'+field,50000)
            number(s['startFrame'],'shot.startFrame',0,total,True);number(s['endFrame'],'shot.endFrame',s['startFrame']+1,total,True)
            camera=s['camera'];vector(camera['position'],'camera.position');vector(camera['target'],'camera.target')
            number(camera['focalMm'],'focalMm',1,1000);number(camera.get('sensorHeightMm',20.25),'sensorHeightMm',1,100)
            keys=camera.get('keyframes',[])
            if not isinstance(keys,list)or len(keys)>1000:raise StudioError('Trajectoire caméra invalide.')
            for key in keys:
                number(key['frame'],'camera.keyframe.frame',0,s['durationFrames'],True)
                if 'position'in key:vector(key['position'],'key.position')
                if 'target'in key:vector(key['target'],'key.target')
                if 'focalMm'in key:number(key['focalMm'],'key.focalMm',1,1000)
            for actor in s.get('actors',[]):
                if actor['id'] not in character_ids:raise StudioError('Personnage inconnu.')
                vector(actor['position'],'actor.position');number(actor.get('yaw',0),'actor.yaw',-1000,1000)
                for key in actor.get('keyframes',[]):
                    number(key['frame'],'actor.keyframe.frame',0,s['durationFrames'],True);vector(key['position'],'actor.keyframe.position')
            for prop in s.get('props',[]):
                text(prop['id'],'prop.id',100);text(prop.get('label',''),'prop.label',500)
                if prop.get('type')not in ('vehicle','prop','set'):raise StudioError('Type accessoire invalide.')
                vector(prop['position'],'prop.position');vector(prop['rotation'],'prop.rotation',-1000,1000);vector(prop['scale'],'prop.scale',0.001,1000)
                if prop.get('assetId'):asset_exists(prop['assetId'])
                keys=prop.get('keyframes',[])
                if not isinstance(keys,list) or len(keys)>1000:raise StudioError('Trajectoire accessoire invalide.')
                for key in keys:
                    number(key['frame'],'prop.keyframe.frame',0,s['durationFrames'],True)
                    if 'position' in key:vector(key['position'],'prop.keyframe.position')
                    if 'rotation' in key:vector(key['rotation'],'prop.keyframe.rotation',-1000,1000)
                    if 'scale' in key:vector(key['scale'],'prop.keyframe.scale',0.001,1000)
            for d in s.get('dialogue',[]):
                text(d['text'],'dialogue.text',10000)
                if d.get('speaker') not in character_ids:raise StudioError('Personnage de réplique inconnu.')
                if d.get('voiceId') and d['voiceId'] not in voice_ids:raise StudioError('Profil de voix de réplique inconnu.')
                number(d['startFrame'],'dialogue.startFrame',0,s['durationFrames'],True)
                number(d['endFrame'],'dialogue.endFrame',d['startFrame']+1,s['durationFrames'],True)
                if d.get('audioAssetId'):
                    if not asset_exists(d['audioAssetId']).get('metadata',{}).get('hasAudio'):raise StudioError('Le média de réplique ne contient pas de son.')
            for take in s.get('takes',[]):
                asset_exists(take['assetId'])
                if take.get('status')not in ('received','selected','rejected'):raise StudioError('Statut de prise invalide.')
        tracks=project['timeline']['tracks'];clips=project['timeline']['clips']
        if len(clips)>1000 or len(tracks)>24:raise StudioError('Maximum 1000 clips et 24 pistes par projet.')
        track_map={t['id']:t for t in tracks}
        if len(track_map)!=len(tracks):raise StudioError('Identifiants de piste dupliqués.')
        seen=set()
        for track in tracks:
            if track['kind']not in ('audio','video','caption'):raise StudioError('Type de piste invalide.')
            number(track.get('gainDb',0),'track.gainDb',-96,24)
            if not isinstance(track.get('muted',False),bool):raise StudioError('muted doit être booléen.')
        for clip in clips:
            if clip['id']in seen:raise StudioError('Identifiants de clip dupliqués.')
            seen.add(clip['id']);track=track_map.get(clip.get('trackId'))
            if not track:raise StudioError('Piste de clip introuvable.')
            asset=asset_exists(clip.get('assetId'))
            if track['kind']=='video' and asset['kind']not in ('video','image'):raise StudioError('Une piste vidéo accepte une vidéo ou une image.')
            if track['kind']=='audio' and not asset.get('metadata',{}).get('hasAudio'):raise StudioError('Une piste audio exige un média contenant du son.')
            start=number(clip.get('startFrame'),'clip.startFrame',0,total-1,True)
            duration=number(clip.get('durationFrames'),'clip.durationFrames',1,total-start,True)
            source_in=number(clip.get('inFrame',0),'clip.inFrame',0,4*3600*fps)
            speed=number(clip.get('speed',1),'clip.speed',0.25,4)
            number(clip.get('gainDb',0),'clip.gainDb',-96,24)
            if not isinstance(clip.get('muted',False),bool):raise StudioError('muted doit être booléen.')
            for name in ('fadeInFrames','fadeOutFrames'):number(clip.get(name,0),name,0,duration,True)
            media_duration=asset.get('metadata',{}).get('duration')
            if media_duration and asset['kind']!='image' and (source_in+duration*speed)/fps>media_duration+2/fps:
                raise StudioError('Le trim dépasse la durée du média source.')
            crop=clip.get('crop',{'mode':'fit','x':0.5,'y':0.5})
            if crop.get('mode')not in ('fit','fill'):raise StudioError('Mode de recadrage invalide.')
            number(crop.get('x',0.5),'crop.x',0,1);number(crop.get('y',0.5),'crop.y',0,1)
            color=clip.get('color',{})
            if not isinstance(color,dict) or not set(color)<={'brightness','contrast','saturation','gamma'}:raise StudioError('Correction couleur invalide.')
            for name,limits in {'brightness':(-1,1),'contrast':(0,3),'saturation':(0,3),'gamma':(0.1,3)}.items():
                if name in color:number(color[name],'color.'+name,*limits)
        for voice in project.get('voices',[]):
            text(voice['id'],'voice.id',100);text(voice.get('label',''),'voice.label',500)
            if voice.get('characterId')and voice['characterId']not in character_ids:raise StudioError('Personnage de voix inconnu.')
            if voice.get('status')not in ('draft','approved'):raise StudioError('Statut voix invalide.')
            if voice.get('referenceAssetId') and not asset_exists(voice['referenceAssetId']).get('metadata',{}).get('hasAudio'):
                raise StudioError('La référence de voix doit contenir du son.')
        for mission in project.get('missions',[]):
            text(mission.get('text',''),'mission.text',50000)
            if mission.get('assignedTo')not in ('any','claude','codex'):raise StudioError('Agent de mission inconnu.')
            if mission.get('status')not in ('queued','working','review','done','failed'):raise StudioError('Statut mission invalide.')
            for sid in mission.get('shotIds',[]):self._find(project['shots'],sid,'Plan de mission')

    def state(self):
        result=self.get_project();result.update(assets=self.get_assets(),jobs=self.get_jobs(),revisions=self.revisions(),diagnostics=media.diagnostics(self.repo_root))
        return result

    def subtitles(self):
        project=self.get_project()['project'];fps=project['fps'];entries=[]
        def stamp(frame):
            ms=round(frame/fps*1000);hours,ms=divmod(ms,3600000);minutes,ms=divmod(ms,60000);seconds,ms=divmod(ms,1000)
            return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'
        for shot in project['shots']:
            for line in shot.get('dialogue',[]):
                entries.append((shot['startFrame']+line['startFrame'],shot['startFrame']+line['endFrame'],line['text']))
        return '\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{value}'for i,(a,b,value)in enumerate(sorted(entries),1))+'\n'
