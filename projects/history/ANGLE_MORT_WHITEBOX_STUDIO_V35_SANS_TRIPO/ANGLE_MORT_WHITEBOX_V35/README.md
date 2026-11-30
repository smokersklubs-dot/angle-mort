# ANGLE MORT — Whitebox Studio V35 (sans Tripo)

**Pipeline validé : Three.js / WebGL + géométrie procédurale locale. Aucun moteur image-vers-3D tiers n'est utilisé pour les rigs V35.**

## Livrables réels

- `assets/rigs/MARVIN_PROCEDURAL_FACIAL_RIG_V35.glb` : personnage clay *technique*, 44 meshes, 8 morph targets, mâchoire articulée et deux rangées de grillz géométriquement rattachées à `Head` et `Jaw`.
- `assets/rigs/CARLA_PROCEDURAL_FACIAL_RIG_V35.glb` : personnage clay *technique*, 33 meshes, 8 morph targets, mâchoire articulée, lèvre inférieure et langue fixées à `Jaw`.
- Les deux GLB sont **programmés localement en Python (numpy/trimesh), sans Tripo, Meshy ni service de génération 3D**. On peut les reconstruire depuis `tools/build_procedural_v35.py`.
- Le studio couvre S08 (19,042 secondes, 458 images à 24 i/s) et S09 (17 secondes, 408 images). Les voix approuvées restent les références ; elles ne sont pas remplacées dans cette livraison.
- `guides/*V35.json` exporte une fiche par image : qui parle, bouche au repos ou en action, position caméra de la Bible et poids des morph targets.
- Les visèmes sont des **estimations phonétiques françaises** (S08 avec début/fin de mot approchés depuis MP3, S09 pré-alignement textuel). Ni les fonèmes ni la fidélité au vrai visage ne sont automatiquement validés.

## Installation locale

Windows : `LANCER_WINDOWS.bat`. Linux : `bash LANCER_LINUX.sh`.

Installation manuelle (Node.js 20+, Python 3) :

```bash
npm install
npm run vendor:three
npm start
```

Puis naviguer sur `http://127.0.0.1:8765`.

`npm install` doit télécharger la bibliothèque libre Three.js ; les modèles de personnages V35, eux, sont construits localement sans recours à un générateur. Si Three.js n'est pas installé, l'interface fonctionne avec son secours 2.5D : **ce secours n'est pas une validation du rendu WebGL**.

## Contrôles et export

```bash
npm test
npm run validate:rigs
npm run export:v35
npm run build:rigs
python tools/browser_smoke.py
```

`build:rigs` exige `numpy` et `trimesh`. Les modèles GLB prêts sont inclus, donc la reconstruction est facultative.

## Limites non négociables

1. **Ces modèles ne sont pas les visages MASTER** de Marvin et Carla ; ils ne doivent pas servir à inventer les véritables traits de visage de la série. Les portraits MASTER officiels restent inchangés.
2. Un rig clay n'est pas un acteur prêt pour le film ; son mouvement de bouche démontre seulement une mécanique réutilisable.
3. Les vidéos S08/S09 précédemment refusées ne deviennent pas valides avec ce prototype ; le manque de lipsync de Carla doit être corrigé sur une animation finale réellement contrôlée.
4. **Ne pas réimporter ni utiliser les modèles des V33/V34 issus de générateurs externes.** Ils ne sont présents ni dans ce projet ni dans ses manifests.
5. Aucun modèle 3D génératif n'a été acheté ou utilisé pour produire V35 ; aucune vidéo Higgsfield n'a été lancée.

## Bilan des tests

- 49 tests Node (séparation de voix, durées, huit morphs, grillz upper/head et lower/jaw, provenance locale, validation glTF).
- Validation de l'en-tête GLB glTF2, du graphe de nœuds et des morph targets par `tools/validate_rigs_v35.py`.
- Smoke test du navigateur réalisé avec le **moteur de secours 2.5D**, pas avec le rendu Three.js/WebGL : l'installation npm était inaccessible dans l'environnement de contrôle.

**Prochaine réalisation** : tester V35 en WebGL sur une machine ayant Three.js, corriger manuellement l'alignement acoustique, puis seulement valider un vrai modèle facial 3D conforme aux portraits MASTER et préparer une nouvelle version S08.
