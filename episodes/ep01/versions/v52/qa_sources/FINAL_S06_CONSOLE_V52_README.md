# S06 terminé — console utilitaire et écran original

## Livrable

`FINAL_S06_CONSOLE_V52.mp4` : vidéo muette de 10,000 s, 1280 × 720, 24 i/s, 240 images, H.264/yuv420p, faststart. Aucune piste audio ; le montage final doit conserver le mix V49 à son emplacement d’origine.

Source exacte : `ANGLE_MORT_EP01_YOUTUBE_16x9_V49.mp4`, images n1753 à n1992 incluses, [73,0416667 ; 83,0416667). La première image extraite est strictement identique en RGB au photogramme source précédemment contrôlé, écart maximum 0 : pas de décalage caché d’une image.

## Fabrication

Plaque fixe : `S06_CONSOLE_UTILITAIRE_V52_PLATE.png`, issue de l’édition imagegen déjà réalisée et conservée sans nouvelle génération. La plaque est mise au format 1280 × 720. Son téléphone, son support, sa console, sa jambe et son câble restent fixes.

Les 240 écrans proviennent des 240 images source correspondantes. Les bords du téléphone source ont été suivis par transformation affine à six paramètres ; l’intérieur de l’écran est reprojeté par homographie dans le téléphone fixe. Le masque arrondi avec transition intérieure de 2 pixels reste dans la vitre. Les pixels sont interpolés pour cette reprojection, donc le résultat n’est pas une copie bit à bit de l’image source. Aucun texte ni élément d’interface n’a été créé.

Le contrôle rapproché du premier rendu a détecté une atténuation de la fine barre gestuelle inférieure. La limite basse du masque a été étendue et le rendu corrigé conserve cette barre. Le fichier livré est cette version corrigée.

## Chronologie conservée

- Image de sortie n0 = source n1753, 73,0416667 s.
- Début de l’apparition du bandeau : sortie n20, +0,8333333 s = source n1773, 73,875 s.
- Dernière trace très faible : sortie n81, +3,375 s = source n1834, 76,4166667 s.
- Retour au niveau de fond sans bandeau : sortie n82, +3,4166667 s = source n1835, 76,4583333 s.
- Dernière image : sortie n239 = source n1992, 83,000 s.

Le relevé initial sur une région non stabilisée avait situé la fin trois images trop tôt ; la vidéo reprend directement la vraie chronologie source et n’a subi aucun recalage.

## Vérifications

Décodage complet des 240 images, contrôle du nombre d’images, cadence, durée, format, absence d’audio et ordre des atomes faststart. Inspection visuelle des images décodées n0, 19, 20, 26, 48, 68, 79, 81, 82, 239 : aucun bord rectangulaire parasite, débordement de la vitre ou double contour extérieur du téléphone identifié. Reflets bleus de l’écran source conservés. La caméra fixe est intentionnelle.

## Reproduction et preuves

- Reproduire : `python angle_mort/qa_v52/build_s06_composite.py` depuis la racine du workspace. Les chemins sont résolus relativement au script. Dépendances : Python, numpy, scipy, Pillow, ffmpeg et ffprobe.
- `S06_SCREEN_TRACKING.json` conserve les transformations par image. Le script les réutilise ; supprimer ce fichier permet de recalculer le suivi à partir des mêmes sources.
- `FINAL_S06_CONSOLE_V52_PROVENANCE.json` : SHA-256 des sources et du livrable, méthode et caractéristiques.
- `FINAL_S06_CONSOLE_V52_PROBE.json` : métadonnées techniques.
- `FINAL_S06_VISUAL_QA.json`, `S06_FRAME_INDEX_CHECK.json`, `S06_NOTIFICATION_CONTRAST_CHECK.json` : contrôles.
- `FINAL_S06_TIMING_BORDER_QA.jpg` : bords de vitre et chronologie, extraits du MP4 livré.
- `FINAL_S06_AVANT_APRES_QA.jpg` : avant/après source et MP4 livré.
- `S06_ORIGINAL_FIRST_FRAME.png` et `S06_PLATE_1280_REFERENCE.png` : images de référence conservées.

Aucun nouvel appel de génération ni modification des fichiers source pour ce montage.
