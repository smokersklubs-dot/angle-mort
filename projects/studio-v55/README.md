# ANGLE MORT — V55 : Carla et dialogues de la suite

Révision du **3 décembre 2026**. Cette copie apporte la voix Carla demandée dans les 150 secondes existantes et une réécriture dialoguée des 450 secondes suivantes. Les sources V52/V53 sont conservées.

## Écouter et regarder

- [Comparatif Carla avant/après, 9,75 s](../../episodes/ep01/versions/v55/outputs/ANGLE_MORT_CARLA_AVANT_APRES_V55.mp4)
- [Épisode 1 horizontal 16:9, 2 min 30](../../episodes/ep01/versions/v55/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V55_VOIX_TRAVAIL.mp4)
- [Épisode 1 vertical 9:16, 2 min 30](../../episodes/ep01/versions/v55/outputs/ANGLE_MORT_EP01_TIKTOK_9x16_V55_VOIX_TRAVAIL.mp4)
- [Les cinq répliques avec la voix Carla Studio](../../episodes/ep01/versions/v55/outputs/CARLA_STUDIO_V55_TAKE01.wav)

La voix **CARLA STUDIO — ANGLE MORT**, identifiant HeyGen `980776d39aa34c288620ff31e298a333`, a été retrouvée dans la bible V48, vérifiée ACTIVE puis utilisée pour une seule synthèse. Les cinq textes de l’épisode 1 sont inchangés. Les prises sont découpées, placées dans le montage et enregistrées séparément.

**Les exports portent la mention « VOIX TRAVAIL ».** Leurs images sont celles de V52, sans nouvelle génération ni reprise labiale. Les nouvelles répliques ont un rythme plus court ; leur vitesse et leur hauteur n’ont pas été modifiées pour les faire durer artificiellement. Les lèvres de Carla doivent être resynchronisées sur ces prises. La reprise de la bouche et des grillz de Marvin reste distincte.

L’ancienne Carla existait également dans le son résiduel. Cette piste et l’ancienne piste Carla sont retirées des cinq fenêtres concernées ; l’ambiance historique A5 y prend le relais. Les bruitages exacts de ces fenêtres restent à contrôler. Les contrôles techniques du son et du décodage sont réalisés ; l’écoute de l’interprétation et de la prononciation reste à faire. Voir les [notes de mixage](../../episodes/ep01/versions/v55/CARLA_V55_MIX_NOTES.md).

## Lire la suite enrichie

- [Scénario à lire : épisodes 2 à 4](content/ANGLE_MORT_EPISODES_2_A_4_V55.md)
- [Scénario avec audit des sources et indications par plan](content/SCENARIO_DIALOGUE_V55.md)
- [Classeur de contrôle voix et dialogues](outputs/ANGLE_MORT_DIALOGUES_VOIX_V55.xlsx)
- [Registre avant/après](content/revision-v55.json)
- [Conducteur complet pour le studio](content/project.json)
- [Répliques avec timecodes en CSV](content/dialogues-v55.csv)

| Partie du cycle « À sec » | Durée | Mots V53 | Mots V55 |
|---|---:|---:|---:|
| P02 — La route se ferme | 2 min 30 | 68 | 247 |
| P03 — Le mauvais choix | 2 min 30 | 42 | 238 |
| P04 — Le port | 2 min 30 | 32 | 238 |
| **Suite complète** | **7 min 30** | **142** | **723** |

La suite passe de **18 à 103 répliques**. Les durées, les caméras et les quatre répliques pivots restent conservées. Les actions gagnent des gestes de jeu et les échanges précisent les relations : Dylan cherche sa place, Marvin le recadre, Carla défend sa connaissance du terrain et Ji observe sans révélation prématurée. Neuf plans restent sans dialogue.

Ces nouveaux dialogues sont une **version de travail modifiable**. Les temps de parole de la suite sont estimés et les voix ne sont pas encore enregistrées. Les 450 secondes de nouveaux plans cinéma restent à produire. Le fichier contient le format courant V22 de quatre parties de 150 secondes ; il ne reprend pas les anciens huit épisodes longs de V20.

## Ouvrir cette copie dans le studio local

À la racine du dépôt complet, sous Windows : ouvrir **`DEMARRER_STUDIO_V55.cmd`**. Sous Linux/macOS :

```bash
sh START_STUDIO_V55.sh
```

Le lancement prépare `apps/studio-local/workspace-v55`, importe les vrais médias et place le film V55 sur les pistes image et son. Il retrouve la bonne voix Carla, ses cinq clips, les 42 plans réécrits et les maquettes existantes. Il ne remplace pas un projet déjà monté dans un autre dossier. Relancer la même copie conserve les modifications faites dans l’interface.

Pour choisir un autre dossier de travail, utiliser l’initialisation explicite puis le serveur habituel :

```bash
python3 apps/studio-local/scripts/prepare_v55_workspace.py --workspace /chemin/vers/angle-mort-v55
python3 apps/studio-local/studio.py serve --workspace /chemin/vers/angle-mort-v55 --open
```

Le dossier de destination doit être neuf ou vide au premier lancement. Python 3.10+, FFmpeg et ffprobe sont nécessaires pour importer et contrôler les médias. L’interface compilée est déjà livrée dans le dépôt. Blender reste disponible pour la mise en scène ; aucune maquette blanche n’est présentée comme une image cinéma corrigée.

## Retrouver ou modifier une décision

Le [registre](content/revision-v55.json) conserve les dialogues et actions avant/après, les fichiers de voix, les plages de parole, les sources et leurs empreintes. Le studio journalise les imports, les prises sélectionnées et la mise en place du nouveau montage. Le film V52 reste dans le coffre et dans la révision initiale.

Pour reconstruire uniquement les données éditoriales V55 à partir de la proposition figée et des timings audio :

```bash
python3 projects/studio-v55/content/build_revision.py
```

Cette commande n’appelle aucun fournisseur et ne change aucun dossier de travail utilisateur. Les scripts média, leurs sources et leur contrôle sont dans `episodes/ep01/versions/v55`.

## Suite de production

1. Écouter les cinq nouvelles prises Carla dans le film et retenir leur interprétation.
2. Refaire ses lèvres sur ces prises et conserver la reprise cinéma prioritaire de Marvin.
3. Enregistrer et mettre en scène les dialogues P02–P04, puis remplacer les timings estimés par ceux des voix réelles.
4. Produire et contrôler les plans, les intégrer, puis revoir entièrement l’image et le son des deux formats avant validation finale.

Les statuts **produit**, **intégré dans un montage de travail** et **validé artistiquement** restent distincts.
