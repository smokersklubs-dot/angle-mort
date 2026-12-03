# ANGLE MORT — Épisode 2, premier plan P02_S01 — V56

Première prise cinéma produite le 3 décembre 2026. **Statut : reçue, à reprendre artistiquement, non sélectionnée.** Le scénario V55 est conservé. Cette livraison commence l’épisode 2 ; elle ne constitue ni un épisode terminé ni une validation des reprises de l’épisode 1.

## Voir et écouter

- [Plan de revue avec les voix et l’ambiance — 8 s, 16:9, 1080p](outputs/ANGLE_MORT_EP02_P02_S01_V56_REVIEW_16x9.mp4)
- [Guide vocal exact, sans ambiance](audio/guide.wav)
- [Mix de revue, WAV 48 kHz stéréo](audio/review_mix.wav)
- [Raccord de départ : dernier cadre E1 V55](references/continuity_e01_149917.jpg)
- [Planche de contrôle](qa/first_take_contact_sheet.jpg)
- [Bouche Marvin pendant sa réplique](qa/marvin_early.jpg)
- [Fermeture de bouche Marvin](qa/marvin_late.jpg)
- [Revue indépendante détaillée](qa/visual_review_agent.md)

Le fichier de revue comporte 192 images à 24 i/s et un son AAC stéréo à 48 kHz. La source MAGI-2 comporte 202 images à 25 i/s et dure 8,08 s. Le rendu conserve le temps réel, convertit la cadence et retient les huit premières secondes ; aucune vitesse ou hauteur vocale n’a été modifiée. Les originaux restent dans `raw/` et `audio/`.

## Contenu conservé du conducteur

P02_S01 ouvre l’épisode 2 de 0 à 8 s, soit 150 à 158 s dans le conducteur de la saison. Caméra `ti_marche_A`, plan à deux fixe, intention 35 mm. Marvin reste à gauche, Carla à droite devant l’épicerie. Carla amorce le départ et Marvin la suit.

| Personnage | Réplique exacte | Voix utilisée | Parole estimée dans le guide |
|---|---|---|---|
| Marvin | « On va pas régler ça sur le trottoir. » | ANGLE MORT — Marvin Le M (Voix), clone HeyGen existant | 1,000–2,451 s |
| Carla | « Alors viens. On parlera dans la voiture. » | CARLA STUDIO — ANGLE MORT, clone HeyGen demandé | 4,250–6,298 s |

Les fenêtres de parole proviennent des horodatages du fournisseur et restent approximatives pour la phonétique. Les positions des fichiers sont exactes à l’échantillon : Marvin commence à 0,744 s, Carla à 3,951 s, silences internes inclus. Le [rapport audio](audio/audio_assembly.json) conserve les mots, les positions et les empreintes. Une [transcription indépendante](audio/independent_transcription.json) retrouve les deux textes ; elle ne remplace pas l’écoute artistique ni un contrôle phonème par phonème.

## Ce qui a été réellement produit

Une seule génération MAGI-2 a été soumise, avec trois références visuelles et le guide vocal. Le catalogue et le devis du compte ont été vérifiés : 20 crédits pour cette prise 8 s / 1080p, contre 128 crédits pour le devis comparatif Seedance 2.5 sans références. Ce prix n’établit pas une équivalence de qualité. [Demande, paramètres, job, coûts et résultat](generation.json) ; [comparaison de prix](model_cost_comparison.json).

La référence principale est le dernier cadre du film E1 V55. Les références MASTER de Carla et de Marvin avec grillz complètent l’identité. Le portrait dentaire représente un sourire et une autre lumière : le prompt demande explicitement de ne pas reprendre cette pose ni ce décor. La surexposition des dents constatée reste un écart de cette prise, pas une modification voulue du personnage.

Le montage utilise les nouvelles prises des deux clones exacts. L’ambiance est un extrait 142–150 s de la piste historique A5 reconstituée, atténué et documenté ; les anciennes pistes Carla A4/A6 ne sont pas utilisées. La voix reçoit un gain de −2 dB sans étirement. [Construction, mesures et limites du mix](audio/review_mix_qa.json).

Le rendu 16:9 est passé par la file de travaux du studio, sur une copie de revue isolée à révision figée. [Provenance du rendu](qa/render_provenance.json). Le décodage complet, les dimensions, la durée, la cadence et la présence du son ont été vérifiés. L’écoute artistique reste à faire.

## Décision de contrôle

**La prise est disponible pour revue, mais n’est pas retenue pour le montage de la saison.**

Le raccord d’ensemble fonctionne : places, vêtements, coiffures, bijoux et décor sont cohérents. Les lèvres de Marvin bougent et se ferment au repos, notamment après sa phrase. Deux rangées dentaires séparées et un écart variable sont visibles ; ce n’est plus l’apparence d’une barre unique exposée en permanence. Cette observation ne démontre pas un parentage anatomique 3D.

La zone prioritaire à reprendre est **1,48–1,72 s** : dents trop régulières et lumineuses, exposition trop large, bouche trop étirée. Les yeux sont également fermés ou très plissés sur plusieurs images autour de 1,12–1,72 s. Le calage fin et le raccord de l’utilitaire révélé en fin de plan restent à examiner avec le plan suivant. Voir les observations exactes dans la revue indépendante.

La prochaine reprise doit conserver le texte, les voix, le décor, les vêtements et les positions, en réduisant l’ouverture souriante, la luminosité dentaire et les yeux plissés. Garder les grillz présents et la fermeture complète des lèvres. Aucun autre plan E2 ni deuxième essai payant n’a été lancé dans cette livraison.

## Studio local

La [copie studio V56](../../../../projects/studio-v56/README.md) importe les médias réels, la prise reçue et une mission de revue. Les WAV individuels sont des assets d’audition ; le guide complet fournit le calage de la prise. La copie conserve les textes, les fenêtres éditoriales et la maquette V55, sans sélection automatique ni ajout de la prise à la timeline de la saison.

Les versions sources restent disponibles. Les scripts, paramètres, empreintes et rapports rendent cette prise traçable et reprenable par Claude ou Codex.
