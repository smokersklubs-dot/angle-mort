# Restauration des gros médias

Le transport de fichiers vers le dépôt accepte des requêtes limitées à 16 MiB. Les médias plus grands sont donc transférés en morceaux de 8 MiB, accompagnés de leur taille et de leur empreinte SHA-256.

Le workflow `Restore archived media` reconstitue les fichiers originaux, vérifie chaque morceau et le fichier final, puis enregistre les vrais MP4, WAV, XLSX, images ou archives à leur emplacement. Les morceaux de transfert sont ensuite retirés de la version courante. Ils restent récupérables dans l’historique Git.

Le workflow utilise uniquement l’autorisation de contenu du dépôt. Il ne transmet aucun fichier à un service externe. Ses rapports sont conservés dans `production/manifests/restored`.

Pour effectuer la même restauration dans une copie locale du dépôt :

```bash
python3 tools/restore_archive.py
```

Le script refuse une empreinte incorrecte, un chemin extérieur au dépôt, un fichier existant différent et un fichier final de 100 MiB ou plus. Les grands packs dépassant cette taille sont conservés par leurs fichiers extraits et leur inventaire.
