# SET-004 V7 — Contrôle technique (sans rendu Blender)

Date : 20 novembre 2026

## Vérifications réellement effectuées
- Bible V11 lue et conservée intégralement ; nouvelle Bible V12 à **69 onglets**.
- GLB source V5 : **150 géométries**, limites **[[-0.15, -0.09, -0.22], [12.15, 11.12, 4.8]]** mètres.
- Script V6 : **6 caméras**, **5 éclairages pratiques**, **1 soleil**, **3 ambiances**, configuration pour **12 rendus** (4 cadrages × 3 ambiances).
- Porte/fenêtre : segments de murs et éléments de menuiserie présents dans le GLB ; les dégagements visuels restent **à tester sous Blender**.

## Ce qui n'est PAS validé
- Pas de Blender exécutable dans cet environnement ; pas de `.blend` généré ni de PNG Cycles.
- Pas de contrôle visuel du champ/contrechamp B/C, ni de lumière à travers les fenêtres, ni des collisions.
- Pas de personnage PERS-001 importé : utiliser exclusivement le véritable MASTER.
- Le modèle V5 reste une maquette et ses matériaux sont procéduraux, non des textures photographiques validées.

## Exécution à réaliser sur un poste Blender 4.x
Mettre `SET004_V6_Cinema_Blender.py` et `SET004_V5_geometrie_corrigee.glb` dans le même dossier.

```bash
blender -b -P SET004_V6_Cinema_Blender.py -- --render
```

Inspecter les douze images dans `SET004_V6_renders/`, corriger la scène si nécessaire, puis utiliser ces rendus **du même modèle** pour les références Higgsfield.
