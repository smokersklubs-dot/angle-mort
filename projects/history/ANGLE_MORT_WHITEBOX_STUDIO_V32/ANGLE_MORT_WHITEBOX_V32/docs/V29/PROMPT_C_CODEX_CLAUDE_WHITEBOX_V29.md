# PROMPT MAÎTRE CODEX / CLAUDE CODE — ANGLE MORT WHITEBOX 3D

**Mission : construire un véritable outil de prévisualisation 3D et d'animatique lipsync, et non écrire seulement un plan.**

Tu es ingénieur senior Three.js/React Three Fiber, technical director animation faciale, ingénieur audio-vidéo et directeur du pipeline de préproduction d'une série d'animation cinématographique. Travaille de façon autonome et méthodique, documente les hypothèses, implémente le MVP et réalise les tests.

## 0 — Contexte canonique à respecter

Série : ANGLE MORT, épisode 1 « À SEC », thriller contemporain situé sur une île fictive inspirée de la Guadeloupe. Références :

- Bible source lecture seule : `ANGLE_MORT_BIBLE_COMPLETE_V22_EP01_GUIDELINES_STORYBOARD.xlsx` ; aucune réécriture silencieuse.
- Noms et casting : `ANGLE_MORT_REGISTRE_CANON_V26_MARVIN_CARLA.xlsx` : Marvin « Le M » (`PERS-001`), Jimy « Ji » (`PERS-002`), Dylan (`PERS-003`), Carla (`PERS-004`). Ne jamais employer « Jo » et « Karla » dans les nouveaux exports, sauf métadonnées d'archives.
- Références visuelles MASTER de Marvin et Carla : les assets utilisateur validés ; ne jamais inventer de nouveaux visages. **Pour la whitebox sans modèle 3D riggé**, employer des mannequins techniques génériques explicitement signalés PROXY, sans prétendre reproduire les visages.
- Marvin : silhouette musclée, longues locks, polo noir, grosse chaîne or, **grillz dorés COMPLETS sur mâchoires HAUTE et BASSE**. Les grillz supérieurs suivent le crâne, les inférieurs suivent l'os mandibulaire. Jamais de dents blanches apparentes dans la prévis.
- Carla : mêmes traits et silhouettes que les références, longues locks noires et dorées, créoles, veste beige.
- Décor : devant l'épicerie, même rue et mêmes repères de S07 jusqu'à S10.
- L'audio S08/S09 est déjà choisi par l'utilisateur. Carla pourra être réenregistrée ultérieurement sans changer les plans, ce qui impose un système de versioning des voix.

### Règle absolue
**Le film IA existant n'est PAS le rig maître.** La whitebox définit la géométrie, le temps et les caméras. Les images originales servent seulement à calibrer le décor et la continuité. Une vidéo IA échouée ne devient jamais nouvelle référence canonique.

## 1 — Ce que tu dois livrer dans le dépôt

Un outil `ANGLE_MORT_PREVIS` opérationnel, avec démarrage en local, interface 3D, import de pistes, timeline, animation des bouches, snapshots, export MP4 à 24 fps, et fichiers de scène JSON, plus tests de non-régression.

Avant toute modification : inspecte le dépôt courant, identifie stack et conventions ; si un projet existe, intègre-toi sans casser ni supprimer son contenu. Travaille sur une branche `feat/angle-mort-previs-whitebox`, ou si Git impossible, crée des fichiers localement et indique précisément la limite. **Ne force-push pas. Ne publie pas de dépôt ni d'assets privés.**

## 2 — Stack demandée

- TypeScript strict, React, Vite, `three`, `@react-three/fiber`, `@react-three/drei`, `zustand`, `zod`.
- Trois couches : données canon/scene, moteur 3D/timeline/visèmes, application UI/QA.
- Tests unitaires Vitest ; tests navigateur Playwright ; CLI FFmpeg pour l'export final.
- Installer les versions compatibles et maintenues, documenter les commandes et verrouiller les versions.
- WebGL2 prioritaire. Fournir repli technique si le navigateur n'offre pas WebGL.

Proposition de dossiers (adapter au monorepo existant sans casser sa structure) :

```
apps/previs-web/src/
  app/                  # interface, lecteurs, panneaux
  scene/                # Three.js, caméra, décor et acteurs
  animation/            # audio-clock, morphs/visemes, locomotion, gaze
  editor/               # timeline, tracks, viewport modes
  qa/                   # checks, QA gate, comparateur
  export/               # capture WebGL déterministe
packages/scene-schema/    # Zod/Typescript, versioned scene contract
scenes/EP01/P01/S08/     # scene.json, dialogue.json, qa.json
scenes/EP01/P01/S09/
scripts/                  # batch rendering, import, checks
assets-private/           # .gitignore, jamais dans dist public par défaut
assets-demo/              # seuls objets libres/génériques
outputs/                  # exports temporaires
```

## 3 — Schéma des scènes

Créer un schéma Zod versionné (`sceneSchemaVersion=1`) qui sérialise, valide et recharge :

- `episodeId`, `partId`, `shotId`, `durationSec`, `fps=24`, `setId`, `continuityReferences`.
- `characters`: ID stable, transform position/quaternion/scale, root/head/jaw, `rigType=proxy|gltf`, mesh/morph metadata, wardrobe and prop refs.
- `dialogue`: ID du speaker, réplique exacte, audioAssetUrl ou chemin privé, `startSec`, `endSec`, `lockApprovedAudio`, notes de performance.
- `mouthTracks`: visèmes horodatés, niveau d'ouverture de mandibule, lèvres, overrides manuels, lockedRanges.
- `cameraTracks`: focale FOV ou équivalent, position/lookAt, start/end, ease, camera diagnostic vs approved shot.
- `gazeTracks`, `gestureTracks`, `blockingTracks`, `qaChecks`, `status` (draft/qa_failed/approved).
- Éditer en UI sans perdre les données, via sauvegarde JSON locale ; pas de dépendance serveur pour le MVP.

Créer `validateScene()` : pas de dialogue sans speaker, pas de durée hors bornes, pas de fin avant début, pas de caméra non définie, pas d'asset privé rendu public, et respect des longueurs de l'audio maître.

## 4 — Vrais visèmes, pas simplement amplitude du son

Construire un `SpeechTimeline` avec un temps maître en secondes. **L'audio maître est l'autorité** ; ne pas faire avancer l'animation à partir du nombre de frames réellement affichées.

- Visèmes au minimum : `REST`, `MBP`, `FV`, `EE`, `AA`, `OH`, `OO`, `TH`, `L`, `S_CH` (si le rig n'en supporte que 6, mapping explicite et perte signalée).
- Forme `REST` hors des plages de parole. Le speaker qui écoute a `jawOpen=0` et reste en silence, tout en conservant ses animations de réactions.
- Version **proxy whitebox** : crâne + mandibule pivotante + lèvres géométriques réellement animées + dents supérieures et inférieures dorées sur Marvin. **Ne pas prétendre que ce proxy est un véritable visage photoréaliste.**
- Version **rig glTF/GLB** quand disponible : detection des morph targets / bones, mapping manuel et sauvegarde par personnage ; jamais simuler leur existence s'ils n'existent pas.
- Prévoir une source de timings en phonèmes pour le français : alignement phonétique compatible, puis éditeur manuel à l'image près. Rhubarb `-r phonetic` peut servir de premier alignement approximatif ; le moteur PocketSphinx anglais ne doit pas être présenté comme alignement français fiable.
- Contrôle UI : tracé énergie audio, timecodes, visèmes, ouverture de mâchoire, speaker actuellement actif, correction glissée à l'image près (1/24s).
- Synchronisation max **±1 image (41,7 ms) dans la prévis déterministe** pour les points d'entrée/sortie ; pas de bouche figée pendant un passage audible.
- Pour Marvin, le haut du grillz suit le maxillaire et le bas suit la mandibule ; les deux rangées gardent l'aspect doré à chaque visème.

## 5 — S08 (pilote prioritaire) : 19 s

**Narration V22** : Marvin rejoint Carla devant l'épicerie et demande des nouvelles. **Cadrage maître** : plan moyen à deux personnages, pas de changement automatique du découpage canon. Des caméras *diagnostic* permettent de regarder les bouches en gros plan sans modifier la version approuvée.

Audio approuvé :
`https://d2ol7oe51mr4n9.cloudfront.net/user_3DAxx6t2fQsSeBz75UaAsxCJ6QA/2fbd86e9-b1e3-44d9-8268-1b386ecb8227.mp3`

Vidéo ancienne **utile uniquement pour lieu et continuité, PAS pour l'animation de lèvres** :
`https://d8j0ntlcm91z4.cloudfront.net/user_3DAxx6t2fQsSeBz75UaAsxCJ6QA/hf_20261123_134143_cbba9fe8-f975-4013-a16d-4b7a9afcfded.mp4`

Fenêtres provisoires à confronter à la piste audio :

- 03.50–06.74 : `PERS-001` « Carla, dis-moi que t'as du nouveau. Ça passe ou pas ? »
- 08.10–11.50 : `PERS-004` « Non. Derrière l'épicerie, c'est bloqué. »
- 12.80–14.37 : `PERS-001` « Même par les petites rues ? »
- 15.20–16.35 : `PERS-004` « Faut voir. »

Règles caméra : maintenir les deux visages visibles en plan moyen avec un angle 3/4 qui permet de voir **les lèvres de Carla**. Créer un debug `showFaceFraming` (rectangles, taille en pixels, angle de profil) ; signaler si une bouche n'est pas discernable. Ne modifier le montage final que sur autorisation humaine.

## 6 — S09 (pilote secondaire) : 17 s

**Narration V22** : désaccord sur les petites rues devant la même épicerie. **Cadrage maître** : champ/contrechamp conforme à la Bible. Même hauteur, position, tenue, lumière et sens de circulation que S08.

Audio approuvé :
`https://d2ol7oe51mr4n9.cloudfront.net/user_3DAxx6t2fQsSeBz75UaAsxCJ6QA/5d0c9696-eadb-48e7-9996-fc2fcd146e01.mp3`

- 01.00–03.77 : Marvin « On coupe par les petites rues. On peut pas rester là. »
- 05.40–08.48 : Carla « Tu vois le barrage ? Ils nous attendent au tournant. »
- 10.10–11.75 : Marvin « Alors tu proposes quoi ? »
- 12.90–15.49 : Carla « De réfléchir avant de foncer. »

Les bornes ci-dessus sont celles du montage audio, pas de l'alignement de chaque phonème. Calibrer ces derniers sur le fichier réel.

## 7 — UI utilisable et non une simple démo

Écran desktop avec :

1. Barre de projet + sélecteur plan S08/S09 + état QA.
2. Viewport WebGL clay, sol, axes et objets décor gris/blanc, personnages PROXY distincts (Marvin identifiable par label et équipement doré ; Carla par label/tenue technique).
3. Timeline bas d'écran avec pistes `AUDIO`, `SPEAKER`, `VISEMES`, `JAW`, `HEAD/GAZE`, `CAMERA`, `BLOCKING`.
4. Scrubber précis, lecture/pause, pas à pas ±1 frame, vitesse 0,25×/0,5×/1×.
5. Sélecteur d'angle : `MASTER`, `MARVIN_FACE_QA`, `CARLA_FACE_QA`, `OVERHEAD`, `SPLIT`.
6. Gizmos caméra, drag sur personnages, blocage de continuité, inspecteur de props et positions.
7. Validation par réplique : `PASS / REVIEW / FAIL`, notes et captures horodatées.
8. Bouton `Exporter clay animatic`, `Exporter captures`, `Exporter QA`, `Exporter JSON`.

## 8 — Export déterministe

Un renderer doit accepter `setAbsoluteTime(seconds)` ; chaque image exportée appelle `setAbsoluteTime(frame/fps)` puis produit une capture. **Ne pas capturer le navigateur en temps réel comme seule méthode**, car un ralentissement crée une dérive audio/vidéo. À l'export, assembler frames avec FFmpeg à 24 ips, muxer la piste audio approuvée et garantir durée 19.042 s pour le master S08 si le vidéo source est conservé (ou 19 s pour la référence canonique annoncée ; documenter les 42 ms de marge). S09 17 s.

Inclure des scripts Node pour `render:scene`, `export:stills`, `qa:scene`, `render:batch` et une documentation des prérequis FFmpeg/Chromium. Exporter aussi `scene.json`, `dialogue.json`, `mouth-cues.json`, `qa-report.json` et planches contact pour la comparaison IA.

## 9 — Tests et définition de terminé

Implémenter au moins :

- `speech-only-own-mouth` : Marvin parlant n'anime jamais Carla, et inversement.
- `speech-must-move-mouth` : sur chaque réplique, au moins un visème visible différent de REST ; pas d'animation silencieuse persistante hors réplique.
- `jaw-close-during-silence` et `grillz-upper-lower-attached-to-right-bones`.
- `scene-exact-duration` : longueur images = résolution maîtrisée ; aucune dérive >1 image sur le moteur déterministe.
- `scene-S08-master-camera` : deux personnages lisibles en plan moyen, diagnostics gros plan disponibles mais non injectés au master.
- `scene-S09-shot-reverse-shot` : direction et axes cohérents.
- Tests Zod (IDs, fichier audio valide ou avertissement si URL indisponible, interpolation, timecodes).
- Playwright : importer scene, jouer, déplacer tête de lecture, exporter capture, vérifier non-écran noir.

Exécuter réellement l'installation, le build, le linter, les tests ; corriger les erreurs. Ne jamais cocher `PASS` sur la seule existence de fichiers. Documenter les limites de la méthode et tout test non exécuté.

## 10 — Sécurité, propriété intellectuelle, coûts

- Aucune vidéo, musique, photo ni voix MASTER ne doit être publiée par défaut dans `public/` ou un CDN tiers à partir de ce nouvel outil.
- `.gitignore` sur `assets-private/`, `outputs/`, `.env`, tokens et exports sensibles.
- Utiliser uniquement les références que l'utilisateur a autorisées. Ne pas chercher d'autre visage « ressemblant ».
- **Ne pas lancer de nouveaux crédits Higgsfield** sans proposition de coût et validation ; l'application doit préparer les médias et non lancer automatiquement de génération payante.
- Interdire publication publique et modifications de visibilité GitHub non demandées ; ne pas modifier le canon V22/V26.

## 11 — Mode opératoire Codex / Claude

1. Afficher un diagnostic bref du dépôt existant, composants déjà utilisables, conflits possibles.
2. Implémenter le P0 réellement fonctionnel ; pas de mock UI inerte. Si des vrais assets manquent, faire tourner la whitebox avec PROXY et mécanisme d'import.
3. Réutiliser les fichiers du pack `ANGLE_MORT_WHITEBOX_A_C` comme données `S08.json` et `S09.json`, en validant les liens sources.
4. Lancer unit tests, Playwright, build, export P0 S08/S09 ; produire les fichiers.
5. Donner la liste des fichiers modifiés, résultats de commande, screenshots, vidéo clay, problèmes restants P0/P1/P2.
6. Proposer ensuite la suite P1 (import Blender/GLB avec morph targets) et P2 (40 plans/batch), sans bloquer le livrable P0.

### Critère final
**Je dois pouvoir ouvrir localement le navigateur, lancer S08, entendre les quatre voix, voir bouger alternativement les lèvres de Marvin puis de Carla, regarder les deux mâchoires dorées de Marvin, naviguer image par image, exporter une animatique MP4 et obtenir un rapport QA. Puis reproduire exactement ce workflow sur S09, sans changer le canon.**
