# ANGLE MORT — Inventaire des sources récupérées

Cet inventaire documente les sources du film retrouvées et matérialisées le 30 novembre 2026. Il ne transforme pas les anciens essais en plans approuvés. La correction cinéma de Marvin et la validation du montage final restent suivies dans les classeurs de contrôle.

## Fichiers d'audit

- `source_inventory_summary.json` : périmètre, volumes, types de fichiers et limites connues.
- `source_inventory_files.json` et `SHA256SUMS.txt` : chemins locaux, tailles et empreintes SHA256 de chaque fichier de production.
- `source_inventory_library.json` : 321 sources distinctes retrouvées dans les recherches, leur identité d'origine et les fichiers matérialisés correspondants.
- `source_inventory_duplicates.json` : groupes de fichiers dont les octets sont identiques. Les noms semblables ne sont pas assimilés automatiquement à des doublons.
- `source_inventory_archives.json` : contenu de chaque archive ZIP, avec tailles et CRC32 des membres.
- `cdn_media_inventory.json` : montages historiques et WebGL V46, avec provenance précise dans les classeurs V47/V48.
- `referenced_media_discovery.json` : 27 médias référencés par les dossiers et classeurs, tous récupérés, y compris les anciens GLB, pistes audio et références Three.js.
- `site_v50_provenance.json` : source complète du contrôle V50, 48 fichiers suivis, commit `4655023af2a6724852926ed6ce980b422eb3c1b3`. Le site a été récupéré sans modification ni redéploiement.

Le script `build_source_inventory.py` peut refaire les empreintes après de nouveaux exports. Son périmètre couvre `sources/`, `outputs/` et `archive_sources/`. Les fichiers suivis du site V50 sont inventoriés séparément car leur checkout se trouve à côté du dossier du film.

## Sources structurantes

### Montage et son

`archive_sources/ANGLE_MORT_PACK_MULTIPISTE_V47/MONTAGE/` contient les 30 membres du dossier multipiste : dix scènes, master image, référence V45, six pistes WAV, montage MLT, dialogues, scènes, coupes, timeline et données caméra.

`archive_sources/historical_media/` conserve les montages V39, V40, V41, V42A, V42B, V43, V44, V44A, V46 et V48, ainsi que la réaction source de Dylan. V45 est déjà présent dans le pack multipiste. Les exportations YouTube et TikTok V49 sont également disponibles. Les essais et comparaisons V51 conservent leur statut propre ; le test MAGI-2 non retenu n'est pas un plan approuvé.

Les voix historiques servent à documenter la production. Pour les corrections actuelles, préserver les dialogues et le mix approuvés du montage retenu. Ne pas substituer automatiquement `04_CARLA_ANCIENNE.wav`, ni une ancienne piste de voix, à l'audio courant.

### Three.js, WebGL et Blender

`archive_sources/extracted_projects/` contient les projets exploitables extraits : whitebox V29 à V36, prévisualisations Three.js S10, projet de caméras WebGL V46, modèles du décor SET004 et starter Blender de Dylan. Les archives d'origine sont conservées à côté.

Le V36 comprend les références de visage, textures, rigs GLB, code Three.js et scripts Blender. Les anciens GLB candidats V33/V34 sont aussi conservés dans `referenced_assets/`, avec leur provenance ; leur présence n'atteste pas d'une validation de ressemblance.

Aucun fichier `.blend` natif du film n'a été retrouvé. Les sources Blender disponibles sont les scripts Python, GLB, plans, données caméra et dossiers de contrôle. Les fichiers Blender appartenant à d'autres projets ont été exclus du périmètre.

### Références des personnages

Les images et GIF de Marvin existent aussi sous son ancien nom Jo. `Portrait de Jo aux grillz dorés au café caribéen.png`, `Conversation animée au café tropical.gif` et `Animation au Snack Le Ti Marché.gif` montrent le personnage au snack, en polo noir avec chaînes dorées. Les GIF sont des séquences historiques courtes ; ils ne constituent pas une preuve de synchronisation labiale du nouveau plan.

Les références de Carla sont aussi nommées Karla : `Séquence animée de Karla en six plans.gif`, `Karla, Référence Visuelle d’Angle Mort.gif` et les planches de personnage correspondantes. La comparaison avec les images cinéma actuelles reste nécessaire avant toute reprise. Les anciens vêtements et variantes ne doivent pas remplacer ceux du montage retenu.

## Préparation GitHub

Le ZIP multipiste V47 mesure 187 464 162 octets et dépasse 100 MiB. Ses fichiers sont disponibles individuellement, tous sous cette limite. Conserver son empreinte et la liste des membres si le dépôt utilise les fichiers extraits à la place du ZIP original.

Les dossiers historiques contiennent des règles `.gitignore` qui excluent parfois `assets-private/masters` et `output`. La demande de sauvegarde de toutes les sources comprend ces références. Leur présence dans l'inventaire permet de vérifier qu'elles ont bien été incluses.

Les helpers de transfert, jetons, fichiers de connexion, caches et journaux d'inspection temporaires n'appartiennent pas à l'archive du film. Les fichiers d'autres projets rencontrés pendant les recherches ont été écartés.
