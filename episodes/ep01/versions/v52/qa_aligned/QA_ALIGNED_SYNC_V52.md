# Contrôle des cinq plans ALIGNED + Sync V52

## Décision

**P03 est effectivement réparé sur le placement temporel de la bouche.** Les cinq plans sont améliorés par rapport aux prises antérieures. Le défaut artistique encore concret dans ce lot est la dentition blanche/crème de Marvin dans P01. P07 conserve une préparation et une fermeture de bouche plus larges que la fenêtre audio ; ce petit écart reste à apprécier en lecture avec la voix.

| Plan | Voix approuvée, temps locaux | Articulation observée et retour au repos | Conclusion |
|---|---|---|---|
| P01 Marvin | 3,582–6,585 s | ~3,583–6,583 s ; repos ~6,667 s | Placement amélioré. Dents très pâles, grillz non validés. |
| P01 Carla | 8,169–11,141 s | ~8,167–11,250 s ; repos ~11,333 s | Échange des tours de parole respecté. |
| P03 Carla | 0,728–1,422 s | ~0,750–1,500 s ; repos ~1,583 s | Ancienne parole tardive éliminée. |
| P05 Carla | 1,136–3,706 s | ~1,000–3,667 s ; repos ~3,750 s | Enveloppe rapprochée, pas de réplique fantôme après. |
| P07 Carla | 0,771–2,873 s | Première séparation 0,542 s ; fermeture 3,083–3,125 s | Préparation ~0,19–0,23 s avant ; fermeture ~0,21–0,25 s après. |
| P08 Carla | 2,713–3,956 s | ~2,583–3,917 s ; repos ~4,000–4,083 s | Réplique ramenée sur sa fenêtre puis longue écoute silencieuse. |

## Raccords et identités

Les visages restent reconnaissables et cohérents avec les cadres cinéma de référence examinés. Cette observation n’est pas une nouvelle certification MASTER indépendante. Les vêtements et accessoires sont conservés. Marvin reste à gauche, Carla à droite ; les contrechamps C gardent Marvin au premier plan gauche et Carla tournée vers lui. Aucun franchissement d’axe, coupe interne ou déplacement de caméra évident n’a été observé dans les contacts.

Marvin écoute bouche fermée pendant les réponses de Carla dans P01 et P08. Les longues queues silencieuses ne montrent pas de second épisode d’articulation dans les prélèvements examinés.

## Défaut restant P01

À 4,167–4,417 s notamment, les dents de Marvin sont franchement blanches/crème. La bouche est mobile, sans bloc doré figé, mais les grillz dorés demandés ne sont pas lisibles. Le contrôle de leur rangée inférieure et de son lien à la mâchoire n’est pas possible à ce niveau de détail. Ne pas confondre disparition du bloc fixe et réussite des grillz.

## Méthode et limites

Contacts de bouche à 12 i/s, détails de limites P07 à 24 i/s, cadres entiers à 1 i/s, longue queue P08 à 2 i/s sur les deux visages. Les timings sont donc approximatifs à un prélèvement près. Tous les clips ont été parcourus par le décodeur sans erreur après téléchargement complet ; ils sont à 24 i/s, avec respectivement 312, 120, 144, 192 et 336 images.

Aucune écoute audio perceptive ni certification phonétique n’a été effectuée. La vérification porte sur les fenêtres de parole, les silences et l’image réelle ; le remplacement du son généré par le mix V49 est géré au montage final.

Les preuves sont les contacts `P01_*`, `P03_*`, `P05_*`, `P07_*`, `P08_*` dans ce dossier, notamment `P03_C_12fps_1.jpg`, `P07_BOUNDARY_24fps.jpg`, `P08_END_MOUTH_DETAIL.jpg` et `P08_SILENT_TAIL_BOTH_2fps.jpg`. Les constats structurés sont dans `QA_ALIGNED_SYNC_V52.json`.

## Origine du défaut P01

Comparaison du brut Seedance, du REMAP et du résultat Sync sur les phases équivalentes : les dents sont déjà pâles/crème dans le brut (par exemple ~3,593 s, 4,030 s et 5,485 s). Sync change certaines formes d’ouverture, mais n’est pas l’origine unique de l’absence d’or. Preuve : `P01_RAW_REMAP_SYNC_DENTAL_COMPARE.jpg`.
