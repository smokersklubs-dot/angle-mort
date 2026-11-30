# Rapport de livraison V31 — ANGLE MORT WHITEBOX

Date de livraison : **26 novembre 2026**. Périmètre inchangé : **épisode 1, S08 et S09 uniquement**.

## Effectivement créé

- Deux fichiers GLB générés et testés en parsing glTF 2.0 (`assets/rigs`), contenant des **silhouettes clay originales** et non les véritables visages.
- Chaque GLB possède un noeud `Jaw` animé et 6 morph targets faciaux : `jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmile`, `mouthClose`, `mouthStretch`.
- Le GLB de Marvin possède des groupes distincts `grillz_upper` et `grillz_lower`, avec le groupe inférieur dépendant du noeud `Jaw`.
- Moteur `src/rig-core.js` : adaptation des formes de lèvres, retarget morph ARKit/Oculus, contrôle grillz, validation GLB sans ressources externes.
- Le moteur Three.js charge désormais les GLB techniques automatiquement et accepte des **GLB personnels privés**, sans upload cloud.
- L'interface expose l'état du rig de Marvin et Carla, les canaux manquants et les contrôles de bouche image par image.
- Guides machine à la cadence 24 ips pour S08 (458 images) et S09 (408 images) sous `guides/`. **Ce sont des métadonnées whitebox**, pas une garantie de contrôle d'un modèle de vidéo IA.
- Le rapport QA exporté interdit un statut cinématographique validé tant que les visages MASTER réels ne sont pas contrôlés.

## Tests effectués

- **28 tests Node : PASS** (moteur scène, canaux faciaux, isolation des locuteurs, GLB embarqué et grille 24 ips).
- **Tests navigateur Playwright : PASS** sur le moteur de secours **2.5D**.
- **Validation structurelle des deux GLB : PASS** avec `trimesh`, inspection des morph targets et du groupe Jaw / grillz.
- **Guides JSON** : vérifiés pour toutes les images, avec bouche de l'acteur non parlant fermée.

## Ce qui n'est PAS terminé

1. Le code WebGL/Three.js complet n'a **pas pu être rendu ni inspecté dans le navigateur de cet environnement**, car `npm install` ne peut joindre le registre ; seul son code a été vérifié syntaxiquement. Tester sur PC après installation.
2. Les deux GLB inclus **ne sont pas des modèles photoréalistes de Marvin et Carla** : un véritable master 3D riggé par personnage reste à construire/importer.
3. Les visèmes ne sont **pas alignés automatiquement** aux phonèmes français ; un contrôle sur les vrais WAV/MP3 et des corrections temporelles sont nécessaires.
4. Les vidéos générées Higgsfield S08/S09 **ne sont pas mises à jour** et aucun crédit n'a été dépensé pour cette version logicielle.
5. Aucun dépôt GitHub / cloud / domaine public n'a été modifié.

## Suite logique

1. Exécuter le studio Three.js sur PC et inspecter les deux GLB intégrés.
2. Importer un premier véritable GLB de Marvin riggé, comparer au portrait MASTER, vérifier grillz et visèmes.
3. Importer le véritable GLB de Carla et vérifier sa bouche sur ses deux répliques de S08.
4. Corriger les phonèmes contre les voix validées et exporter une **animatique Three.js réelle**.
5. Utiliser cette animatique comme référence supplémentaire dans Higgsfield, puis faire une QA **humaine** du résultat avant de généraliser aux autres plans.
