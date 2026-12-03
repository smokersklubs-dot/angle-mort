# P02_S01 — prises et guide vocal V56

Les deux répliques V55 ont été produites avec les clones HeyGen existants : **Marvin Le M** (`8f9fffa8f8a540efa3709e1a610f4eb8`) et **CARLA STUDIO — ANGLE MORT** (`980776d39aa34c288620ff31e298a333`). Les requêtes, résultats et horodatages du fournisseur figurent dans les deux fichiers `*_tts_provenance.json`.

| Personnage | Texte exact | Début du fichier dans le guide | Parole selon les horodatages du fournisseur |
|---|---|---:|---:|
| Marvin | On va pas régler ça sur le trottoir. | 0,744 s | 1,000–2,451 s |
| Carla | Alors viens. On parlera dans la voiture. | 3,951 s | 4,250–6,298 s |

`guide.wav` dure exactement **8,000 s** : **384 000 échantillons, mono, 48 kHz, PCM signé 16 bits**. Le montage conserve tous les échantillons originaux, sans modifier la hauteur, la vitesse, le niveau ni les respirations. Du silence numérique complète les intervalles ; aucune ambiance n’est ajoutée. Les fenêtres du conducteur V55 étaient estimatives : les prises n’ont pas été étirées pour les remplir.

Les fichiers `*_original.pcm` conservent les téléchargements exacts ; les fichiers `*_original.wav` ajoutent seulement un en-tête WAV au même PCM. `audio_assembly.json` contient les empreintes, niveaux, positions en échantillons et tous les mots/caractères décalés vers le temps du plan. Ces horodatages proviennent du fournisseur ; ils ne constituent pas une mesure indépendante des phonèmes.

## Reproduction

Depuis la racine du dépôt :

```bash
python episodes/ep02/versions/v56/audio/build_audio_guide.py
```

Le script réutilise les originaux locaux ou télécharge les mêmes prises existantes si elles manquent. Il ne demande aucune génération vocale. Il vérifie leurs empreintes avant de reconstruire les WAV.

SHA-256 attendu de `guide.wav` :

```text
8bf3c2b23358ad394b8707fe45b7f831f263c2f564d9be34ff0a5d09bbf2bce6
```

## Contrôle effectué

Le PCM reçu correspond au format demandé. Les durées calculées à partir des octets diffèrent des durées du fournisseur de moins d’un échantillon. Le guide a été relu avec le module WAV et décodé par FFmpeg sans erreur. Les échantillons des deux prises sont identiques dans les originaux, leurs WAV et le guide ; ils ne se chevauchent pas.

La prise Marvin culmine à −1,38 dBFS. **La prise Carla contient dix échantillons à +32767, la pleine échelle positive du PCM 16 bits** ; ces mêmes échantillons sont conservés dans le guide. Cela nécessite une écoute pour évaluer un éventuel écrêtage audible. L’assemblage n’ajoute pas d’écrêtage : il conserve les échantillons sources et ne superpose pas les voix. Aucun gain correctif ni nouvelle synthèse n’a été appliqué.

**L’écoute artistique, la prononciation et la synchronisation à l’image restent à examiner.** L’identité du clone est documentée ; cela ne vaut pas validation artistique de ces nouvelles prises. Une éventuelle conversion MP3 destinée au fournisseur vidéo est une référence de génération distincte : le montage final doit conserver ce WAV sans perte.

## Mix stéréo pour la revue cinéma

`review_mix.wav` contient le guide à **−2 dB**, centré, et un extrait de l’**ambiance A5 reconstituée historique**. Le guide original reste inchangé. Le mix dure **8,000 s**, en **48 kHz stéréo PCM 24 bits**.

L’extrait `ambience_A5_142_150.wav` provient des secondes **142–150** de `episodes/ep01/source_v47/MONTAGE/AUDIO/05_AMBIANCE_RECONSTITUEE.wav`, au commit `9cdcfb56656d6d5d37755f73f0c0d10284620575`. Son PCM flottant est conservé à l’identique. La source entière a été vérifiée contre l’empreinte historique V55. Les pistes de l’ancienne Carla et du son résiduel ne sont pas utilisées. La dernière plage de dialogue historique se termine avant cet extrait.

Le niveau de l’ambiance est abaissé de **4,388 dB**, pour viser **−38 dBFS RMS** avant les fondus de bord de 30 ms et 50 ms. Le mix est mesuré à **−13,10 LUFS intégrés**, **−1,75 dBTP**, avec une plage de **3,6 LU**. Il s’agit d’un court extrait de revue : aucune normalisation de programme n’a été appliquée. Il n’y a ni compression, ni limiteur, ni étirement temporel, ni modification de hauteur.

La transcription indépendante du guide vocal retrouve les deux textes attendus (`independent_transcription.json`). Sur l’ambiance seule, un premier décodage ASR sans filtre retourne une formule générique de crédit de sous-titres avec une probabilité élevée d’absence de parole ; ce résultat est conservé comme **non fiable**, et non présenté comme une parole réellement entendue. Le contrôle complémentaire Silero VAD détecte **0,0 s de parole** et ne retourne aucune transcription. La provenance dédiée A5 et les plages historiques soutiennent l’emploi de cette ambiance ; **l’écoute et l’absence totale de résidu vocal ne sont pas certifiées**. Les deux résultats figurent dans `ambience_independent_transcription.json`.

Reconstruction du mix à partir des fichiers versionnés :

```bash
python episodes/ep02/versions/v56/audio/build_review_mix.py
```

`review_mix_qa.json` enregistre les gains, les mesures, le hash source, le hash de l’extrait, le hash du guide conservé et le contrôle de quantification PCM 24 bits.

SHA-256 de `review_mix.wav` :

```text
8b011fa4cd880cfd1836193bff6144da3d8e50a2e2890875c04b98c85608d933
```
