# ANGLE MORT — Whitebox Studio V36 · Visages MASTER projetés (sans Tripo)

**Périmètre : épisode 1, S08/S09.** Le moteur Three.js/WebGL et les 2 rigs clay V35 restent présents. Cette version ajoute **deux proxies 3D texturés par projection des portraits MASTER déjà approuvés**, générés localement en Python/Pillow/numpy, **sans Tripo et sans aucun générateur 3D externe**.

## Livrables réels

- `assets/rigs/MARVIN_PHOTO_PROXY_FACIAL_RIG_V36.glb`
- `assets/rigs/CARLA_PHOTO_PROXY_FACIAL_RIG_V36.glb`
- `assets-private/masters/*.png` : les deux **images originales fournies**, conservées localement dans l'archive ; **ne pas publier le projet tel quel**.
- `tools/build_photo_projection_v36.py` : reconstruction reproductible du maillage photo-projeté et des 8 déformations faciales, sans service IA ni API.
- `tools/validate_photo_projection_v36.py` : vérifie l'origine photo, le maillage, les visèmes, les ressources intégrées, la mâchoire et les grillz.
- `tools/blender_import_photo_proxies_v36.py` : ouvre les GLB dans Blender 5.x et prépare un fichier `.blend` modifiable ; le fichier `.blend` sera créé **sur la machine où Blender est installé**, il n'est pas livré comme déjà généré.
- `output/V36_PHOTO_MASTER_QA.json` : rapport contrôlé, avec statut **TECHNIQUE SEULEMENT**.

**Différence importante :** contrairement aux figurines V35, l'apparence faciale visible de face vient des pixels des véritables portraits approuvés. La surface est un **maillage 3D courbé** à 2 279 sommets, pilotable par huit morph targets, et la mâchoire V35 est conservée. Cela ne donne **pas** la véritable anatomie arrière/latérale du crâne, une photogrammétrie multi-vues ou un film prêt à sortir. Une seule photographie ne permet pas de certifier le visage à 360°.

## Installation et essai

Sur Windows : extraire le ZIP puis lancer `LANCER_WINDOWS.bat` (Node.js et accès Internet nécessaires au premier `npm install`). Sur Linux : `bash LANCER_LINUX.sh`.

```bash
npm install
npm run vendor:three
npm start
```

Ouvrir `http://127.0.0.1:8765` : l'application charge par défaut les **VISAGES MASTER PROJETÉS V36** lorsque WebGL et Three.js sont disponibles. Le bouton « COMPARER AVEC RIGS CLAY V35 » ramène les figures neutres. Le chargement est local ; aucune image n'est envoyée à Higgsfield, fal ou un autre service.

Si Three.js est absent, le studio passe en **secours 2.5D**. Ce mode **ne valide ni les nouveaux GLB ni leur comportement Three.js**. Il faut tester sur la machine avec la dépendance téléchargée.

## Vérifications

```bash
npm test
npm run build:photo
npm run validate:photo
python tools/browser_smoke.py
```

Le rendu `output/*_FACE_PREVIEW_V36_OPENGL.png` a été obtenu avec un moteur glTF/OpenGL indépendant (VTK), **pas** avec Three.js. Il confirme orientation, géométrie et présence des textures, mais peut afficher les grillz au repos car il n'exécute pas le pilote temporel Three.js.

## Contrôle manuel de S08

| Temps local S08 | Intervention attendue | Attendu en QA |
|---|---|---|
| 1,0 s | Silence | Deux bouches au repos |
| 4,7 s | Marvin | Visèmes Marvin, bouche Carla fermée, grillz haut et bas uniquement si ouverture |
| 9,3 s | Carla | Carla doit mouvoir ses lèvres, Marvin au repos |
| 13,4 s | Marvin | Deuxième question, Marvin parle seul |
| 15,5 s | Carla | Carla répond et ses lèvres bougent |

S09 réutilise le même système avec ses 17 secondes. **La version vidéo S08 précédemment refusée ne devient pas valide avec ce logiciel.** Il faut encore corriger et juger la synchronisation réelle sur un film produit, pas seulement dans les guides.

## Étape requise pour de vrais visages 3D riggés

1. Reconstituer et valider **plusieurs vues du même visage** (face, 3/4 droit et gauche, profil droit et gauche), en utilisant les GIFs/sources déjà disponibles, sans mélanger des visages divergents.
2. Faire une **retopologie anatomique** sous Blender 5.x : orbites, paupières, nez, joues, lèvres, dents, gencives, cavité buccale et mâchoire distincte.
3. Construire et corriger les blendshapes/shape keys (au minimum visèmes français, clignement, regard, sourcils, bouche en forme U/O/A/E, consonnes M/F/S).
4. Pour Marvin, modéliser des **grillz stables sur les deux arcades** et les rattacher au crâne/mâchoire ; ne pas peindre simplement de l'or sur une texture.
5. Vérifier face, profils, rotation de tête, sourire, fermeture des lèvres, puis rapprocher les animations de la bande audio validée image par image.
6. **Après** la validation de ces modèles, utiliser l'animatique comme guide pour Higgsfield, en contrôlant chaque prise.

**Ce projet ne dépense aucun crédit de génération vidéo, n'utilise pas Tripo et ne déploie aucun dépôt GitHub.**
