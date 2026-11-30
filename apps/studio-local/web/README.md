# Interface du studio local — V54

Interface React / TypeScript de montage et de préparation de production. Elle est servie par le serveur Python local ; elle ne dépend pas du Site V53 ni de Cloudflare.

## Lancer

Depuis la racine du dépôt :

```sh
python apps/studio-local/studio.py serve
```

Ouvrir `http://127.0.0.1:8765`. Le build `web/dist` est livré dans le pack ; Node n’est nécessaire que pour modifier l’interface.

Pour reconstruire :

```sh
cd apps/studio-local/web
npm ci
npm run build
npm test
```

Le serveur Vite de développement utilise un proxy local. Le serveur Python vérifie l’Origin ; le mode livré, servi directement par Python, est le parcours normal.

## Espaces de travail

- **Montage** : médias vidéo/image réels, audio uniquement depuis les pistes audio, lecture / pause, image précédente / suivante, scrub, glissement des clips, découpe, trim, durée, vitesse, gain, fondus, mute et recadrage. Les propriétés sources immuables sont exclues des patches.
- **Plateau 3D** : GLB V53 chargés localement, orbitation, caméra, carte blanche, déplacements des personnages et objets, focales, positions, regards, poses, mouvements caméra fixes / drone / travelling / suivi. Les modifications de base décalent les trajectoires. Une image de cadrage peut être téléchargée ; un vrai job Blender peut être lancé.
- **Bibliothèque** : fichiers importés par sélection, glisser-déposer ou chemin sur la machine du studio ; lecture de source ; copie sur la timeline ; association à un plan comme prise ; proxy vidéo, forme d’onde et normalisation audio via les jobs du serveur.
- **Prises** : comparaison A/B des médias disponibles, entrée source, checklist Marvin et notes persistées, sélection éditoriale puis ajout explicite à la timeline.
- **Voix** : profils par personnage, fournisseur et identifiant de voix, média de référence, statut éditorial manuel, répliques, timing local, audio associé et placement dans le montage. Aucune synthèse facturée n’est déclenchée par l’interface.
- **Missions** : texte, plans concernés, responsable Claude / Codex, statut et résultat. Une file locale à prendre par l’agent connecté au MCP ; pas un faux chat ni un agent simulé.
- **Historique** : états versionnés, inspection, téléchargement, restauration en nouvelle révision.
- **Exports** : aperçu court, YouTube, TikTok, plage personnalisée, SRT, JSON, projet Blender, suivi de progression, journal, annulation et téléchargement des résultats réels.
- **Connexions** : programmes détectés, ressources locales et état explicite des limites d’authentification fournisseur. Une CLI présente ne prouve ni connexion au compte ni autorisation de génération.

## Révisions et conflits

Les commandes portent `expectedRevision` et le jeton de session local. Un 409 préserve les champs en cours. Le polling actualise les jobs et médias, mais ne remplace pas un projet avec des formulaires modifiés. Une bannière propose alors de charger explicitement la nouvelle révision. Changer de panneau avec des champs non enregistrés exige une décision ; déplacer un clip est bloqué tant que le formulaire en cours n’est pas enregistré ou annulé.

Les positions de caméra et d’acteurs sont décalées avec leurs images clés. Les versions cinéma sources restent immuables. Une prise retenue est un choix éditorial ; la checklist est une déclaration de contrôle de l’utilisateur, jamais une validation automatique.

## Lecture et limites précises

Le moniteur est un **aperçu HTML5 temps réel**, pas un moteur de décodage vidéo déterministe image par image. Le curseur source tient compte du trim et de la vitesse ; la dérive est corrigée au-delà d’une image du projet. Les chargements de médias, le décodage et la charge du navigateur peuvent créer des écarts transitoires. Pour la bouche de Marvin, utiliser l’export court FFmpeg et contrôler son fichier rendu avec le son approuvé.

Le moniteur reprend l’ordre des couches du moteur d’export (piste, début, identifiant), les couches opaques avec bandes noires, les fenêtres de fondus, les recadrages et leur centre. Le mode vertical correspond au plein écran TikTok. Les formes d’onde sont dérivées des fichiers réels et recadrées à l’intervalle source consommé par le clip.

Le mixage du moniteur utilise Web Audio et accepte un gain positif. Le limiteur final FFmpeg et l’encodage AAC ne sont pas simulés à l’identique dans le navigateur. Les corrections colorimétriques éventuellement ajoutées par les agents ont un aperçu CSS approximatif ; le gamma et le traitement YUV exacts sont ceux de l’export FFmpeg. Une indication apparaît dans le moniteur si de la couleur a été appliquée.

Le whitebox et la bouche du mannequin servent à cadrer et préparer le mouvement. Ils ne constituent pas une correction des plans cinéma ni une reproduction du visage MASTER. Le mode compatible SVG est signalé si WebGL est indisponible. Les volumes blancs de véhicules / accessoires sont des éléments de placement, sauf si un vrai GLB est associé.

## Vérification réalisée

- TypeScript strict et build Vite de production réussis.
- Huit tests de logique couvrent : patch du clip V52 excluant les métadonnées source ; temps source avec trim/vitesse ; fondus simultanés ; couches/mute/bornes ; recadrage vertical ; fenêtre de forme d’onde ; déplacement de trajectoire caméra ; déplacement de trajectoire personnage/objet.
- Revue des hooks : import différé Three.js, annulation / nettoyage des effets, jeton conservé en mémoire, nœuds audio réutilisables en StrictMode, formulaires conservés en cas de révision externe, mutation concurrente refusée.
- **La revue visuelle complète dans un navigateur local reste à effectuer sur la machine d’usage.** Le navigateur disponible pendant la préparation ne pouvait pas joindre le serveur local. Aucun résultat visuel non observé n’est annoncé comme validé.

## Checklist UI courte sur la machine locale

1. Ouvrir le studio. Vérifier la révision, le film V52 dans le moniteur et la lecture de V1 + A1 avec un seul son. Pause, flèches, scrub et retour au début.
2. Modifier puis enregistrer le gain ou le nom du clip V52 : la sauvegarde doit réussir sans transmettre `sourceVersion`. Découper, déplacer, contrôler l’entrée source, puis restaurer via Historique.
3. Importer une courte prise vidéo, la lire, créer son proxy / sa forme d’onde. L’ajouter sur V2 ; ajouter son audio séparément si désiré. Vérifier le niveau, la vitesse, les fondus et le recadrage 9:16.
4. Ouvrir un plan Marvin–Carla dans Plateau 3D. Contrôler les trois modes, caméra fixe, drone, déplacement d’un personnage, ajout / déplacement d’un véhicule, capture PNG et tâche Blender.
5. Enregistrer une prise, la comparer à la source, cocher une partie des contrôles et sauvegarder. Recharger : les contrôles doivent être conservés. Une sélection ne doit pas remplacer automatiquement la timeline.
6. Saisir un champ sans l’enregistrer. Faire une commande MCP concurrente. Le formulaire doit rester intact, la sauvegarde avec ancienne révision doit échouer sans écrasement, puis la nouvelle révision doit pouvoir être chargée explicitement.
7. Ajouter une mission Claude / Codex et vérifier sa présence via le MCP. Le statut reste en attente tant qu’un agent ne l’a pas prise.
8. Exporter 2,5 à 10 secondes autour de la bouche de Marvin, en paysage puis en vertical ; ouvrir les fichiers résultants. Contrôler image, lecture, articulation, voix, son et absence de bandes dans le plein écran TikTok. Annuler un job long et vérifier l’état final.

Raccourcis : Espace lecture/pause, flèches une image, Maj+flèche 24 images. Le double-clic dans la bibliothèque ouvre le média source.
