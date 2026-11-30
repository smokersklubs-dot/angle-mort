# Reconstruire l’épisode V52 depuis GitHub

Depuis la **racine du dépôt** `smokersklubs-dot/angle-mort`, utiliser l’EDL [episode_v52_github_edl.json](episode_v52_github_edl.json). Elle contient les chemins du dépôt et les prises effectivement utilisées dans les deux exports V52. Les 15 segments, les 17 pièces verticales, les recadrages et les paramètres d’encodage restent identiques au montage livré : **3 600 images à 24 i/s, soit 150 secondes**.

L’[EDL originale](episode_v52_edl.json) et le [rapport des exports livrés](outputs/ANGLE_MORT_EP01_QA_V52.json) restent inchangés. Leurs chemins de travail sont conservés comme provenance historique.

## Prérequis et prises retenues

Le checkout doit contenir les médias ordinaires du dépôt, y compris V49 et V51. Le script utilise Python 3, `ffmpeg` et `ffprobe`, avec l’encodeur `libx264`. Les exports livrés ont été produits avec FFmpeg `7.1.5-0+deb13u1`.

Les quatre remplacements appliqués lors du rendu sont intégrés dans la nouvelle EDL ; aucun `--override` n’est nécessaire.

| Source | Prise intégrée dans l’EDL |
|---|---|
| DYLAN | `episodes/ep01/versions/v52/synced/DYLAN_ALIGNED_SYNC_V52.mp4` |
| JI | `episodes/ep01/versions/v52/synced/JI_ALIGNED_SYNC_V52.mp4` |
| P01 | `episodes/ep01/versions/v52/selected/P01_HD_MASTER_ALIGNED_V52.mp4` |
| P06 | `episodes/ep01/versions/v52/selected/P06_HD_MASTER_ALIGNED_V52.mp4` |

P02 reprend le pilote V51 ; P04 reprend `P04_SYNC_V52.mp4`. Le master audio est `episodes/ep01/versions/v49/ANGLE_MORT_EP01_YOUTUBE_16x9_V49.mp4`. Les parties verticales conservées proviennent du TikTok V49 dans ce même dossier. Les 14 entrées ont été rapprochées des empreintes du rapport de rendu et des inventaires GitHub.

## Vérifier les entrées sans lancer de rendu

Exécuter cette commande depuis la racine du dépôt. Le mode `--plan-only` examine les sources et écrit le plan ; il n’encode aucun épisode.

```bash
python3 episodes/ep01/versions/v52/scripts/build_episode_v52.py \
  --project-root . \
  --edl episodes/ep01/versions/v52/episode_v52_github_edl.json \
  --format both \
  --soft-subs \
  --plan-only \
  --plan-json rebuild_v52/preflight.json
```

Le précontrôle doit signaler les 15 pièces YouTube et les 17 pièces TikTok, sans source manquante.

## Reconstruire les deux formats

Les fichiers de travail et les nouveaux exports vont dans `rebuild_v52/`, séparément des fichiers livrés et de leurs rapports.

```bash
python3 episodes/ep01/versions/v52/scripts/build_episode_v52.py \
  --project-root . \
  --edl episodes/ep01/versions/v52/episode_v52_github_edl.json \
  --format both \
  --preset fast \
  --soft-subs \
  --work-dir rebuild_v52/work \
  --output-dir rebuild_v52/exports \
  --render
```

`--soft-subs` conserve la piste de sous-titres `mov_text` du V49, comme dans les exports livrés. Le script copie le mix AAC approuvé, contrôle les paquets audio et leurs horodatages, vérifie la cadence et décode entièrement les deux MP4. Le rapport du nouveau rendu est écrit dans `rebuild_v52/exports/ANGLE_MORT_EP01_QA_V52.json` ; son statut attendu est `technical_checks_passed`.

Cette recette reproduit les sources, les coupes, les cadrages et le mix. Un réencodage peut avoir une empreinte différente selon la construction de FFmpeg/libx264 ; ses propres empreintes sont consignées dans son nouveau rapport. Les limites artistiques déjà documentées dans le contrôle V52 restent applicables.
