# ANGLE MORT — Épisode 01 — Livraison V49

Livraison du 29 novembre 2026. Montage complet S01 à S10 : 150 secondes, 3 600 images, 24 images par seconde, audio français.

## Vidéos

- YouTube : ANGLE_MORT_EP01_YOUTUBE_16x9_V49.mp4 — 1280 × 720, 16:9. Image H.264 conservée à l’identique de V48. Sous-titres français optionnels dans le MP4 et fichier SRT séparé.
  https://chatgpt.com/library?file_id=libfile_fde3_f-55a8180639cc81919bc0d51a0f51b0da_66126816b5c081919fbe393f02f5c765&account_id=personal
- TikTok : ANGLE_MORT_EP01_TIKTOK_9x16_V49.mp4 — 1080 × 1920, 9:16 plein écran. Recadrage de la source 720p en 38 segments avec suivi horizontal ; 12 sous-titres incrustés pour 11 répliques. La résolution de sortie correspond à un agrandissement du recadrage, pas à une nouvelle prise native 1080p.
  https://chatgpt.com/library?file_id=libfile_fde3_f-6cec58cf5c0c819194c222a388015434_66126816b5c081919fbe393f02f5c765&account_id=personal
- Sous-titres FR : https://chatgpt.com/library?file_id=libfile_fde3_f-89e444e5d54c8191b29f719e0593b528_66126816b5c081919fbe393f02f5c765&account_id=personal

## Contrôle effectué

Les deux vidéos comportent 150,000 secondes et 3 600 images. Leur décodage a été contrôlé sans erreur. Le flux vidéo YouTube est identique à V48. Le remux audio final conserve les deux flux vidéo sans réencodage supplémentaire.

Le même mix final AAC 48 kHz stéréo est utilisé dans les deux vidéos. Mesures : −15,98 LUFS intégrés, −1,26 dBTP, LRA 8,50 LU. Les 11 répliques et les deux fenêtres d’ambiance finale n’ont aucun décalage mesuré par rapport à V48, avec une résolution de comparaison de 0,125 ms. Aucun trou dans les horodatages audio finaux.

Le cadrage vertical a été préparé sur 114 repères source. Dix-huit images de l’export ont été examinées ; les douze sous-titres y sont entiers et lisibles. Ce contrôle est un échantillon, pas une inspection exhaustive de toutes les images.

## Points artistiques restant ouverts

La voix existante de Carla est conservée. CARLA STUDIO n’est pas intégrée : la conversion speech-to-speech HeyGen a échoué avec HTTP 402, un forfait payant étant requis via OAuth. Aucun fichier de conversion n’a été produit. Informations de forfait : https://app.heygen.com/home?surface=codex_plans&utm_source=codex

Le synchronisme des lèvres et la continuité des grillz ne sont pas certifiés par ces contrôles techniques. Les visages, les prises existantes et les dialogues sont conservés. Aucune nouvelle génération de rig, whitebox ou image n’a été réalisée pour ces exports.

La retouche antérieure Marvin D a été retrouvée mais n’a pas été intégrée : sa cadence ne respecte pas exactement les coupes du montage. La vidéo de référence reste V48.

## Fichiers techniques du dossier

- `delivery/v49_delivery_data.json` : mesures, suivi des voix, liens des vidéos, dix scènes et onze répliques.
- `work/vertical_edl.json` : 38 segments ; bornes de fin exclusives ; position x interpolée linéairement ; fenêtre 404 × 720.
- `work/captions_vertical.ass` : présentation des sous-titres verticaux, Noto Sans 54 px.
- `work/render_episode.py` : procédure de rendu avec FFmpeg, libx264 et libass. Placer le master V48 dans `sources/EP01_V48.mp4` puis lancer ce script depuis la racine du dossier. La police Noto Sans doit être disponible.
- `delivery/build_delivery_v49.mjs` : génération du suivi Excel dans le runtime artifact-tool ; accepte le JSON et le dossier de sortie en arguments.
- `qa/` : rapports du mix audio final, du recadrage et du remux.

La Bible historique V48 reste la référence : https://chatgpt.com/library?file_id=libfile_fde3_f-058bd78d620c81919a05e1957fe2e377_66126816b5c081919fbe393f02f5c765&account_id=personal
