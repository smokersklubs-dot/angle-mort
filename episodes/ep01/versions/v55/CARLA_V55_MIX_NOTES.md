# Carla — reprise voix V55

## Résultat

La voix **CARLA STUDIO — ANGLE MORT**, clone HeyGen `980776d39aa34c288620ff31e298a333`, remplace effectivement les cinq interventions de Carla dans les deux exports E1 de travail. Le choix de voix est celui du projet. Les prises restent à écouter et à valider.

**Les images sont celles de V52. La synchronisation labiale n’a pas été refaite. Ces fichiers ne sont pas un épisode final validé.** La cadence nouvelle est plus courte ; les débuts de réplique ont été conservés et les fins laissent du silence, sans étirer la voix.

## Médias

- `outputs/CARLA_STUDIO_V55_TAKE01.wav` : résultat complet, 8,820646 s, WAV 48 kHz mono. Le contenu PCM est identique aux octets reçus.
- `outputs/CARLA_STUDIO_V55_L01.wav` à `L05.wav` : cinq répliques découpées avec 80 ms avant et 120 ms après les mots horodatés.
- `outputs/CARLA_STUDIO_V55_PISTE_ALIGNEE.wav` : piste Carla seule, alignée sur 150 s, 48 kHz stéréo, PCM 24 bits.
- `outputs/ANGLE_MORT_EP01_MIX_V55_VOIX_TRAVAIL.wav` : mix complet de travail, 150 s.
- `outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V55_VOIX_TRAVAIL.mp4` : 1280 × 720, 150 s, 24 i/s.
- `outputs/ANGLE_MORT_EP01_TIKTOK_9x16_V55_VOIX_TRAVAIL.mp4` : 1080 × 1920, 150 s, 24 i/s.
- `outputs/ANGLE_MORT_CARLA_AVANT_APRES_V55.mp4` : comparaison de 9,75 s, ancienne voix puis nouvelle voix, avec statut des lèvres affiché.

## Découpage et calage

| Prise | Plan | Texte | Parole nouvelle dans E1 |
|---|---|---|---|
| L01 | P01 | Non. Derrière l’épicerie, c’est bloqué. | 106,168690–108,301690 s |
| L02 | P03 | Faut voir. | 113,352500–113,736500 s |
| L03 | P05 | Tu vois le barrage ? Ils nous attendent au tournant. | 122,511080–124,431080 s |
| L04 | P07 | De réfléchir avant de foncer. | 129,979600–131,345600 s |
| L05 | P08 | Il sait déjà. | 139,463000–140,145000 s |

Les bornes ci-dessus proviennent des timestamps fournisseur et du calage dans le conducteur. Ce ne sont pas des mesures d’une transcription indépendante. `carla_audio_timeline_v55.json` fournit aussi chaque mot, les poignées, les chemins, les empreintes et les gains pour le studio.

## Ancienne voix et ambiances

La piste A6 contient des traces fortement corrélées à l’ancienne Carla sur L01 à L04, même à faible niveau. Son contenu sur L05 ne permet pas de certifier un fond sans voix. **A4 et A6 sont donc exclues dans les cinq fenêtres de dialogue.** Le mix V52 est entièrement remplacé dans ces fenêtres par A5 et la nouvelle voix. Les petits fondus se font en dehors des fenêtres de parole.

A5 est l’ambiance reconstituée historique. Son niveau est raccordé au mix V52 dans des zones sans parole, avant et après chaque intervention. Les bruitages d’origine ne sont pas garantis à l’identique dans ces cinq fenêtres, surtout L05 : cette limite reste à contrôler à l’écoute. Hors des fenêtres de remplacement, le mix avant compression est strictement identique au PCM décodé de V52. Aucune fenêtre ne chevauche la piste Marvin.

Les deux MP4 gardent les flux H.264 de V52 sans réencodage. La piste audio a été réencodée en AAC 48 kHz stéréo ; elle est identique entre les exports horizontal et vertical.

## Format PCM et contrôles

Le fichier fournisseur contient 846 782 octets, sans en-tête : 423 391 échantillons signés 16 bits little-endian. À 48 kHz mono, sa durée est 8,820646 s, soit un écart inférieur à un échantillon avec les 8,820635 s annoncées. Une interprétation float32 produit des valeurs non finies ; 24 kHz doublerait la durée et contredirait les timestamps. L’encapsulation WAV ne change aucun échantillon.

La source comporte 11 échantillons aux bornes de saturation (0,0026 %). Ils sont conservés dans le fichier brut et le TAKE01, sans traitement de déclip. Le mix utilise uniquement un gain, de courts fondus dans les poignées et le positionnement temporel. Aucune modification de vitesse ou de hauteur, aucune nouvelle génération.

Contrôles effectués : décodage intégral sans erreur des deux exports et du comparatif ; 3 600 images dans chaque épisode ; durée 150 s ; égalité des empreintes vidéo avec V52 ; égalité des flux AAC des deux formats ; mesure du mix exporté à **−16,43 LUFS intégrés**, **−1,27 dBTP**, plage **8,1 LU**. Aucune normalisation globale n’a été appliquée.

Ces contrôles sont techniques. Aucune écoute humaine ou reconnaissance vocale indépendante n’a été déclarée. La diction, le timbre perçu, le raccord d’ambiance et la synchronisation labiale restent à valider.

## Reproduction

Depuis la racine du dépôt :

```bash
python episodes/ep01/versions/v55/scripts/build_carla_voice_v55.py
python episodes/ep01/versions/v55/scripts/build_carla_comparison_v55.py
```

Le premier script réutilise le PCM existant et ne lance aucun appel de synthèse. Si ce PCM manque, il télécharge uniquement le résultat référencé par `carla_synthesis.json`. Le nom du modèle fourni par HeyGen n’étant pas exposé, il reste inconnu dans les rapports.

Provenance et contrôle : `carla_synthesis.json`, `carla_audio_provenance_v55.json`, `carla_audio_qa_v55.json`, `carla_comparison_qa_v55.json`.
