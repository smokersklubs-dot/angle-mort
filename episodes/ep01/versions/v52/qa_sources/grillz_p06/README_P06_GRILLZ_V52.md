# P06 — prototype local de teinte des dents visibles

## Verdict

**Prototype rejeté comme correction finale des grillz.** La sélection est contenue dans la petite plage de dents supérieures. Elle réchauffe les pixels existants, mais le résultat reste une tache douce jaune/olive, mate, en agrandissement. La matière métallique et les séparations dentaires du pilote V51 ne reviennent pas. Aucune rangée inférieure ne peut être confirmée. Ne pas propager cette recette à P04 sur la base de cet essai.

La différence est discrète au plein cadre 720p ; aucune nouvelle dent, nouvelle forme ou bande rigide n’a été dessinée. Le masque ne déborde pas visiblement sur les lèvres dans les images examinées. Cette réussite technique du masque ne suffit pas à valider le résultat artistique demandé.

## Livrable et vérification

`P06_GRILLZ_V52.mp4` : 4,000 s, 96 images à 24 i/s, 1280×720, H.264/yuv420p, BT.709 explicite, AAC stéréo, faststart. Décodage de toutes les images et des deux flux sans erreur. L’audio du clip source a été réduit à quatre secondes et réencodé sans filtre ; il n’a pas fait l’objet d’une écoute perceptive ici. Pour l’épisode, conserver le mix approuvé V49.

Le composite brut reste strictement identique à la source hors masque et pour toutes les images non retouchées. Le réencodage H.264 produit les écarts de compression normaux sur tout le cadre.

## Chronologie et masque

Fenêtre de voix indiquée par la production : +0,745 à +2,155 s. Retouche effective sur les seules images 18–26 et 48–51 : +0,750 à +1,083 s et +2,000 à +2,125 s. Zéro retouche avant/après cette fenêtre et lorsque les dents ne sont pas exposées. Au plus 80 pixels affectés par image, 611 pixels cumulés dans le temps. La variation maximale de luminance avant encodage est de 0,432 sur 255, due à l’arrondi entier.

Deux enveloppes intraorales sont croisées avec des seuils progressifs de luminance et de saturation. Aucun remplissage, dessin de séparation, accentuation, déplacement ou reconstruction de dents n’est appliqué. Le signal de luminance et l’occlusion source sont conservés.

## Preuves et reproduction

- `P06_GRILLZ_ENCODED_COMPARISON.jpg` : source et photogrammes du MP4 final, agrandissement uniforme par voisin le plus proche.
- `P06_GRILLZ_BEFORE_AFTER_MASK.png` : source, composite brut et masque, dont images au repos.
- `P06_GRILLZ_ENCODED_FULL_n20.png` : plein cadre du MP4 à +0,833 s.
- `P06_GRILLZ_MASK_TIMING_STATS.json` : statistiques image par image, paramètres, chemins et SHA256.
- `P06_GRILLZ_QA.json` et `P06_GRILLZ_PROBE.json` : contrôles et limites.
- `build_p06_grillz.py` : composite déterministe et encodage.

Un seul choix de retouche artistique a été produit. Aucun appel de génération, ajout de détail dentaire ou modification externe.
