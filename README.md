# ANGLE MORT

Projet de production d’ANGLE MORT : sources cinéma, voix, références des personnages, classeurs de contrôle, découpage, épisodes et projets de mise en scène.

## Premier plan de l’épisode 2 — V56, 3 décembre 2026

La première prise cinéma de **P02_S01** est produite : **8 secondes, 1920 × 1080, 24 images/s**, avec les deux répliques V55, la voix Marvin conservée et **CARLA STUDIO — ANGLE MORT**. MAGI-2 a été utilisé après vérification du catalogue et un devis de **20 crédits** pour cette génération.

- [Voir le premier plan avec son](episodes/ep02/versions/v56/outputs/ANGLE_MORT_EP02_P02_S01_V56_REVIEW_16x9.mp4)
- [Dossier de production, sources et observations](episodes/ep02/versions/v56/README.md)
- [Ouvrir cette prise dans le studio V56](projects/studio-v56/README.md)
- [Contrôle visuel détaillé](episodes/ep02/versions/v56/qa/visual_review_agent.md)

**Statut : prise reçue, à reprendre artistiquement.** Les lèvres se ferment au repos et les deux rangées de dents sont distinctes, mais les grillz sont trop lumineux et exposés autour de 1,48–1,72 s ; l’expression et le regard de Marvin sont trop appuyés. La prise reste non sélectionnée et n’est pas ajoutée au montage de la saison. Les contrôles techniques du fichier ne valent pas validation artistique.

**Démarrage V56 :** `DEMARRER_STUDIO_V56.cmd` sous Windows ou `sh START_STUDIO_V56.sh` sous Linux/macOS. Le nouveau dossier de travail conserve V55 et les montages précédents.

## Révision V55 — 3 décembre 2026

La [copie V55](projects/studio-v55/README.md) intègre les cinq répliques de Carla avec la voix demandée **CARLA STUDIO — ANGLE MORT** dans deux exports de travail de l’épisode 1. Elle enrichit aussi les 42 plans suivants : **103 répliques et 723 mots**, sur les mêmes 450 secondes, avec la trame V22 conservée.

- [Comparatif Carla avant/après](episodes/ep01/versions/v55/outputs/ANGLE_MORT_CARLA_AVANT_APRES_V55.mp4)
- [Scénario enrichi des parties 2 à 4](projects/studio-v55/content/ANGLE_MORT_EPISODES_2_A_4_V55.md)
- [Classeur voix et dialogues](projects/studio-v55/outputs/ANGLE_MORT_DIALOGUES_VOIX_V55.xlsx)
- [Ouvrir V55 dans le studio local](projects/studio-v55/README.md#ouvrir-cette-copie-dans-le-studio-local)

**Démarrage V55 :** `DEMARRER_STUDIO_V55.cmd` sous Windows ou `sh START_STUDIO_V55.sh` sous Linux/macOS. Cette version utilise un nouveau dossier de travail et conserve les montages précédents.

Les images de l’épisode 1 restent celles de V52 : la synchronisation des lèvres Carla et la correction de Marvin restent à reprendre. Les voix et plans cinéma de la suite restent à produire. Les exports V55 sont des versions de travail, pas une validation finale de l’épisode.

## Studio local de montage et de production — V54

Le [studio local](apps/studio-local/README.md) réunit une timeline multipiste, les médias réels, la maquette Three.js/WebGL, les scènes Blender, les voix, les prises et l’historique. Claude Code et Codex peuvent le piloter par le même serveur MCP local. Les paquets de plans préparent les appels à Higgsfield depuis l’agent authentifié sur la machine de l’utilisateur.

**Démarrage :** extraire le pack complet ou récupérer les dossiers nécessaires, puis ouvrir `DEMARRER_STUDIO_LOCAL.cmd` sous Windows. Sous Linux/macOS : `sh START_STUDIO_LOCAL.sh`. Python 3.10+ est requis ; FFmpeg/ffprobe servent au montage et Blender aux rendus. L’interface compilée est incluse, sans installation Node pour l’utilisateur.

- [Guide de lancement et fonctions livrées](apps/studio-local/README.md)
- [Conception du studio complet et progression](apps/studio-local/docs/STUDIO_COMPLET.md)
- [Claude, Codex, MCP, Higgsfield et Blender](apps/studio-local/docs/INTEGRATIONS.md)
- [Rapport des vérifications et limites](apps/studio-local/docs/VERIFICATION.md)
- [Source du studio V53 et prévisualisations](web/studio-v53)
- [Conducteur de 60 plans et scènes de la mini-saison](projects/studio-v53)

Le conducteur propose **600 secondes**. Le montage local reprend **150 secondes de film V52** ; les 450 secondes supplémentaires restent à produire. Les mannequins et les rendus blancs servent à la mise en scène. Leur présence ne valide pas une correction des plans cinéma ni la bouche de Marvin.

## État au 30 novembre 2026

L’épisode 1 V52 est produit dans les deux formats : **150 secondes, 3 600 images à 24 images/s**, avec le mix AAC existant de V49 copié sans réencodage. Ce mix historique contient encore l’ancienne Carla, corrigée dans la copie de travail V55 ci-dessus. Les reprises de Dylan/Ji dans l’utilitaire, le raccord montre, le plan console S06 et le bloc final Marvin–Carla sont intégrés.

- [Film YouTube 16:9](episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4)
- [Film TikTok 9:16 plein cadre](episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_TIKTOK_9x16_V52.mp4)
- [Comparaison cinéma Marvin avant/après](episodes/ep01/versions/v52/outputs/ANGLE_MORT_MARVIN_AVANT_APRES_V52.mp4)
- [Classeur de contrôle V52](episodes/ep01/versions/v52/outputs/ANGLE_MORT_CONTROLE_BOUCHE_CAMERAS_V52.xlsx)
- [Notes de livraison et limites](episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_NOTES_V52.md)
- [Sources, choix de prises et reproduction du montage](episodes/ep01/versions/v52/README.md)

Les deux exports ont passé le décodage complet, le contrôle de cadence et de durée, le contrôle faststart et la comparaison des 7 033 paquets AAC à la source. Les planches du film complet, les paires de raccords et les nouveaux cadrages verticaux ont été examinés. Les limites d’articulation et de regard relevées restent explicites dans le registre de sélection ; les contrôles ne valent pas certification de chaque phonème.

Les vrais fichiers sont archivés dans le dépôt : vidéos, audio, images, classeurs et scripts. Les URL de provenance ne remplacent pas les médias. Les essais écartés restent disponibles avec leurs décisions de contrôle. Les sources historiques et la V49 sont conservées.

## Sauvegarde des sources vérifiée

Le périmètre historique comprend **974 entrées de sources, représentant 599 contenus distincts** : montages et prises cinéma, voix, images et GIF de référence, classeurs, packs de production, GLB, scripts Blender et projets Three.js. Les noms et chemins historiques sont conservés ; les fichiers identiques partagent le même objet Git.

Les **48 fichiers suivis du contrôle Three.js V50** sont disponibles dans `web/controle-v50`. Leur version source est le commit `4655023af2a6724852926ed6ce980b422eb3c1b3`. Le site n’a pas été modifié ni redéployé pour cette sauvegarde.

L’archive multipiste V47 originale dépasse la taille admise pour un fichier Git. Elle est disponible comme [pièce native de la release des sources](https://github.com/smokersklubs-dot/angle-mort/releases/tag/archive-sources-2026-11-30). Ses **26 fichiers**, dont les pistes WAV et les scènes, sont aussi présents individuellement dans `episodes/ep01/source_v47/`. La taille et le SHA256 du ZIP de la release ont été vérifiés.

Le [rapport de vérification](production/manifests/archive_2026-11-30/verification.json) couvre les **1 034 entrées** du périmètre source, site et audits. Le [mapping des fichiers](production/manifests/archive_2026-11-30/repository_mapping.json) relie les chemins d’origine aux emplacements du dépôt. Les parties de transfert ont été retirées de l’arbre courant après la reconstruction et le contrôle des fichiers finaux.

Cette sauvegarde historique couvre les sources jusqu’aux essais V51. Le lot V52 possède son propre [mapping](production/manifests/v52/repository_mapping.json), son [contrôle des métadonnées](production/manifests/v52/security_review.json) et son rapport de vérification après restauration. Les deux périmètres restent identifiables séparément.

## Organisation

| Dossier | Contenu |
|---|---|
| `assets/characters` | Références visuelles et vocales |
| `episodes/ep01/bibles` | Bibles et historique documentaire |
| `episodes/ep01/versions/v49` | Épisode de référence et dossier de livraison |
| `episodes/ep01/versions/v50` | Contrôle bouche et caméras |
| `episodes/ep01/versions/v51` | Essai Marvin, comparaison des modèles et sources de travail |
| `episodes/ep01/versions/v52` | Épisode repris, exports, comparaison Marvin, sources, essais et contrôles |
| `episodes/ep01/versions/v55` | Nouvelle voix Carla réellement intégrée, comparatif et deux exports de travail |
| `episodes/ep02/versions/v56` | Premier plan cinéma E2, prise MAGI-2, voix exactes, mix et contrôle artistique |
| `episodes/ep01/source_v47` | Dossier multipiste : scènes, WAV, montage et données caméra |
| `episodes/ep01/history` | Montages cinéma historiques V39 à V48 |
| `web/controle-v50` | Source suivie du contrôle Three.js bouche et caméras |
| `projects/history` | Projets Three.js, WebGL et Blender extraits, avec leurs références |
| `archives/sources` | Archives originales, classeurs et références historiques |
| `assets/references/cdn` | Médias et modèles référencés par les anciens dossiers |
| `production/manifests` | Inventaires et empreintes des fichiers |
| `apps/studio-local` | Application locale V54, serveur MCP, montage FFmpeg, pont Blender et documentation |
| `web/studio-v53` | Studio de prévisualisation V53 et ressources Three.js réutilisées |
| `projects/studio-v53` | Conducteur de 600 secondes, décors, personnages blancs et projet Blender natif |
| `projects/studio-v55` | Conducteur dialogué enrichi, sources, registre avant/après et classeur voix |
| `projects/studio-v56` | Import de la première prise E2 reçue, mission de revue et espace séparé |

Les anciens essais gardent leur statut de production. Leur présence dans l’archive ne vaut pas validation artistique ni intégration dans l’épisode courant.

## Reprendre la production

1. Lire la bible la plus récente et le classeur de contrôle.
2. Conserver les visages et les voix approuvés. Le gabarit Three.js sert au contrôle de mise en scène ; il ne remplace pas les images cinéma.
3. Comparer chaque reprise à ses sources, avec le son, avant intégration.
4. Conserver les versions précédentes et enregistrer les timecodes, sources et décisions.
5. Prioriser la validation des corrections de l’épisode 1, tout en préparant la suite dans le conducteur et les plateaux du studio local. Garder distincts les statuts préparé, produit, retenu et intégré.

Les fichiers de contrôle distinguent les vérifications techniques de la validation artistique. Un export lisible ne prouve pas à lui seul la cohérence des lèvres, des grillz, des regards ou des raccords.
