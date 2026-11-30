# ANGLE MORT

Projet de production de l’épisode 1 : sources cinéma, voix, références des personnages, classeurs de contrôle, découpage et projets de mise en scène.

## État au 30 novembre 2026

L’épisode 1 V52 est produit dans les deux formats : **150 secondes, 3 600 images à 24 images/s**, avec le mix AAC approuvé de V49 copié sans réencodage. Les reprises de Dylan/Ji dans l’utilitaire, le raccord montre, le plan console S06 et le bloc final Marvin–Carla sont intégrés.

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
| `episodes/ep01/source_v47` | Dossier multipiste : scènes, WAV, montage et données caméra |
| `episodes/ep01/history` | Montages cinéma historiques V39 à V48 |
| `web/controle-v50` | Source suivie du contrôle Three.js bouche et caméras |
| `projects/history` | Projets Three.js, WebGL et Blender extraits, avec leurs références |
| `archives/sources` | Archives originales, classeurs et références historiques |
| `assets/references/cdn` | Médias et modèles référencés par les anciens dossiers |
| `production/manifests` | Inventaires et empreintes des fichiers |

Les anciens essais gardent leur statut de production. Leur présence dans l’archive ne vaut pas validation artistique ni intégration dans l’épisode courant.

## Reprendre la production

1. Lire la bible la plus récente et le classeur de contrôle.
2. Conserver les visages et les voix approuvés. Le gabarit Three.js sert au contrôle de mise en scène ; il ne remplace pas les images cinéma.
3. Comparer chaque reprise à ses sources, avec le son, avant intégration.
4. Conserver les versions précédentes et enregistrer les timecodes, sources et décisions.
5. Finaliser l’épisode 1 avant de commencer l’épisode 2.

Les fichiers de contrôle distinguent les vérifications techniques de la validation artistique. Un export lisible ne prouve pas à lui seul la cohérence des lèvres, des grillz, des regards ou des raccords.
