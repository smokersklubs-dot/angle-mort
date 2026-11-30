# ANGLE MORT — Rapport V32

Périmètre : **Épisode 1, plans S08 (19,042 s) et S09 (17,000 s)**.

## Réalisé

- Code source Three.js/WebGL V31 repris et étendu : meilleure timeline de visèmes, caméra QA de l'acteur qui parle, HUD séparé Marvin/Carla, import de données d'alignement strictement contrôlé.
- Pré-alignement **eSpeak français IPA** pour les 8 répliques ; **154 gestes labiaux estimés** au total (S08 : 68, S09 : 86).
- S08 : bornes initiales des répliques rapprochées des mots extraits de la bande-dialogue approuvée à partir de `faster-whisper base`, méthode indiquée dans les métadonnées. S09 : pas de « force align » audio inventé.
- Caméras diagnostiques, silence entre les mots détectés, visèmes bilabiaux M, contrôle du parentage de `grillz_lower` à `Jaw`.
- Exports V32 : 458 + 408 images de métadonnées whitebox, deux MP4 techniques 2.5D muets, et exemples JSON d'import.
- 39 tests automatisés réussis, navigateur Chromium mode fallback réussi, GLB valides au niveau du format et de la structure.

## Reste à faire

- WebGL2 réel non validé dans le conteneur faute d'accès au registre npm.
- Identité faciale des personnages : GLB clay provisoires, pas de photogrammétrie/master 3D fidèle.
- Précision des phonèmes : **le calage n'est pas acoustiquement forcé**; contrôle humain indispensable.
- S08 Higgsfield film : **non corrigée** par ce logiciel ; V32 est un outil de préproduction seulement.

Aucun déploiement, aucun GitHub modifié et aucune génération payante Higgsfield pour la V32.
