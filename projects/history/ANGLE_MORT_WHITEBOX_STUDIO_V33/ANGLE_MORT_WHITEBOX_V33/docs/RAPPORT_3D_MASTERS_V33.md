# ANGLE MORT — V33 : reconstructions 3D candidates et QA

Date de contrôle : 26 novembre 2026.

## Sources de vérité

- Bible V22 ; avenant V26 des identités ; dialogues S08/S09 validés.
- **MARVIN / PERS-001** : portrait MASTER et référence Higgsfield `eb326baa-0c1d-48ea-9cea-56237c2fa82d`.
- **CARLA / PERS-004** : portrait MASTER et référence `d804b586-db15-4767-b2a0-22c0bb7a97c8`.
- Aucun remplacement silencieux des portraits MASTER par des candidats générés.

## Production 3D réellement exécutée

- Génération Tripo H3.1 **Image to 3D** depuis chacun des portraits MASTER approuvés, **textures détaillées + PBR + géométrie détaillée + quads**, dans le compte Higgsfield du projet.
- Deux générations terminées : `6e13bbdd-2fc5-415a-b3a2-0099844c7d0f` (Marvin), `f5a5db9f-32dc-4167-a74b-55c1776d09be` (Carla).
- **39 crédits Higgsfield** au total pour les deux modèles (19,5 × 2). Aucune nouvelle génération vidéo.
- Anomalie détectée : les résultats appelés `.glb` contenaient en réalité du **FBX binaire** (« Kaydara FBX Binary »). Conversion en **vrais GLB glTF 2.0** par la CLI FBX2glTF, puis chargement et rendu dans un navigateur WebGL/Three.js vérifiés.
- Candidats convertis présents dans la bibliothèque utilisateur via les URL consignées **dans le manifeste privé** `assets/candidates/manifest_v33.json` ; ils sont téléchargeables et peuvent aussi être chargés directement par le Studio si le réseau/CORS le permet.

| Contrôle | Marvin | Carla |
|---|---:|---:|
| Taille du vrai GLB converti | 8 640 800 octets | 8 027 004 octets |
| Meshes | 1 | 1 |
| Nœuds | 2 | 2 |
| Textures | 3 | 3 |
| Morph targets faciaux | **0** | **0** |
| Squelette / skin | **0** | **0** |
| QA facial | **REFUSÉ / non riggé** | **REFUSÉ / non riggé** |

## Contrôle visuel WebGL

Une scène de contrôle a rendu les deux candidats avec Three.js/WebGL en Chromium : **chargement réussi, rendu réussi**. Visuellement, Tripo a interprété des éléments du contexte des images de référence :

- Marvin est reconstruit comme partie de sa scène au café, avec le torse, les avant-bras, des objets de table et une vue surtout de profil ; ce n'est pas un buste propre pour le rigging.
- Carla apparaît avec des locks longues et des bijoux, mais également une **main proche du visage** ; la modélisation n'est pas suffisamment propre pour animer les lèvres.
- La fidélité réelle des visages sous différents angles n'est **pas validée** par le modèle ou par des algorithmes.

=> **Aucun candidat ne doit être marqué MASTER 3D ni utilisé pour le lipsync de S08 ou S09.** Ils sont utiles comme tests de texture/proportions, pas encore comme acteurs animés.

## V33 : amélioration du Whitebox Studio

1. Chargement des GLB Tripo (local ou CDN privé) sans les confondre avec les rigs clay V31.
2. Aperçu local des deux vrais portraits MASTER dans l'interface, sans upload externe : **comparaison visuelle humaine**.
3. Export d'une planche **14 poses** : sept visèmes A/E/O/U/M/F/S pour chaque acteur, choisis à partir des répliques S08/S09 (les visèmes manquants sont explicitement indiqués).
4. Rapport QA machine-lisible par acteur : erreurs rig, morph targets manquants, rangées de grillz, parentage mandibulaire, statut MASTER et contrôle d'exclusivité des locuteurs à 24 images/s.
5. **45 tests Node réussis**, test navigateur Chromium du fallback S08/S09 réussi, et test WebGL indépendant sur les candidats Tripo réussi.
6. Le projet ne transmet aucun portrait local au cloud ; attention : les URLs du manifeste Tripo sont privées et ne doivent pas être poussées dans un dépôt public.

## Prochaine passe 3D qui reste nécessaire

1. Préparer de **vues isolées du visage** (front / 3/4 / profil) à partir de sources autorisées, en évitant l'arrière-plan, les mains et les objets de café ; ne pas inventer les angles manquants comme s'ils étaient des références authentiques.
2. Reconstruire **seulement la tête et les cheveux**, avec géométrie propre, puis comparer le candidat au MASTER avant de le rigguer.
3. Séparer les mâchoires, dentitions supérieure/inférieure et la langue. Pour Marvin : grillz supérieurs sous Head, inférieurs sous Jaw.
4. Créer les morph targets et le rig facial ; vérifier A/E/O/U/M/F et fermetures de bouche. Un rig humanoïde automatique standard ne suffit pas nécessairement pour la bouche.
5. Tester la scène S08 en WebGL sur le bon visage, puis seulement envoyer une courte référence de lipsync à Higgsfield. S09 reste une scène à générer après S08 validée.

**Statut global V33 : LIVRAISON TECHNIQUE, PAS MASTER 3D TERMINÉ.**
