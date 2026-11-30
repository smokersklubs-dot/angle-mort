# ANGLE MORT — Épisode 1 — Version complète V52

## Les deux exports

| Fichier | Image | Durée | Cadence | Son |
|---|---|---:|---:|---|
| [ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4](ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4) | 1280 × 720, 16:9 | 150,000 s | 24 i/s | Mix V49 approuvé, copié à l’identique |
| [ANGLE_MORT_EP01_TIKTOK_9x16_V52.mp4](ANGLE_MORT_EP01_TIKTOK_9x16_V52.mp4) | 1080 × 1920, 9:16 plein écran | 150,000 s | 24 i/s | Même mix V49 approuvé |

Chaque export contient exactement **3 600 images**, une piste AAC stéréo 48 kHz et les sous-titres français V49 sous forme de piste activable. Les voix générées pendant les essais ne sont pas présentes dans ces exports. Le cadrage TikTok suit les personnages avec des cadres fixes et des coupes ; aucune bande ajoutée ni déformation n’a été observée dans les captures contrôlées.

## Corrections intégrées

Le bloc final de **98 à 150 secondes** est reconstruit selon les huit plans préparés, sur trois points de vue fixes : plan à deux, Marvin, Carla. Marvin demeure à gauche et Carla à droite. Les vêtements, accessoires et identités cinéma ont été comparés aux références disponibles.

- **« Même par les petites rues ? »** : le pilote cinéma V51 retenu est intégré à sa place exacte.
- **« On coupe par les petites rues… »** : la nouvelle prise P04 synchronisée remplace l’ancienne ; les grillz restent visibles pendant l’articulation.
- **Plan à deux P01 et « Alors tu proposes quoi ? » P06** : les premières prises aux dents trop pâles ont été écartées. Les reprises HD utilisent le véritable MASTER des grillz. Les deux rangées dorées sont lisibles, les dents du bas accompagnent visuellement la mâchoire et les lèvres recouvrent l’or à la fermeture.
- **Carla, Dylan et Ji** : les mouvements tardifs de bouche ont été ramenés dans les fenêtres des répliques, avec retour au repos pendant les silences examinés.
- **Habitacle** : les reprises de Dylan et Ji suivent l’utilitaire de référence. L’insert montre est recadré. La console du téléphone est harmonisée ; l’écran et la notification d’origine sont reportés image par image, avec leur timing conservé.

Le recalage porte sur les images. Le timing global et le son approuvé restent ceux de V49.

## Vérifications effectuées

Le [rapport technique](ANGLE_MORT_EP01_QA_V52.json) indique `technical_checks_passed` pour les deux fichiers :

- 150 secondes exactes, 3 600 images décodées, cadence régulière de 24 i/s.
- H.264, pixels carrés, BT.709, fichier MP4 préparé pour démarrer la lecture sans téléchargement complet.
- Décodage complet de l’image et du son sans erreur.
- **7 033 paquets AAC strictement identiques au master V49**, y compris leur contenu, leurs horodatages et les informations de début de piste.
- Revue visuelle des plans, de 36 captures réparties sur l’épisode YouTube, des 14 raccords de montage, des nouveaux cadrages TikTok et des deux changements de cadre dans les plans à deux.

La vérification visuelle détaille les fenêtres de bouche, la matière des grillz et les fermetures. Elle ne constitue pas une certification perceptive de chaque phonème. Quelques clignements prolongés ou paupières abaissées subsistent dans P04 et P06 ; la tête reste orientée vers Carla, avec un contact visuel intermittent.

## Choix du modèle et coût annoncé

L’essai V51 de MAGI-2 coûtait **10 crédits pour 4 secondes**, contre **28 crédits** pour le pilote Seedance. Il a été écarté pour sa matière dentaire trop pâle ou lumineuse. Seedance a donc été conservé pour les bases cinéma ; la synchronisation dédiée a été utilisée sur les prises où elle préservait l’apparence.

Les **24 générations et synchronisations V52** représentent **1 303,7 crédits annoncés par les devis**, essais écartés compris. Ce total ne comprend pas les essais V51 précédents. Le détail figure dans `../generation_register_v52.json`. Aucun nouvel abonnement n’a été acheté.

## Sources et reproduction

L’archive historique, les références, les pistes audio, les classeurs et le contrôle Three.js sont conservés dans [le dépôt ANGLE MORT](https://github.com/smokersklubs-dot/angle-mort). La V52 ajoute les prises de travail, les sources retenues, les scripts de montage et de recalage, l’EDL, les rapports et les exports.

- Prises retenues : `../selection_v52.json`
- Découpage : `../episode_v52_edl.json`
- Assemblage : `../scripts/build_episode_v52.py`
- Recalage des images HD : `../scripts/remap_selected_v52.py`
- Contrôle des exports : `../qa_exports/ROOT_VISUAL_REVIEW_V52.json`

La sauvegarde historique de référence a été vérifiée sur **1 034 entrées**, sans élément manquant ni écart de contenu : [rapport d’archive](https://github.com/smokersklubs-dot/angle-mort/blob/main/production/manifests/archive_2026-11-30/verification.json).
