# ANGLE MORT — Rapport QA V34

**Livraison de préproduction, pas un rig cinématographique.**

## Réalisé

- Coupes géométriques des candidats Tripo H3.1 V33 selon une région d'intérêt 3D calculée dans les coordonnées locales du maillage. L'axe local Z devient l'axe Y du monde via rotation FBX→glTF.
- Les textures d'origine restent référencées par les mêmes matériaux PBR. Les éléments parasites principaux ne sont plus visibles dans le rendu de contrôle.
- Marvin : 79 057 → 27 965 sommets conservés ; 101 288 → 32 764 triangles (32,3 %).
- Carla : 68 068 → 30 077 sommets conservés ; 89 410 → 38 505 triangles (43,1 %).
- Fichiers publiés sur **le stockage Higgsfield de l'utilisateur**, sous forme de GLB glTF2 valides.
- Un rendu WebGL réel a chargé et affiché les deux têtes séparées ; image de comparaison conservée sous la référence du manifeste.
- Nouveau Head Lab indépendant pour comparer avant/après, orienter la scène et placer des repères 3D **manuellement**.
- Export JSON repères et audit : interdiction d'attribuer un « PASS cinéma » sans rig et contrôle de ressemblance.
- Correction de la clé de sauvegarde des scènes du Studio principal (lecture/écriture de la même version).
- **56 tests automatisés Node : PASS**.

## Limites vérifiées

- Les GLB restent des reconstructions **majoritairement de profil**.
- L'algorithme coupe les triangles : bords ouverts possibles, discontinuités à retopologiser.
- 0 morph targets, 0 skin : aucune animation faciale réelle possible sur ces candidats en l'état.
- Pas de séparation de mâchoire, pas de langue, pas de dents internes, pas de grillz attachés en haut et bas.
- Une correspondance d'apparence à partir d'une seule photo ne prouve pas l'identité parfaite sous tous les angles.
- Les tests Node ne sont pas des tests de rendu photoréaliste ni d'articulation à l'image.

## Références de production

- Bible V22, nom canon V26, voix S08/S09 validées.
- PERS-001 Marvin : `eb326baa-0c1d-48ea-9cea-56237c2fa82d`.
- PERS-004 Carla : `d804b586-db15-4767-b2a0-22c0bb7a97c8`.
- Aucun changement S08/S09 vidéo, aucun modèle 3D déclaré final.

**Coût supplémentaire V34 : 0 crédit de génération IA.** Découpe/convertisseur et upload technique uniquement ; les 39 crédits Tripo ont été dépensés lors de la V33.
