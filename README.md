# ANGLE MORT

Projet de production de l’épisode 1 : sources cinéma, voix, références des personnages, classeurs de contrôle, découpage et projets de mise en scène.

## État au 30 novembre 2026

L’épisode de référence V49 dure 2 min 30. Ses 52 dernières secondes demandent encore des corrections de continuité et d’articulation.

Le premier essai de reprise concerne Marvin : « Même par les petites rues ? », plan P02 de 110,125 à 112,625 s. Le candidat Seedance V51 améliore la fermeture des lèvres. Le candidat MAGI-2 a été conservé pour comparaison mais n’a pas été retenu à cause du rendu des grillz. Ces essais ne constituent pas un épisode intégral corrigé.

Les vrais fichiers sont archivés dans le dépôt : vidéos, audio, images, classeurs et scripts. Les liens contenus dans les documents sont des références complémentaires. Le manifeste indique les empreintes SHA-256 et la provenance des fichiers sauvegardés.

## Sauvegarde des sources vérifiée

Le périmètre historique comprend **974 entrées de sources, représentant 599 contenus distincts** : montages et prises cinéma, voix, images et GIF de référence, classeurs, packs de production, GLB, scripts Blender et projets Three.js. Les noms et chemins historiques sont conservés ; les fichiers identiques partagent le même objet Git.

Les **48 fichiers suivis du contrôle Three.js V50** sont disponibles dans `web/controle-v50`. Leur version source est le commit `4655023af2a6724852926ed6ce980b422eb3c1b3`. Le site n’a pas été modifié ni redéployé pour cette sauvegarde.

L’archive multipiste V47 originale dépasse la taille admise pour un fichier Git. Elle est disponible comme [pièce native de la release des sources](https://github.com/smokersklubs-dot/angle-mort/releases/tag/archive-sources-2026-11-30). Ses **26 fichiers**, dont les pistes WAV et les scènes, sont aussi présents individuellement dans `episodes/ep01/source_v47/`. La taille et le SHA256 du ZIP de la release ont été vérifiés.

Le [rapport de vérification](production/manifests/archive_2026-11-30/verification.json) couvre les **1 034 entrées** du périmètre source, site et audits. Le [mapping des fichiers](production/manifests/archive_2026-11-30/repository_mapping.json) relie les chemins d’origine aux emplacements du dépôt. Les parties de transfert ont été retirées de l’arbre courant après la reconstruction et le contrôle des fichiers finaux.

Cette sauvegarde historique couvre les sources jusqu’aux essais V51. Les nouveaux fichiers de production V52 sont ajoutés après stabilisation du montage et des rapports correspondants.

## Organisation

| Dossier | Contenu |
|---|---|
| `assets/characters` | Références visuelles et vocales |
| `episodes/ep01/bibles` | Bibles et historique documentaire |
| `episodes/ep01/versions/v49` | Épisode de référence et dossier de livraison |
| `episodes/ep01/versions/v50` | Contrôle bouche et caméras |
| `episodes/ep01/versions/v51` | Essai Marvin, comparaison des modèles et sources de travail |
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
