# Procédure de sauvegarde V52

La préparation V52 est indépendante du montage et ne publie aucun fichier par elle-même. Le lot final est figé après le contrôle des exports et la fin du classeur de suivi. Le manifeste des chemins et des empreintes est alors recalculé sur les fichiers réellement présents.

1. Vérifier que le rapport d'assemblage porte `technical_checks_passed`, que les exports ont 3 600 images et 150 secondes, et que la sélection correspond aux prises retenues.
2. Refaire l'inventaire et le contrôle des JSON/textes : aucun `upload_url`, identifiant d'authentification, jeton ou URL temporaire signée. Les UUID de média, les URL CDN permanentes et les références Library stables sont des données de provenance.
3. Réutiliser les objets Git déjà présents pour les contenus identiques. Les vidéos générées et remappées disposent de CDN publics connus : les faire récupérer par le workflow existant avec taille et SHA256 attendus. Le deuxième hôte Higgsfield autorisé pour ce lot est `d8j0ntlcm91z4.cloudfront.net` ; les URL avec paramètres ou identifiants restent refusées.
4. Transférer les autres fichiers comme octets réels. Pour un fichier trop volumineux pour un appel natif, utiliser les blocs de transport vérifiés du mécanisme existant, puis reconstruire le fichier Git ordinaire. Aucun pointeur ni lien ne remplace le média sauvegardé.
5. Vérifier le commit après restauration : tous les chemins du manifeste, les tailles et les empreintes Git doivent correspondre. Contrôler la fin du workflow et l'absence de blocs temporaires dans l'arbre courant. Écrire le rapport de vérification et citer le commit effectivement contrôlé.

Les caches `render_work`, les séquences de frames, les journaux d'upload et les états de connexion restent hors du lot. Les prises rejetées restent dans le dossier de production avec leur statut ; leur archivage n'implique pas leur sélection dans le film.

Le mécanisme de restauration et ses garanties sont décrits dans [ARCHIVE_RESTORATION.md](ARCHIVE_RESTORATION.md). Il utilise le jeton automatique du dépôt, sans modification de sa visibilité, de ses droits ou de sa facturation.
