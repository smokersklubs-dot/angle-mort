# Contrat Studio Local V54 — 2026-11-30

Racine: apps/studio-local. Python >=3.10, bibliothèque standard, SQLite + FFmpeg + Blender. Interface React/Vite/Three.js. Aucune dépendance au Site Cloudflare/D1 pour fonctionner. Aucun service payant appelé automatiquement. Aucun secret suivi par Git.

## Répertoires
- `studio/` : backend Python; `studio.py` : entrée CLI root.
- `web/` : frontend React TS, builds dans web/dist.
- `studio/blender_bridge.py`, `studio/providers.py`, `studio/mcp_server.py` : intégrations (agent pipeline).
- `studio/store.py`, `studio/server.py`, `studio/media.py`, `studio/jobs.py` : coeur (agent backend).
- Données utilisateur via `--workspace PATH`, défaut `workspace-local` adjacent à l’application; DB, media/, proxies/, exports/, shots/, snapshots/. Ignorées Git. Le dépôt existant reste la source de référence, jamais réécrit.

## HTTP
Serveur 127.0.0.1:8765 par défaut. Host localhost/127.0.0.1 seulement, aucune ouverture réseau implicite. GET /api/session -> {token}; en-tête X-Studio-Token obligatoire pour toute mutation; rejeter Origin externe. Token conservé en mémoire côté interface.
- GET /api/state -> {project,revision,assets,jobs,revisions,diagnostics}
- GET /api/project -> {project,revision}
- GET /api/jobs -> {jobs}
- POST /api/command {expectedRevision,actor,type,payload} -> {project,revision,event};409 si conflit.
- POST /api/assets/import {path,label?,role?,characterId?} -> {asset}; copie vers coffre local + SHA256 + ffprobe, jamais un simple lien à un original modifiable.
- POST /api/assets/upload?name=FILE : binaire streamé, token, réponse {asset}.
- GET /media/:assetId : streaming + HTTP Range.
- POST /api/jobs {type,expectedRevision?,...params} -> {job}; POST /api/jobs/:id/cancel -> {job}.
- GET /api/revisions/:number -> {project,revision}; GET /api/package/:shotId -> paquet de plan.
- GET /api/diagnostics -> {diagnostics}; GET /api/files/project -> exportJSON; GET /api/files/subtitles -> SRT.

## Projet
V53 conservé : id/title/fps/totalFrames/chapters/sets/characters/shots. Ajouts schemaVersion=2.0, timeline:{tracks,clips}, voices:[], missions:[], settings:{}.
Track {id,name,kind:video|audio|caption,muted:false,gainDb:0}; 2 vidéos, voix, ambiances, musique, SFX.
Clip {id,trackId,assetId,label,startFrame,inFrame,durationFrames,gainDb:0,speed:1,muted:false,shotId?,crop?:{mode:fit|fill,x:0.5,y:0.5},fadeInFrames:0,fadeOutFrames:0}.
Asset {id,label,kind,path,sha256,sizeBytes,mime,role?,characterId?,metadata:{duration,width,height,fps,hasAudio,...},url:/media/id,thumbnailUrl?,waveformUrl?}. Chemins locaux ne doivent pas devenir accessibles hors coffre.
Shot conserve camera/actors/dialogue, ajoute props:[],takes:[],selectedTakeId?. Take {id,assetId,createdAt,provider?,model?,status:received|selected|rejected,notes?,checks?}.
Prop {id,label,type:vehicle|prop|set,assetId?,position:[x,y,z],rotation:[x,y,z],scale:[x,y,z],keyframes?:[]}.
Voice {id,label,characterId,provider,providerVoiceId?,referenceAssetId?,status:draft|approved,notes?}.
Mission {id,text,shotIds:[],assignedTo:claude|codex|any,status:queued|working|review|done|failed,createdAt,result?,baseRevision}.

## Commandes versionnées
shot.update {shotId,patch}; camera.preset {shotId,preset:locked|drone_reveal|drone_orbit|dolly_in|follow_vehicle,options?}; scene.prop.upsert {shotId,prop}; scene.prop.remove {shotId,propId}; dialogue.update {shotId,index,patch}; voice.upsert {voice}; character.update {characterId,patch}; timeline.clip.add {clip}; timeline.clip.update {clipId,patch}; timeline.clip.remove {clipId}; timeline.clip.split {clipId,frame}; timeline.track.update {trackId,patch}; take.add {shotId,take}; take.select {shotId,takeId}; revision.restore {revision}; mission.add {mission}; mission.update {missionId,patch}.
Toutes les modifications incrémentent révision et journalisent actor/type/payload. Restaurer crée une nouvelle révision. Les répliques de référence modifiées deviennent proposées; originaux gardés dans l’historique.

## Jobs réels
proxy {assetId}; waveform {assetId}; export {profile:youtube|tiktok|preview,startFrame?,endFrame?,width?,height?,fps?}; audio_normalize {assetId}; blender_frame {shotId,frame?,width?,height?}; blender_project {}.
Exporter une snapshot figée; utiliser les clips réels, leur trim, leur vitesse, leur gain et leur piste. Les trous vidéo sont noirs, les trous audio silencieux; bloquer un export sans aucun clip média. Ne jamais annoncer une timeline blanche comme film fini.
Jobs SQLite: id,type,status,progress,createdAt,startedAt,finishedAt,error,logTail,outputAssets,params. Annulation réelle du processus lancé, chemins gérés, aucun shell=True.

## Intégrations
MCP stdio local via studio.py mcp; même API et révisions. Outils pour état/shotPackage/command/import/jobs/revisions/missions/diagnostic. Ne pas exposer un shell Python arbitraire.
Blender: worker lance seulement script livré, paramètres JSON; export .blend séparé, jamais overwrite V53. Adapter vraie caméra/poses/props/drone. Source native projects/studio-v53/blender/ANGLE_MORT_STUDIO_V53.blend et builder.
Higgsfield: paquets + outil de préparation/réception; CLI officielle détectée, auth utilisateur locale explicite. Aucun job facturé sans coût/allocation connus et autorisés. Une recette ne constitue pas un connecteur authentifié. Ne pas inventer flags CLI/API.

## Répartition
Backend : store/server/media/jobs/studio.py/tests backend.
Frontend : web/*, reprendre les assets Three/V53 par chemins /static/models etc supportés par server; API ci-dessus. Root fournira assetslink mapping.
Pipeline : blender_bridge.py/providers.py/mcp_server.py + scripts Blender + docs intégrations + tests pipeline, collaborer directement au besoin.
Root : bootstrap, docs produit/architecture/roadmap, sources/refs, QA, packages et Git.
