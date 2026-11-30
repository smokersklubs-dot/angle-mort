# ANGLE MORT — Studio Blender V53

Ce dossier contient un **vrai projet Blender éditable** et ses copies GLB pour le studio Three.js/WebGL. Il prépare les plateaux, les positions, les caméras et l’animation de la mini-saison de **10 minutes**. Les nouveaux plans de 02:30 à 10:00 sont des propositions de préproduction.

**Ce whitebox ne corrige pas les images cinéma déjà produites.** Les mannequins ne sont pas les visages MASTER, la bouche de contrôle ne vaut pas lipsync validé et aucun nouveau dialogue n’a été synthétisé ici.

## Contenu matériel

- `ANGLE_MORT_STUDIO_V53.blend` : scène principale de 14 400 images à 24 i/s, marqueurs de changement de caméra, transformations et poses articulées des personnages ; scènes de consultation des plateaux ; scène séparée de contrôle mandibulaire.
- `assets/sets/*.glb` : sept décors distincts, chacun centré sur son origine locale.
- `assets/characters/*_proxy.glb` : quatre mannequins blancs articulés par pivots nommés.
- `assets/props/utilitaire_vehicle.glb` : véhicule commun à quatre places, également présent dans les décors route, carrefour et port.
- `assets/characters/marvin_jaw_test_animated.glb` : contrôle technique animé et silencieux de la mâchoire, créé par le script de revue.
- `renders/*_overview.png` : images effectivement calculées dans Blender, sans générateur d’images.
- `renders/marvin_jaw_*.png` : repos avant, ouverture de contrôle et repos après.
- `renders/shots/<shotId>.png` : vignettes des caméras effectives du conducteur, calculées à 640×360 ; elles montrent une prévisualisation Blender, pas les plans cinéma.
- `reports/asset_manifest.json` : chemins, empreintes SHA-256, volumes des décors, caméras de consultation et noms exacts des pivots.
- `reports/blender_validation.json` : vérifications de la timeline, des caméras et du parentage mandibulaire.

## Ouvrir et travailler

Ouvrir le `.blend` dans Blender 4.3.2 ou une version compatible. La scène principale est `ANGLE_MORT_S01_PREVIS`. Le sélecteur de scènes donne aussi accès à `SETVIEW_<lieu>` et à `MARVIN_JAW_TECHNICAL_60F`.

Dans la scène principale, la timeline représente **00:00–10:00**. Les marqueurs nommés d’après les plans sélectionnent les caméras. Le conducteur JSON utilise des bornes de sortie exclusives : un plan `[3600,3792)` correspond aux images Blender `3601–3792`. Les 150 premières secondes restent une référence de montage ; leur représentation 3D ne remplace pas le fichier vidéo V52.

Les sept décors sont : `station_service`, `ti_marche`, `petites_rues`, `utilitaire`, `carrefour_bloque`, `route_port`, `port_controle`. Dans le `.blend`, ils sont répartis tous les 90 mètres sur l’axe X afin de pouvoir garder une seule timeline et des plateaux indépendants. **Ce décalage d’organisation n’est pas exporté dans les GLB** et ne représente pas une géographie réelle.

Les géométries sont volontairement simples : volumes de bâtiments, façades, chaussées, barrières, pneus, pompes, véhicules, conteneurs, guichet et grilles du port. Les dimensions sont des propositions techniques. Elles ne prétendent pas constituer un relevé des lieux cinéma. Le même utilitaire possède quatre emplacements : Ji conducteur avant gauche, Carla avant droite, Marvin arrière gauche, Dylan arrière droite ; le premier épisode conserve ses propres occupations historiques selon le conducteur.

La revue des caméras a conduit à reculer de 6,2 m la bande technique de trois barrières et trois pneus de Ti Marché, pour dégager les silhouettes des acteurs dans le dialogue tout en conservant le blocage routier. Cette modification concerne uniquement le décor de prévisualisation : les positions des acteurs, les caméras et le conducteur sont conservés. Le relevé exact est dans `reports/grocery_clearance_adjustment.json`.

Au carrefour, le van a été reculé de 3 m derrière la ligne des acteurs debout pour dégager les deux vues rapprochées opposées. Pour les caméras arrière `utilitaire_M` et `utilitaire_D`, une coupe technique masque uniquement les deux appuie-têtes avant qui occupaient exactement la position caméra ; les quatre sièges restent présents. `setVehicleCutaway` dans le pilote JavaScript applique la même règle. Ces décisions sont relevées dans `crossroad_clearance_adjustment.json` et `vehicle_cutaway.json`.

Les 60 vignettes et quatre planches `P01` à `P04` permettent une revue du conducteur. La première série de 60 images a été calculée en 165 secondes. Les vues touchées par les dégagements ont ensuite été recalculées. Une dernière correction autorisée a élargi uniquement P04_S04 et P04_S12, de 35 à 28 mm, afin de montrer les deux visages arrière ; le conducteur et les deux caméras Blender portent la même focale. `reports/camera_art_review.json` conserve les points à traiter artistiquement : inserts téléphone/montre/console encore schématiques et accent de cadrage sur la barrière du port.

## Convention partagée avec Three.js

| Élément | Convention |
|---|---|
| Unités | Mètres |
| JSON / Three.js | Y vertical, sol XZ |
| Avant d’un mannequin | +Z quand `yaw=0` |
| Conversion vers Blender | `(x, y, z)` devient `(x, -z, y)` |
| Rotation horizontale | `yaw` Three autour de Y devient rotation Blender autour de Z |
| GLB | Export Y-up natif de Blender, aucune deuxième conversion dans le lecteur |
| Cadence | 24 images/seconde |
| Optique | `sensor_fit=VERTICAL`, hauteur de capteur 20,25 mm |
| Angle vertical | `2 × atan(20.25 / (2 × focalMm))` |
| Version verticale | Même angle vertical, largeur du champ réduite au ratio 9:16 |

Les caméras sont des caméras Blender réelles. Les cadrages sont dérivés du JSON, avec une visée `position → target`. Les trois caméras de contrôle de l’épicerie (`CAM_ti_marche_A`, `_M`, `_C`) reprennent les paramètres techniques V50. Les cadrages de la suite sont des propositions.

## Mannequins et mâchoire

Les quatre personnages utilisent une hiérarchie d’objets rigides, avec épaules, coudes, hanches, genoux, tête et charnière mandibulaire. Ce n’est pas une peau anatomique déformable. Les pivots peuvent être animés directement dans Blender et dans Three.js.

Le manifeste donne la correspondance canonique exacte : Marvin `PERS-001`, Ji `PERS-002`, Dylan `PERS-003`, Carla `PERS-004`. Carla utilise le gabarit de hauteur 1,78 m documenté dans V48. Les trois autres mannequins partagent ce gabarit de travail, sans prétendre définir une taille canonique.

Exemple de noms : `Marvin_Root`, `Marvin_Body`, `Marvin_Head`, `Marvin_Jaw`, `Marvin_Shoulder_L`, `Marvin_Elbow_L`, `Marvin_Hip_L`, `Marvin_Knee_L`, et les équivalents `_R`. Les autres personnages utilisent leur prénom comme préfixe.

Pour la pose assise, les hanches tournent de −π/2 autour de X, les genoux de +π/2 et le groupe `Body` descend de 0,18 m. La racine conserve la position du conducteur. Pour la marche, les pivots de jambes et de bras utilisent un cycle opposé ; les déplacements de racine suivent les keyframes du plan.

Pour Marvin, `UpperGrillz` reste sous `Head`, et `LowerGrillz` sous `Jaw`. La rangée inférieure suit donc réellement la charnière. Les deux rangées restent dorées, sans dent blanche de remplacement. Huit petites pièces par arcade sont uniquement une discrétisation technique : **le canon ne fixe pas un nombre de dents**. Les lèvres mobiles et une surface opaque de fermeture masquent les grillz au repos. L’ouverture maximale de contrôle est de 22°, sans prétendre mesurer l’anatomie du MASTER.

La scène `MARVIN_JAW_TECHNICAL_60F` comporte 60 images, soit 2,5 secondes : repos, ouvertures variées, fermetures intermédiaires, retour au repos. Elle conserve le regard de Marvin dirigé vers Carla. Elle est **silencieuse** ; aucun mouvement n’est présenté comme l’alignement phonétique de « Même par les petites rues ? ». Les courbes de dialogue de la timeline sont également des proxies de parole. Pour le film, l’audio approuvé doit guider un travail distinct de synchronisation et une revue des images cinéma.

## Reconstruction

Depuis ce dossier, avec Blender installé :

```bash
blender -b --factory-startup --python scripts/build_studio.py -- \
  --out "$PWD" --project ../content/project.json --render

blender -b --python scripts/review_studio.py -- --out "$PWD"
```

Pour appliquer une nouvelle version du conducteur aux mêmes assets :

```bash
blender -b --python scripts/build_studio.py -- \
  --out "$PWD" --update-only --project ../content/project.json
```

`--render` recalcule les sept images de consultation. `--render-sets ti_marche,port_controle` limite la liste. Le script de revue accepte `--render-animation` pour calculer les 60 images du contrôle de mâchoire ; leur assemblage en vidéo peut ensuite être réalisé avec FFmpeg. Le calcul de la totalité des 14 400 images en rendu cinéma n’a pas été demandé ni lancé.

Tous les volumes et accessoires sont générés localement par le script. Aucune extension payante, texture externe, clé API, photo MASTER ou secret n’est embarqué dans ces GLB.

## Sources et limites de continuité

Le travail suit `AGENTS.md` du dépôt ANGLE MORT, le rapport V50 et `bible_constraints.json`, les règles de parentage et de repos de bouche V32/V35/V36, les paramètres des trois caméras V50 et le nouveau conducteur `../content/project.json` dérivé des bibles V22/V48. Les anciennes photo-projections V36 ne sont pas utilisées comme une reconstruction anatomique.

Les éléments qui restent à produire ou valider sont explicitement extérieurs à cette préparation : véritables visages 3D MASTER, tenues et accessoires détaillés, expression faciale anatomique, lipsync sur audio approuvé, jeu final, fumée et effets, plans vidéo retenus, montage et son finaux, exports YouTube/TikTok contrôlés. Les images de ce dossier constituent des guides de cadrage et de blocage pour ces étapes.
