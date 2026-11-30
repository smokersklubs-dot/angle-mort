# V36 — bilan vérifiable

- Références : portraits fournis et approuvés pour Marvin PERS-001 et Carla PERS-004 ; noms et voix de la série conservés.
- Modélisation : deux GLB locaux avec texture d'origine embarquée et surface courbe UV ; **projection à vue limitée, pas scan 3D**.
- Rig : réutilise la mâchoire V35 et huit morph targets pour l'étirement local des pixels de bouche.
- Grillz Marvin : groupes supérieur lié à Head et inférieur lié à Jaw. Aucun grillz ajouté à Carla.
- Visèmes : guides S08/S09 hérités ; séparation des personnages testée aux fenêtres d'intervention.
- Tests : Python glTF/texture/provenance et tests Node ; navigateur vérifié avec le mode secours, rendu OpenGL/VKT statique testé. **Three.js/WebGL non exécuté ici**, npm indisponible dans l'environnement de contrôle.
- QA finale : **REFUSÉE / NON TESTÉE** ; les modèles n'ont pas encore une topologie faciale 360° ni un lipsync cinéma prouvé.
- Sans Tripo : aucun GLB V33/V34 ni service image-vers-3D externe utilisé. Les modèles V35 restent comme support local.
- Vidéo : aucun rendu nouveau payé ; ancienne S08 refusée, S09 non produite en version cinéma.
