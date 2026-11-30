# ANGLE MORT — Studio V53 : préparation de tournage

Projet de prévisualisation du cycle « À sec », préparé le 30 novembre 2026.

## Ouvrir le studio

https://angle-mort-controle-marvin-v50.guccimex.chatgpt.site

Le studio permet de choisir un plan, explorer les décors, placer les personnages, cadrer en 16:9 ou 9:16, écrire un prompt, exporter une image et un paquet pour l’agent connecté à Higgsfield. La prévisualisation est muette. Les personnages blancs sont des mannequins de mise en scène ; ils ne remplacent pas les visages MASTER.

## Ce que contient ce pack

- `blender/ANGLE_MORT_STUDIO_V53.blend` : vrai fichier Blender 4.3.2, scène principale de 600 secondes à 24 i/s, 60 segments caméra, 7 scènes de plateau et une scène de test de mâchoire.
- `blender/assets/` : 13 GLB (7 décors, 4 personnages, un utilitaire et un test de mâchoire animé).
- `blender/renders/` : vues des plateaux, 60 images de cadrage, quatre planches et états de la mâchoire.
- `blender/scripts/` : construction, import du conducteur, rendu et vérification.
- `blender/reports/` : résultats des vérifications géométriques et réserves de mise en scène.
- `content/project.json` : conducteur commun au studio et à Blender, positions en mètres, Y vers le haut ; le script Blender convertit les axes.
- `content/shotlist_600s.csv` : liste des plans et focales.
- `content/GUIDE_STUDIO_V53.md` et `PLAN_PRODUCTION_CINEMA.md` : usage du studio et passage à la fabrication cinéma.
- `content/CANON_CONTINUITE.md`, `PROPOSITION_600S.md` et `source_manifest.json` : contraintes, propositions et provenance des sources.

Le code Web complet se trouve dans le dépôt : https://github.com/smokersklubs-dot/angle-mort/tree/main/web/studio-v53
Le projet natif et les documents sont dans : https://github.com/smokersklubs-dot/angle-mort/tree/main/projects/studio-v53
Les anciennes bibles et les médias V52 sont référencés par leurs chemins et empreintes dans le conducteur ; ils ne sont pas dupliqués dans ce pack.

## Ouvrir dans Blender

Ouvrir `blender/ANGLE_MORT_STUDIO_V53.blend`, puis choisir `ANGLE_MORT_S01_PREVIS`. La timeline va de l’image 1 à l’image 14400. Les marqueurs pilotent les caméras. Les scènes `SETVIEW_…` isolent chaque décor. `MARVIN_JAW_TECHNICAL_60F` montre le test mécanique de bouche sur 2,5 secondes ; il ne contient pas de voix et ne constitue pas une correction cinéma.

Pour appliquer un conducteur modifié dans le studio, télécharger « Projet JSON », remplacer `content/project.json`, sauvegarder une copie du `.blend` puis, depuis le dossier `blender`, lancer :

```bash
blender -b --python scripts/build_studio.py -- --out "$PWD" --update-only --project ../content/project.json
```

Cette commande régénère la préparation depuis le conducteur. Préserver séparément les retouches natives qui ne figurent pas dans le JSON. Aucun module MCP n’est installé dans un Blender personnel par ce pack.

## État de production

| Partie | Temps | État |
|---|---|---|
| Plus une goutte | 00:00–02:30 | Référence du montage V52 existant, 18 segments. |
| La route se ferme | 02:30–05:00 | 14 plans proposés. |
| Le mauvais choix | 05:00–07:30 | 14 plans proposés. |
| Le port | 07:30–10:00 | 14 plans proposés. |

Les 450 secondes nouvelles n’ont pas été générées en cinéma. Leurs dialogues sont proposés et leurs nouvelles voix ne sont pas produites. Les images de cadrage servent à transmettre la composition et les placements ; les références MASTER servent à préserver l’apparence. Aucune dépense de génération n’a été lancée pour fabriquer ce studio.

Le MCP du studio propose cinq outils pour lire et modifier la préparation, et rattacher les prises reçues. L’agent doit disposer séparément du connecteur Higgsfield. L’interface n’effectue pas de génération facturée directe. Une prise ajoutée reste à contrôler : identité, bouche, grillz, voix, regards, raccords, lecture et son.
