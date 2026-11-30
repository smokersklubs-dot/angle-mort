# ANGLE MORT — épisode 1, reprise cinéma V52

## État de cette version

Ce dossier conserve les sources, les essais et les prises choisies pour le nouveau montage de 150 secondes. Les deux exports sont rendus avec les prises précisées dans `selection_v52.json` et ont passé les contrôles techniques de l'assembleur. Les planches du film complet, toutes les paires de raccords et les nouveaux cadrages TikTok ont été examinés ; aucun cadre noir, bande ajoutée, étirement ou mauvais sujet cadré n'a été observé sur ces contrôles. Leur sauvegarde a été autorisée. Cela ne constitue pas une validation artistique par le spectateur ni une certification de chaque phonème.

L'archive historique jusqu'à V51 est conservée au commit `29a756110b3ff37a3afbad7133fbee33532988a4`. La V49 reste disponible intégralement. Les travaux V52 s'appuient sur son timing et sur son mix approuvé.

## Modifications du montage

Les dialogues de Dylan et Ji ont été repris dans l'habitacle de l'utilitaire. Les premières sorties Sync avaient une articulation trop tardive ; les prises retenues utilisent un remappage des images suivi d'une nouvelle synchronisation. Les sources initiales et les prises écartées sont conservées.

Le raccord de montre utilise un insert issu de la source, et le plan S06 replace l'écran du téléphone dans une console cohérente avec l'utilitaire. Les sources, les repères de cadrage, le compositing et les contrôles de notification sont dans `qa_sources/`.

Les 52 dernières secondes suivent le découpage Marvin–Carla préparé : mêmes positions et vêtements, trois caméras stables, dialogues conservés. Le plan P02 reprend l'essai cinéma V51 de « Même par les petites rues ? ». Les P01 et P06 retenus sont issus de nouvelles prises HD avec référence de grillz, remappées localement en 1280×720 avant le montage. Leurs fichiers RAW HD sont des sources de travail ; ils ne sont pas assemblés directement.

Le prototype de recoloration jaune des grillz et le P01 synchronisé dont les dents sont devenues blanches sont archivés avec les autres essais. Ils ne sont pas les prises retenues pour ces deux passages. Les rapports distinguent les vérifications du mouvement des lèvres, du matériau et du timing ; ils ne certifient pas automatiquement tous les phonèmes.

Les limites conservées dans le registre de sélection sont explicites : P04 et P06 présentent des clignements prolongés ou des paupières abaissées pendant la parole, avec la tête dirigée vers Carla. P07 comporte environ 0,23 seconde de préparation de la bouche avant la fenêtre de voix mesurée, puis une fermeture progressive. Les sources et les rapports permettent de revoir ces choix.

## Images, cadrage et son

L'EDL contient exactement 3 600 images à 24 images/s, soit 150 secondes. Le format YouTube est 1280×720. Le format TikTok est 1080×1920 plein cadre : les passages conservés utilisent la source verticale V49, et les nouveaux plans utilisent un crop de 405×720 avec `exact=1`, agrandi sans étirement.

Le crop vertical de la montre est placé à x=100 après contrôle du cadran. P01 passe du cadre Marvin au cadre Carla après 180 images ; P08 passe de Carla à Marvin après 126 images. Les autres cadrages sont explicités dans l'EDL.

Le mix AAC de V49 est copié indépendamment des vidéos de travail. Aucune voix générée par les modèles n'entre dans l'export final. Le script compare les paquets AAC, leurs timestamps et leurs données d'amorçage à la source ; il n'applique ni filtre audio ni réencodage. Les sous-titres `mov_text` V49 sont copiés comme piste désactivable avec `--soft-subs`.

## Sources et traçabilité

| Dossier ou fichier | Contenu |
|---|---|
| `raw/` | 11 prises générées, dont les deux sources HD de Marvin |
| `remapped/` | Bases visuelles remappées avant les nouveaux essais Sync |
| `synced/` | Prises Sync initiales, tests et variantes après remappage |
| `selected/` | Prises P01/P06 ramenées au timing approuvé et au repère 720p |
| `references/` | Références caméra, identité et habitacle utilisées pour les reprises |
| `qa/`, `qa_aligned/`, `qa_independent/` | Rapports et planches de contrôle |
| `qa_sources/` | Sources et code du raccord montre, du compositing S06 et de l'essai grillz écarté |
| `generation_register_v52.json` | 24 jobs, UUID, modèles, URL CDN publiques et devis enregistrés |
| `episode_v52_edl.json` | EDL original du travail local |
| `episode_v52_github_edl.json` | Même découpage, chemins adaptés à ce dépôt et choix de prises retenus |
| `selection_v52.json`, `assembly_selection_v52.json` | Prises retenues, limites et empreintes des sources |
| `scripts/` | Assemblage, remappage et fabrication des planches de contrôle |

Le registre totalise **1 303,7 crédits de devis** pour les 24 jobs V52, essais écartés compris. Ce total décrit les devis enregistrés ; il n'est pas un relevé de facturation. L'essai V51 antérieur reste tracé dans son propre dossier.

Le manifeste `production/manifests/v52/repository_mapping.json`, à la racine du dépôt, relie chaque chemin source au fichier sauvegardé et à ses empreintes SHA256 et Git. Les URL CDN sont une provenance et un moyen de transfert : les médias doivent être matérialisés dans Git et vérifiés avant d'annoncer la sauvegarde complète. Les séquences de centaines d'images de contrôle et les caches de rendu sont reproductibles et ne sont pas ajoutés individuellement ; les sources, scripts et planches de synthèse sont conservés.

## Reproduire le montage

La recette détaillée est dans [REBUILD_V52.md](REBUILD_V52.md). À lancer depuis la racine d'une copie complète du dépôt, avec Python 3 et FFmpeg disponibles. Sans `--render`, le script vérifie uniquement l'EDL et la disponibilité des entrées.

```bash
python3 episodes/ep01/versions/v52/scripts/build_episode_v52.py \
  --project-root . \
  --edl episodes/ep01/versions/v52/episode_v52_github_edl.json \
  --plan-only
```

Pour reconstruire les deux formats après vérification de la sélection :

```bash
python3 episodes/ep01/versions/v52/scripts/build_episode_v52.py \
  --project-root . \
  --edl episodes/ep01/versions/v52/episode_v52_github_edl.json \
  --output-dir episodes/ep01/versions/v52/outputs \
  --work-dir episodes/ep01/versions/v52/render_work \
  --render --format both --soft-subs
```

Le script refuse de remplacer des exports existants sans `--overwrite`. Il vérifie les dimensions et la cadence des entrées, l'empreinte du master audio, le nombre d'images, la durée, la lecture complète, le positionnement `faststart` et l'identité des paquets audio avant de promouvoir un export en fichier final. Les résultats techniques sont enregistrés dans `ANGLE_MORT_EP01_QA_V52.json` lorsqu'un rendu est terminé.

## Exports produits et contrôlés techniquement

| Export | Dimensions | Taille | SHA256 |
|---|---|---:|---|
| [YouTube V52](outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4) | 1280×720 | 35 969 165 octets | `94f6d9d725087964b348db726333c77cb5bee20af0ecc268d77242acc6d1c73a` |
| [TikTok V52](outputs/ANGLE_MORT_EP01_TIKTOK_9x16_V52.mp4) | 1080×1920 | 69 223 079 octets | `8a5698745f388fe64c2cc7288e40bdfe5e0b7843664cc1f2f0ac1f8309978e2a` |

Le [rapport technique](outputs/ANGLE_MORT_EP01_QA_V52.json) porte `technical_checks_passed`. Chacun des exports contient exactement 3 600 images décodées, à 24 images/s, pendant 150,000 secondes, en H.264 yuv420p BT.709 à pixels carrés. Le décodage intégral audio/vidéo et le placement `faststart` ont réussi. Les 7 033 paquets AAC et leurs horodatages sont identiques au V49 ; une piste de sous-titres est présente. La validation artistique finale reste distincte de ces contrôles.
