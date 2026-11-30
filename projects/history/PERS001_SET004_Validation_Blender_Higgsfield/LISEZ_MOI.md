# SET-004 — Validation Blender / préparation Higgsfield

## Ce que contient ce pack
- GLB de travail V5 et script Blender V6, inchangés
- MASTER PERS-001 original comme **référence séparée** : **ne pas** l'insérer dans les rendus de contrôle du décor
- Bible Excel V12 (état de référence à date)
- Lancement Windows ou Linux, vérificateur des 12 fichiers et rapport JSON

## Exécution
1. Installer Blender 4.x, vérifier `blender --version` ; installer Python 3 avec Pillow (`pip install pillow`) pour vérifier les images.
2. Extraire toute l'archive dans un même dossier ; utiliser `LANCER_WINDOWS.bat` ou `./LANCER_LINUX.sh`.
3. Le script Blender produit `SET004_V6_Cinema.blend` et `SET004_V6_renders/` (12 PNG, 1920 × 1080).
4. Le script `valider_rendus.py` écrit `SET004_resultats_validation.json`. Un résultat 12/12 confirme uniquement les fichiers et dimensions, **pas** la qualité artistique.

## Vérification humaine obligatoire
- Comparer les 4 cadrages des 3 ambiances : emplacement et géométrie des portes/fenêtres, même enseigne, même mobilier, mêmes textures.
- CAM-B / CAM-C : tester regard, axes, absence d'obstacles, sens du champ-contrechamp. Aucun acteur ni mannequin n'est inclus à ce stade.
- Contrôler la circulation salle ↔ cuisine et salle ↔ réserve ; défauts de collision et ouverture des portes.
- Contrôler verre, bois, enduit, métal/toiture et les ombres en JOUR, SOIR, NUIT.
- Corriger en Blender puis relancer et mettre à jour la Bible avant de marquer le décor « VALIDÉ ».

## MASTER personnage
`PERS-001_MASTER_v001.jpeg` provient de l'archive de production V4. Conserver ce fichier en tant que source de vérité ; ne pas utiliser les silhouettes des planches de décor. Les détails incomplets (tatouages gauche/droite) restent à vérifier.

**Statut à la livraison** : Blender non exécuté dans l'environnement de génération. Aucun `.blend` ni rendu Cycles final n'est inclus. Le pack constitue une procédure reproductible, pas une validation du résultat visuel.
