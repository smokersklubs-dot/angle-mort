# CONTRAT RIG FACIAL — ANGLE MORT V31

Ce document doit accompagner toute commande de vrai GLB (Tripo AI, Meshy, retopologie/rigging Blender ou autre). On ne considère PAS un simple mesh 3D non riggé comme terminé.

## Marvin PERS-001 — Contrôle obligatoire

Identité canonique : visage MASTER issu du GIF validé, locks longues, barbe, silhouette musclée, tatouages, polo noir, chaîne. **Deux rangées de grillz métalliques en or** à toutes les ouvertures de bouche ; jamais une dent blanche ou une seule dent dorée. Les visuels de référence approuvés doivent être fournis séparément au service de modélisation concerné : leurs liens ne doivent pas être publiés dans le code.

## Carla PERS-004 — Contrôle obligatoire

Identité canonique : portrait MASTER validé, longues locks sombres avec ornements dorés, boucles d'oreilles, veste beige. **Mouvement visible et correctement synchronisé des lèvres sur chacune de ses propres répliques**, y compris les vues de profil. Le visème ne doit jamais être piloté par les dialogues de Marvin.

## Format requis pour les deux

- **GLB intégré**, glTF 2.0, avec textures/buffers embarqués. Pas d'URI externe.
- **Y vertical**, visage vers **+Z**, pieds à hauteur Y=0. Hauteur réaliste et echelle en mètres si possible ; l'outil peut renormaliser.
- `Head` et `Jaw` identifiables. Le pivot mandibulaire doit être placé anatomiquement au niveau de l'articulation, pas au centre du visage.
- Morph targets : `jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmile`, `mouthClose`, `mouthStretch`, ou équivalents pris en charge. Une couche de visèmes FR plus riche est vivement recommandée (`PP`, `FF`, `TH`, `DD`, `CH`, `SS`, `aa`, `E`, `ih`, `oh`, `ou`).
- Yeux, paupières, locks et bijoux doivent pouvoir réagir de façon secondaire sans changer l'identité.
- Pour Marvin, `grillz_upper` lié à la mâchoire supérieure et `grillz_lower` enfant de `Jaw`. Conserver la matière métallique dorée et les maillages stables.
- T-pose ou A-pose standard ; expressions neutres; aucune animation qui s'applique à l'autre personnage.
- L'export doit pouvoir s'ouvrir via `THREE.GLTFLoader` ; pas uniquement dans le service de génération d'origine.

## Test d'acceptation

1. Comparaison multi-angle contre le MASTER fourni ; échelle, locks, barbe/visage, bijoux et silhouette corrects.
2. Chaque visème A/E/O/U/M/F/S avec visage de face, trois-quarts et profil ; transition sans coupure, mâchoire au repos durant le silence.
3. Vérifier les deux rangées de grillz à la même cadence image par image, sans glissement dans l'espace.
4. Ouvrir le vrai GLB dans V31 puis exporter le rapport QA. **Aucune validation cinéma automatique** avant inspection humaine du vrai rendu Higgsfield.
