# V33 — Protocole pour les vrais visages 3D de Marvin et Carla

**Aucune des silhouettes clay V31/V32 n'a l'identité visuelle canonique.** Leurs GLB ne servent que de gabarits de tests, pas de sources à présenter comme vrais acteurs.

## Entrées autorisées

- L'élément MASTER Higgsfield de Marvin PERS-001 `eb326baa-0c1d-48ea-9cea-56237c2fa82d` et ses **portraits approuvés**, issus de la source utilisateur.
- L'élément MASTER de Carla PERS-004 `d804b586-db15-4767-b2a0-22c0bb7a97c8` et les portraits approuvés correspondants.
- Bible V22, avenant V26, visèmes et audio S08/S09 validés.

Ne pas utiliser d'anciennes images « Jonathan/Jo », « Karla » ou « ZONE GRISE » comme nouveaux modèles maîtres. Le nom d'archive n'autorise pas un changement de visage.

## Pipeline de reconstruction 3D recommandé

1. **Références** : examiner les vues réelles disponibles ; annoter ce qui est connu et inconnu. Une seule image frontale ne donne pas une anatomie 3D exacte.
2. **Géométrie de base** : produire une tête propre avec un outil image-vers-3D (Tripo, Meshy, autre) ou modelage manuel dans Blender ; sauvegarder la source GLB/OBJ/FBX, ne jamais la déclarer automatiquement conforme au MASTER.
3. **Rétopologie** : anneaux autour des yeux et lèvres, boucle menton, ouverture bouche, séparation réelle des maxillaires et de la langue. Les cheveux de Marvin et de Carla doivent rester des objets indépendants.
4. **Mâchoire/visèmes** : un pivot `Jaw` à la charnière mandibulaire ; morph targets au minimum `jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmile`, `mouthClose`, `mouthStretch`. En supplément, adapter ARKit 52 blendshapes si le modèle le permet.
5. **Marvin** : groupe `grillz_upper` attaché au crâne/dentition supérieure ; groupe `grillz_lower` **sous `Jaw`**, pas sous la racine ni sous le crâne. Tous les grillz visibles doivent rester métalliques dorés ; pas de dents blanches à travers la géométrie.
6. **Carla** : lèvres et mâchoire doivent être visiblement animées sur chacune de ses phrases. Ne pas se contenter d'une rotation imperceptible quand le visage est petit dans l'image.
7. **Validation MASTER** : 4 vues tournantes + gros plan de face bouche fermée, bouche ouverte, A/E/O/U/M/F et expression neutre. Comparaison humaine aux portraits approuvés.
8. **Export glTF autonome** : orientation `+Z` avant, `Y` vertical, unités mètres, textures internes, un seul `.glb`, 60 Mio max par import V32, sans liens vers des textures externes.
9. **Prévisualisation Three.js** : importer les GLB dans V32, parcourir S08 et S09 à 24 ips, vérifier `DIALOGUE_QA` et `SPLIT_QA`, exporter captures, JSON et rapport QA.
10. **Higgsfield** : seulement après approbation humaine, générer une très courte prise de dialogue ; comparer la vidéo générée au MASTER et aux visèmes V32. Le suivi de la whitebox par Higgsfield n'est jamais garanti : vérifier chaque sortie.

## Critères de passage à la V33

- Le vrai visage et la coiffure de chaque acteur sont visuellement approuvés (non démontré en V32).
- Les yeux, lèvres, menton et dents gardent la même identité sous rotation et expression.
- Les deux rangées de grillz de Marvin sont exactes et suivent la bonne mâchoire.
- Les deux intervenants bougent la bouche **sur leurs propres répliques et pas sur celles de l'autre**.
- Aucune certification finale avec un rig de démo ou un lipsync uniquement approximatif.

Ce plan ne nécessite ni abonnement ni déploiement public. Les coûts de génération 3D éventuels doivent être estimés sur le fournisseur choisi avant dépense.
