# V58 — P02_S02 — prise 01, 16 décembre 2026

**REÇUE — REVUE PARTIELLE AVEC DYLAN — NON SÉLECTIONNÉE.** Aucun remplacement V57, aucune intégration Studio Local, aucun ajout au montage de la saison. Le raccord de Marvin et la voix Carla restent à finir.

## Livrables réels

- [Vidéo brute MAGI-2](raw/P02_S02_MAGI2_RAW_V58.mp4) : 1920×1080, 25 i/s, 202 images, 8,08 s, sans son. Job `a9eb3640-e446-46ab-abd3-296453ec2367` confirmé terminé.
- [Revue sonore partielle](outputs/ANGLE_MORT_EP02_P02_S02_V58_REVIEW_DYLAN_ONLY.mp4) : 1920×1080, 24 i/s, 192 images, 8,000 s, H.264 + AAC stéréo 48 kHz. Assemblage FFmpeg local et décodage intégral sans erreur. Pas un rendu Studio. **Carla ne parle pas dans cette revue** (fenêtre conservée pour sa future prise).
- [Extrait voix originale de Dylan E1](audio/DYLAN_ORIGINAL_S04_43p800_45p560.wav) : 1,760 s, WAV float32 48 kHz stéréo sans altération de timbre, extrait exact [43,800 ; 45,560) de la piste historique `episodes/ep01/source_v47/MONTAGE/AUDIO/01_DYLAN.wav` (150 s, SHA-256 `2e1f53961f80923b9cb8960b722d759f7f0a39dab8a632662660337cb5bfa80b`, blob vérifié `8ed46cbec35389805641cec02edd7e6c46ff6b9e`). La source originale est déjà conservée, ne pas la dupliquer.
- [Nouvelle réplique Dylan, fichier original fournisseur](audio/DYLAN_P02_S02_PROVIDER_ORIGINAL.mp3) : MP3 mono 44,1 kHz, 2,194 s. Job `c51baeaf-9966-47f0-aede-0d76ceefd801` terminé. Prompt exact : « Je passe derrière ? Je suis bien, là. »
- [Guide Dylan uniquement](audio/guide_dylan_only.wav) et [mix revue partiel](audio/review_mix_DYLAN_ONLY.wav).

## Provenance vocale vérifiée

Bible V48 `V47_07_VOIX_MASTER!A5:H5`, SHA-256 du classeur vérifiée `aa821ccb150212090796840a67e730feb6e22de01b62e8854c9f0dafb5dffa20` : Dylan PERS-003, ElevenLabs / Higgsfield, voice_id `b847bc29-f184-583a-8ad9-d1f1e16d1a60`, A1, v41/DYLAN_RAW.mp3. Le statut historique est « Voix utilisée, comparaison timbre à valider ». Génération réussie avec le même ID, moteur ElevenLabs, modèle text2speech_v2 et type preset ; aucun reclonage. L'équivalence perceptive du timbre et la fidélité phonétique n'ont pas été certifiées à l'écoute dans cet environnement.

Carla : clone HeyGen CARLA STUDIO — ANGLE MORT (ID déjà approuvé). La demande exacte « Oui. Laisse-moi devant, je vais lui montrer par où. » a été refusée par HeyGen (402, quota de parole mensuel épuisé, non réessayable). Pas de remplacement avec une voix différente, pas de nouveau clone et pas d'achat. Attendre la disponibilité du clone sur son quota.

## Montage audio provisoire

Offset Dylan 32928 échantillons, 0,686 s, à 48 kHz. Le premier signal non silencieux au seuil -40 dBFS apparaît à environ 0,106 s dans la source, donc proche de 0,792 s dans la revue. Aucun time stretch ni pitch shift. Gain dialogue -2 dB et ambiance historique V56 `../v56/audio/ambience_A5_142_150.wav` atténuée -4,388 dB, fades de 30/50 ms aux extrémités, mix stéréo PCM24 48 kHz, crête mesurée -3,1 dBFS. Source ambiance vérifiée SHA-256 `c0e1ea793c6004d567db363726a043fc3fbd252d020a64ab9ef057a29d2d2f12`, contrôles automatiques historiques compatibles avec absence de parole intelligible, écoute non certifiée. La fenêtre Carla 3,67–7,17 s contient uniquement l'ambiance.

## QA visuelle (échantillons vidéo 0–8 s)

- 0–3 s : décor, costumes, sandales de Dylan et position caméra cohérents avec l'image V58 ; Carla et Marvin s'approchent, Dylan est à la poignée avant droite et regarde Carla.
- 4–6 s : Dylan libère la place et se déplace vers l'arrière droit, Carla rejoint la poignée avant droite. Aucun changement de véhicule constaté.
- 7–8 s : Carla ouvre la portière, Dylan se dirige vers l'arrière droit, mais Marvin termine à proximité de la même façade du véhicule et n'a pas clairement rejoint son côté arrière gauche. Qualifier/corriger le raccord de Marvin avant P02_S03. Les places finales ne sont pas certifiées.
- Lip-sync de Dylan non certifié : la vidéo a été générée sans guide audio, la réplique a été ajoutée ensuite. Pas de validation artistique définitive.

## Budget

20 crédits Higgsfield pour la vidéo, 0,15 pour la voix Dylan, tous deux expressément approuvés. Solde observé 909,04 crédits (contre 929,19). HeyGen Carla refusé, pas de nouvelle génération, pas d'achat de quota.
