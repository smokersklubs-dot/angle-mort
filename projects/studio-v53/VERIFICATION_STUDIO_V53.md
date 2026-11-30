# Vérification — ANGLE MORT Studio V53

## Vérifications réalisées

- Conducteur : 600 secondes à 24 i/s, 14400 images, 60 segments contigus sans trou ni chevauchement ; 150 secondes de référence V52 et 450 secondes proposées.
- Blender : 73 contrôles techniques réussis, 60 marqueurs caméra, sept plateaux et hiérarchie de mâchoire contrôlée. Les dents supérieures dépendent de la tête ; les dents inférieures suivent la mâchoire.
- GLB : 13 fichiers avec en-tête valide, une scène et une racine ; exports issus du fichier Blender.
- Rendus : les 60 plans disposent d’une image de cadrage calculée dans Blender. Les obstacles de décor masquant les acteurs ont été corrigés. Deux focales arrière ont été passées à 28 mm pour garder les deux visages dans le cadre.
- Backend : 11 tests ciblés réussis ; huit vérifications d’intégration sur Worker compilé et D1 éphémère. Authentification, séparation des utilisateurs, conservation des champs de référence, sauvegarde, rejet des révisions périmées, concurrence, prises reçues et outils MCP vérifiés.
- Interface : déplacement et annulation, changements de plan, modes de vue, formats 16:9 et 9:16, cadrage des personnages et export testés dans le navigateur. Mise en page examinée aussi à 390 × 844.
- Export : un vrai paquet ZIP de P02_S01 a été téléchargé, ouvert et vérifié sans erreur CRC. Il comprend le plan, la caméra, le prompt, les références, une image PNG, les deux portraits MASTER disponibles et deux images de continuité V52.
- TypeScript et construction de production vérifiés. Le rapport de publication est conservé avec les sources lors de la livraison.

## Portée de ces résultats

Le navigateur de vérification désactive WebGL. La lecture interactive a donc été contrôlée avec le moteur SVG compatible de Three.js, explicitement signalé dans l’interface. Le chemin WebGL et les GLB sont présents, mais le rendu GPU sur l’appareil du réalisateur n’a pas été observé ici.

Les mannequins blancs illustrent le déplacement, la pose et les fenêtres de parole. Ils ne reproduisent ni les visages MASTER ni une synchronisation phonétique approuvée. Les rendus de plans sont des images de préparation, pas des prises cinéma.

Les inserts de montre, console et téléphone utilisent encore des volumes schématiques. P04_S09 privilégie le véhicule : l’importance visuelle donnée à la barrière du port reste à choisir. Certaines vues de l’utilitaire utilisent une coupe technique de deux appuie-têtes pour rendre les personnages arrière visibles.

Le test de sauvegarde utilise une D1 de test isolée. La publication et l’authentification du studio déployé font l’objet d’une vérification distincte. La connexion locale d’un Blender personnel n’est pas installée, et la génération Higgsfield directe depuis la page n’est pas configurée.

La validation technique n’accorde aucune approbation artistique aux nouveaux dialogues ou aux futures images et ne certifie pas un film final de dix minutes.
