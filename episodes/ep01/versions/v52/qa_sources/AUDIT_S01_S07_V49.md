# Audit indépendant S01–S07 de V49

Source : `sources/ANGLE_MORT_EP01_YOUTUBE_16x9_V49.mp4`, 24 i/s. Audit limité à 0–98 s. Les timecodes ci-dessous sont ceux de l’épisode, non ceux des extraits.

## Reprises nécessaires

| Priorité | Plan / fenêtre | Défaut réellement observé | Correction ciblée |
|---|---|---|---|
| 1 | S04 Dylan, parole prévue 43,8–45,56 s | La bouche garde une moue presque uniforme, lèvres faiblement séparées. Le contrôle de chaque image entre 44,000 et 44,958 s confirme l’absence de modulation labiale nette pendant une partie active du dialogue. | Produire une articulation courte avec la voix originale, repos avant/après. Le gros plan existant à 41,000 s est une base utile : visage plus lisible et moins d’éléments du mauvais habitacle. |
| 1 | S05 Ji, parole prévue 61,3–64,1877 s | Ouverture prolongée vers 61–62,9 s, puis lèvres presque jointes et immobiles vers 63 s. Chaque image 63,000–63,958 s garde quasiment la même forme alors que le mix contient encore de fortes salves jusqu’à environ 64,15 s. Bouche déjà entrouverte 59,5–60,8 s. | Refaire l’articulation sur toute la phrase originale, surtout sa seconde partie. Prévoir un retour au repos et conserver le profil conducteur, les lunettes et la barbe. |
| 2 | Raccord S03 → S04/S05 → S06 | À 38,500 s : utilitaire à banquette, baie verticale et intérieur simple. À 44,500 s : siège/coque et portière modernes, éclairage décoratif bleu. À 57,000 s : volant/tableau de bord modernes. À 75,000 s : retour à la console utilitaire. Le classeur décrit le même INT UTILITAIRE pour S03–S06. | Stabiliser le véhicule dans les reprises des plans de Dylan/Ji. Utiliser le gros plan Dylan existant et des cadres serrés sur les visages ; garder une référence explicite de l’habitacle S03/S06 pour éviter une nouvelle voiture. |

## Sources à préserver

- S01/S02 (0–26 s) : station et file de véhicules restent exploitables dans le contrôle d’ensemble. Aucun défaut bloquant nouveau identifié dans cet audit.
- S03 (26–39 s) : garder la jauge et le contrechamp utilitaire comme référence de décor et de placement. Mouvement faible sur la jauge et autour de 31–34 s, cohérent avec le point déjà signalé dans le classeur ; ce seul constat ne justifie pas une reprise.
- S06 (73–83 s) : insert téléphone exploitable comme raccord de console, sans blanc détecté. L’audit ne certifie pas perceptivement la vibration sonore.
- S07 (83–98 s) : arrivée épicerie et présentation de Carla exploitables ; aucun nouveau défaut bloquant identifié dans le survol image.

## Vérifications et limites

- Survol 0–98 s par images espacées de 2 s, puis Dylan/Ji à 8 i/s avant/pendant/après dialogue, puis contrôle à 24 i/s de 44–45 s et 63–64 s.
- `blackdetect` et même analyse sur image inversée : aucun segment noir ou blanc quasi intégral ≥ 0,08 s détecté dans 0–98 s (seuil 98 % des pixels / 5 % luminance).
- `freezedetect` au seuil −50 dB et durée ≥ 0,5 s : faible variation principalement 26,29–29,63 s et 31,46–34 s, sur jauge/contrechamp. Aucun gel global signalé dans les répliques Dylan/Ji. Une faible variation n’est pas une preuve d’image strictement figée.
- Audio extrait du mix original. Les fenêtres Dylan/Ji viennent de `V47_02_DIALOGUES`, qui précise qu’il s’agit des durées des fichiers, pas d’une mesure phonème par phonème.
- L’interface de ce sous-agent ne permet pas l’écoute perceptive. Les salves audio sont mesurées ; aucune validation des mots/phonèmes ou du timbre n’est revendiquée.
- Mesure stéréo à 192 kHz : maximum approximatif −1,38 dBFS pour les deux répliques et aucun échantillon > 1. Le signalement préliminaire > 0 dBFS était un artefact de downmix mono et a été retiré. Aucun défaut de saturation des canaux originaux n’est conclu.
- Identités jugées en continuité des images source, sans certification d’une comparaison MASTER exhaustive.

## Preuves locales

- `dylan_24fps_contact.jpg` : chaque image de 44–45 s.
- `ji_24fps_contact.jpg` : chaque image de 63–64 s.
- `dylan_mouth_1.jpg`, `dylan_mouth_2.jpg`, `ji_mouth_1.jpg`, `ji_mouth_2.jpg` : contexte 8 i/s, timecodes approximatifs d’échantillonnage.
- `interior_continuity.jpg` : comparaison exacte des cadres 38,5 / 41 / 44,5 / 57 / 75 s.
- `s04_dylan_close_41p0.png` : image source proposée comme base visuelle.
- `black_freeze_check.log`, `white_check.log`, `audio_peak_check.json`, `source_audio_levels.json` : contrôles techniques.

Aucune nouvelle génération, aucun montage vidéo ni mutation externe n’a été effectué pour cet audit.
