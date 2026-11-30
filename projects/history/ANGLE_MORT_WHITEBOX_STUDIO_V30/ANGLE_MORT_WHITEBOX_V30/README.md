# ANGLE MORT — Whitebox Studio V30 (pilote S08 / S09)

**Statut : prototype exécutable de prévisualisation et QA, PAS un film final.**

Ce dossier développe le pack **V29** en un lecteur de scènes à horloge déterministe (24 ips), avec personnages clay, pivot mandibulaire, visèmes éditables, caméras de contrôle, chronologie et export d'animatique. **Le véritable rig facial glTF, l'alignement automatique phonétique français, le comparateur IA/whitebox et le déploiement privé sont des chantiers P1** : ne pas confondre le proxy avec un visage MASTER.

## Démarrer sur un ordinateur

Prérequis : **Node.js 20+**, **Python 3.10+**, navigateur récent, une connexion Internet pour l'installation initiale. Optionnel pour exporter MP4 : **FFmpeg, Chromium, Playwright Python**.

```bash
cd ANGLE_MORT_WHITEBOX_V30
npm install
npm run vendor:three
npm start
```

Ouvrir `http://127.0.0.1:8765`. **Ne pas ouvrir `index.html` directement avec `file://`** : les scènes JSON sont chargées par fetch.

Si Three.js n'a pas été installé, la page essaie de récupérer le module depuis jsDelivr. Si aucune connexion n'est disponible, elle bascule sur un **aperçu 2.5D de secours** clairement signalé (même moteur temporel, pas un vrai rendu Three.js). L'installation `npm install` + `npm run vendor:three` active le vrai moteur **Three.js / WebGL** localement.

> L'application reste locale sur `127.0.0.1`. Ne pas publier sur un domaine public sans contrôle des assets et des URLs privés.

## Pilotage

- Choisir **S08** (19,042 s) ou **S09** (17 s).
- **Espace** pour lecture/pause ; flèches **← →** pour décaler d'**une image**.
- Caméras : `MASTER`, `MARVIN_FACE_QA`, `CARLA_FACE_QA`, `SPLIT_QA`, `OVERHEAD`.
- Avec S08, le master reste un **plan moyen à deux** ; S09 utilise les **champs/contrechamps** guidés par l'intervenant courant.
- Modifier la position X/Z, rotation Y des proxies et amplitude de la mâchoire.
- Cliquer un événement de dialogue, puis un visème ; ajuster sa forme, son poids, son début et sa fin à 24 ips.
- Exporter une capture PNG, un **JSON de scène**, un **JSON de visèmes** et le **rapport QA**.
- Le navigateur essaie l'audio approuvé hébergé sur Higgsfield. S'il est inaccessible (absence réseau, lien expiré, protection CORS), choisir **CHARGER AUDIO** et sélectionner localement la bande MP3 validée. **L'outil n'envoie pas ce fichier** ; il le lit localement via Object URL.

## Export d'animatique MP4

Installer **FFmpeg**, **Chromium** et Python Playwright (`pip install playwright`). Sur Windows, indiquer le chemin Chrome avec `--chrome "..."`.

```bash
python tools/render_animatic.py --scene S08
python tools/render_animatic.py --scene S09
python tools/render_animatic.py --scene S08 --audio "CHEMIN/vers/S08_valide.mp3"
python tools/render_animatic.py --scene S09 --audio "CHEMIN/vers/S09_valide.mp3"
python tools/render_animatic.py --scene all --require-three
```

Chaque image est calculée à **`temps = numéro_image / 24`** ; le lecteur ne filme jamais le navigateur en temps réel. L'audio, lorsqu'il est fourni, est multiplexé après le rendu. Les longueurs sont quantifiées à la grille 24 ips ; S08 fait 458 images et S09 408 images. S08 conserve 19,042 s comme source canonique (une différence d'au plus une image est normale selon le conteneur vidéo).

Les exports sans `--audio` sont **muets** et doivent être considérés comme une démonstration des visèmes, non des films terminés. L'outil produit aussi des captures de contrôle et un rapport QA JSON sous `output/`.

## Tests automatisés

```bash
npm test
python tools/browser_smoke.py
```

Les tests assurent notamment : bonne bouche par intervenant, bouche fermée en silence, durée/framerate, règle des **deux rangées de grillz** de Marvin dans les manifestes, édition de visème, choix de caméra, export JSON et navigation S08/S09. Les tests automatiques ne prouvent ni le réalisme d'un visage, ni la fidélité des vrais visèmes français.

## Sources et identité

- Source de cadrage, décor, durées, personnages : **Bible V22** (non modifiée).
- Noms/MASTER : **Registre V26** (`PERS-001` Marvin « Le M », `PERS-004` Carla).
- Dialogue et fenêtres de parole : **Manifestes V29** approuvés, repris sans changement de texte en V30.
- `scenes/S08.json` et `scenes/S09.json` contiennent des liens vers les bandes validées de Higgsfield. Ces liens sont des données de production à garder privées ; ils ne constituent PAS une permission de publication.
- Les personnages du viewport sont des silhouettes neutres de prévis ; **pas de recast, pas de nouveau visage, pas de modèle 3D MASTER supposé**.
- Les rangées dorées de Marvin sont attachées au haut du visage et au groupe mandibulaire inférieur dans la géométrie Three.js du prototype. Une vérification sur un vrai rig reste requise.
- Tous les visèmes de V30 sont **calculés par heuristique**, NON alignés phonétiquement sur le fichier audio. Le statut QA reste `REVIEW` jusqu'à inspection et correction humaines. Ne pas tromper la validation avec un faux `PASS`.

## Suite recommandée P1 / P2

**P1 :** importer des GLB authentiques avec morph targets, mixer phonème/visème français basé sur l'audio, régler les expressions avec graph editor et face rig, superposer la vidéo Higgsfield pour vérification image par image, calibrer les mouvements de tête et caméra, contrôler les 2 rangées de grillz sur le modèle 3D réel.

**P2 :** porter ce même pipeline à tous les plans de l'épisode 1 en alimentant les manifestes depuis les Excel V22/V26 (lecture seule), rendre en batch les 40 plans, produire des cartes de validation et automatiser l'assemblage.

**Aucun dépôt GitHub n'a été créé ni rendu public. Aucun déploiement n'a été fait. Aucune nouvelle génération vidéo Higgsfield n'a été commandée par ce prototype.**
