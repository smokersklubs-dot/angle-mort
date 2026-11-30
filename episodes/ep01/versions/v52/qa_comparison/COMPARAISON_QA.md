# Comparatif Marvin V52 — contrôle final

**Résultat : montage comparatif techniquement conforme, cadrages de contrôle revus sur le MP4 encodé.**

Fichier : `/workspace/scratch/4919db443c25/angle_mort/v52/outputs/ANGLE_MORT_MARVIN_AVANT_APRES_V52.mp4`

- 1920 × 1080, 24 images/s, 226 images, 9,416667 secondes.
- H.264 / yuv420p / BT.709, AAC stéréo 48 kHz, faststart.
- Une seule piste audio : les trois découpes du mix V49 approuvé, 452 000 échantillons par canal, sans synthèse ni étirement, sans changement de gain.
- Le WAV intermédiaire est identique aux échantillons décodés du master ; seule la compression AAC finale change la forme d'onde. Corrélation AAC : 0,999898 / 0,999937 ; décalage mesuré : 0 échantillon ; aucune saturation détectée.
- Décodage vidéo et audio complet sans erreur.

## Sources et temps

| Passage | Images V49 | Images utiles après | Durée |
|---|---:|---:|---:|
| M2 | 2643–2702 | pilote V51, 0–59 | 2,5 s |
| P04 | 2814–2912 | P04_SYNC_V52, 0–98 | 4,125 s |
| P06 | 3034–3100 | P06_HD_MASTER_ALIGNED_V52, 0–66 | 2,791667 s |

## Mise en page vérifiée

AVANT V49 à gauche, APRÈS V52 à droite. Chaque image cinéma reste entière et à sa vitesse réelle. Les détails de lèvres sont des agrandissements uniformes de la même image, sans correction de couleur, peinture, accentuation ou déformation.

P04 conserve son exposition originale sombre ; sa zone de détail suit le visage. P06 utilise trois zones correspondant aux caméras originales, avec changements exacts aux images locales 19 et 57. Les images 18/19 et 56/57 du MP4 encodé ont été revues. Au passage M2, la coupe originale vers Carla à l'image 52 reste visible ; le détail indique que Marvin est hors champ et ne montre pas de bouche figée.

Les coupes originales ont aussi été détectées dans la vidéo finale : M2 `[52]`, P04 `[]`, P06 `[19, 57]`. Le décodeur brut utilise désormais `fps_mode passthrough`, ce qui évite toute répétition de cadence dans l'intermédiaire.

19 images encodées ont été inspectées pour les cadrages des bouches et les frontières des segments ; les planches de contrôle sont dans ce répertoire.

## Limites du contrôle

Ce fichier est un supplément de comparaison, pas l'épisode complet. Les vérifications audio sont numériques ; aucune écoute perceptive ni certification phonème par phonème n'est revendiquée par ce contrôle.

## Intégrité

- Taille : 3290233 octets.
- SHA-256 vidéo : `74e226ded22c84c1e440e6e5588b9977d3f0e1f6193b2a257b36c71f92b4ca6f`.
- Script : `/workspace/scratch/4919db443c25/angle_mort/v52/scripts/build_marvin_comparison_v52.py`.
- Provenance : `/workspace/scratch/4919db443c25/angle_mort/v52/outputs/ANGLE_MORT_MARVIN_AVANT_APRES_V52_PROVENANCE.json`.
