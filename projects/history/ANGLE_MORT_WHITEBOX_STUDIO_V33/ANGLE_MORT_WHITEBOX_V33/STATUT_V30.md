# État d'avancement ANGLE MORT — Whitebox V30

**Terminé et testé**
- Données S08 (19,042 s) et S09 (17 s) reprises sans modifier les dialogues V29.
- Moteur déterministe 24 ips, visèmes PROXY, séparation stricte Marvin/Carla, bouche fermée aux silences.
- Three.js/WebGL stage codé (à activer par installation locale de `three`).
- Mode de secours 2.5D testé ici, capture d'écran desktop/mobile.
- Lecteur audio Higgsfield en ligne et import de MP3 local (aucun fichier voix embarqué dans le ZIP par défaut).
- Caméras MASTER, deux gros plans QA, vue du dessus et split ; master S08 deux-shot, S09 shot/reverse-shot.
- Contrôles de placement, édition des visèmes image par image, exports scènes/visèmes/QA/PNG.
- Exports de 458/408 images convertis en animatiques MP4 silencieuses 640×360 (sans voix tant que les fichiers audio privés ne sont pas chargés localement).
- 11 tests Node passants + smoke test navigateur (S08/S09, cue editor, export, caméra, QA).

**Non validé / reste à faire**
- Le moteur Three.js/WebGL n'a pas pu être installé ni exécuté dans l'environnement de construction sans accès réseau npm. Le code Three.js est fourni et se lance après `npm install && npm run vendor:three` sur la machine de l'utilisateur.
- Les vidéos MP4 livrées sont rendues en mode de secours 2.5D, pas avec le moteur Three.js.
- La conversion texte→visèmes est **une heuristique**, non un alignement phonétique sur le WAV français. Le statut QA reste REVIEW, pas PASS.
- Le réalisme de chaque face MASTER, l'authentique GLB riggé et la bonne relation visèmes/expressions ne sont PAS résolus.
- Pas de synchronisation automatisée des lèvres sur les vidéos existantes S08/S09 ; les plans AI sont inchangés.
- Pas de publication GitHub, pas de déploiement Vercel, pas de nouveaux crédits Higgsfield utilisés par ce logiciel.

**Prochaine étape pratique**
1. Installer Three.js sur le PC avec les scripts fournis et contrôler l'affichage WebGL dans le navigateur.
2. Charger les deux MP3 approuvés, compléter/calibrer les visèmes contre les voix réelles, contrôler la grille 24 ips.
3. Importer ou construire de véritables GLB riggés de Marvin et Carla, fixer la face et les deux rangées de grillz.
4. Générer des clay-renders de guidage et faire les allers-retours QA avec Higgsfield sur un plan court.
5. Décliner le pipeline sur les autres plans une fois S08 et S09 réellement validés.
