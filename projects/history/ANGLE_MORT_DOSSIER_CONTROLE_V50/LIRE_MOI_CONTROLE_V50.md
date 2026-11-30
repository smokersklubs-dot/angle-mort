# ANGLE MORT — Contrôle de bouche et raccords V50

Atelier privé en ligne : https://angle-mort-controle-marvin-v50.guccimex.chatgpt.site

Accès avec le compte ChatGPT propriétaire. Version publiée : V50.

L’atelier couvre les 52 dernières secondes de l’épisode (01:38 à 02:30, S08–S10). Il compare la source cinéma V49 avec un gabarit de mâchoire et une implantation de caméras Three.js. Les plans cinéma ne sont pas encore corrigés.

## À reprendre en priorité

- 01:49,292–01:50,708 : deux rangées de grillz restent exposées alors que Marvin ne parle pas encore.
- 01:59,750–02:00,583 : la dentition forme un bloc doré très brillant, trop exposé par rapport aux lèvres.
- 02:07,208–02:08,792 : contrôler les ouvertures et le bandeau supérieur final ; ce plan contient aussi des fermetures et n’est pas figé en entier.

## Contrôle Three.js

Lecture source et zoom de bouche, avance d’une image (1/24 s), ralenti, accès aux trois passages, gabarit neutralisé hors réplique, rangée haute sur Head et basse sur Jaw. Le cadrage caméra est sélectionnable en YouTube 16:9 ou TikTok 9:16. Huit plans proposés utilisent trois caméras du même côté de l’axe ; les retours de champ réutilisent leurs réglages. Les coordonnées et dimensions restent des paramètres proposés, pas une reconstruction métrique du lieu.

Le moteur de mâchoire utilise l’énergie du son et les fenêtres de parole. Il ne contient pas d’alignement phonémique ; les M/B/P et le lipsync cinéma doivent être contrôlés lors de la reprise. Le nombre d’éléments dentaires du gabarit n’est pas une spécification du MASTER.

## Vérifications

Tests sur 1 248 images : repos hors réplique, grillz masqués à la fermeture, rangée basse suivant la mâchoire et haute restant sur le crâne. Huit plans couvrant 52 secondes sans coupe dans une fenêtre parlée. Les trois caméras restent du même côté aux limites des réglages. Avec les paramètres par défaut, les centres des visages visés sont contenus dans les cadres 16:9 et 9:16 ; cela ne valide pas à lui seul toute la composition ni les marges des interfaces sociales.

Les boutons de lecture, le ralenti, la sélection B/C/D et le pas d’image ont été contrôlés dans le navigateur. Le navigateur de contrôle a WebGL désactivé ; le rendu interactif WebGL n’y a pas été certifié. Une planche géométrique calculée hors navigateur complète le contrôle de la mâchoire. Les huit vues utilisent les géométries réelles du module Three.js : elles vérifient les positions et l’occlusion, sans reproduire les reflets du rendu WebGL. La position initiale du lecteur a été revérifiée après correction : 01:49:14 dans l’épisode, soit 11,583333 s dans l’extrait de 52 s ; vidéo chargée en 1280 × 720 sans erreur. La sélection 16:9 / 9:16 répond dans l’interface. Son rendu 3D reste à vérifier visuellement dans un navigateur disposant de WebGL. Le déploiement privé est confirmé ; le navigateur de contrôle n’était pas connecté au compte ChatGPT propriétaire pour examiner la page publiée après authentification.

## Fichiers

Le classeur regroupe les défauts, leur priorité, leur provenance et le découpage proposé. Le JSON de reprises conserve les répliques et indique les intervalles de repos de Marvin. Les planches B/C/D montrent les défauts sur des images réelles de V49.

La vue PLAN_CAMERAS_V50.png est calculée à partir des positions et cibles exactes du module Three.js. Les flèches représentent les directions de visée ; les limites de champ ne sont pas tracées.
