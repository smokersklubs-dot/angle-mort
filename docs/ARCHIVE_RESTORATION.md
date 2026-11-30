# Transfert vérifié des archives volumineuses

Les fichiers conservés dans le dépôt sont les médias originaux, avec leur taille et leur SHA256 dans les manifestes. Les blocs temporaires servent uniquement à franchir la limite de taille de l’interface de transfert ; ils sont supprimés de l’arbre courant après reconstruction.

Le schéma 2 accepte les blocs bruts ou compressés en gzip sans perte, ainsi que les URL publiques du CDN Higgsfield déjà présentes dans les dossiers du film. Le téléchargeur refuse les URL avec paramètres, identifiants ou domaines inconnus. Chaque média est contrôlé contre son empreinte locale avant d’être ajouté au dépôt.

Pour le lot historique, un bundle `tar.xz` dédoublonné transporte un exemplaire de chaque contenu restant. Le script vérifie le bundle, chaque membre et chaque alias avant de créer les fichiers Git ordinaires. Les médias déjà présents dans un ZIP source sont extraits de ce ZIP avec comparaison exacte de taille et de SHA256 ; aucun média final n’est réencodé.

Les fichiers de moins de 100 MiB deviennent des fichiers Git ordinaires. Les chemins historiques identiques partagent le même objet Git. Les chemins d’alias restent présents pour préserver les liens relatifs des projets.

L’archive multipiste V47 originale dépasse 100 MiB : sa destination est une pièce native de la release `archive-sources-2026-11-30`, avec vérification du SHA256 de la pièce téléversée. Ses membres ont leur emplacement dans le dépôt sous `episodes/ep01/source_v47/`. Aucun pointeur LFS ne remplace un média. Le rapport de restauration confirme les transferts effectivement terminés.

Le workflow utilise uniquement le jeton automatique du dépôt avec `contents: write`. Il ne change ni les droits du dépôt, ni sa visibilité, ni la facturation. Les références privées de connexion, journaux de transfert et caches restent exclus.

Les rapports sont écrits sous `production/manifests/restored/`. Le script refuse une empreinte incorrecte, un chemin extérieur au dépôt ou un fichier existant de contenu différent. Après reconstruction, les blocs disparaissent de l’arbre courant ; ils restent récupérables dans l’historique Git.

Pour restaurer une queue dans une copie locale :

```bash
python3 tools/restore_archive.py
```

