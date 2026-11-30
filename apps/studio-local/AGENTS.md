# Piloter le studio ANGLE MORT

L’application locale est la source de vérité pour le montage courant. Les archives V47 à V53 restent des références conservées. Lire `../../AGENTS.md`, `docs/CONTRACT.md` et `docs/INTEGRATIONS.md` avant d’agir.

## Avant une modification

1. Lire l’état courant avec le MCP `angle-mort-local` et récupérer sa révision. Si le serveur n’est pas lancé, démarrer `python studio.py serve --workspace CHEMIN` ; ne pas lancer deux serveurs sur le même espace de travail.
2. Identifier les plans visés par leur identifiant, les prises existantes, les références MASTER et les répliques concernées. Ne pas inventer d’identifiant de voix, de modèle ou de média.
3. Passer par les commandes du studio avec `expectedRevision` et `actor` (`claude`, `codex` ou le nom du pilote). Après un conflit 409, relire et résoudre le conflit ; ne jamais écraser l’état à l’aveugle.

## Produire et rendre

- Les commandes de caméra, poses et accessoires changent une prévisualisation. Elles ne corrigent pas les pixels du film existant.
- Toute génération extérieure doit utiliser les fonctions et prix réellement accessibles au compte et le budget autorisé pour la tâche. Aucune valeur de coût ou disponibilité de modèle ne doit être inventée.
- Le texte d’une mission décrit un travail demandé. Le studio ne prétend pas avoir exécuté l’agent tant que les commandes et médias correspondants n’existent pas.
- Rendre par la file de travaux. Elle fige une révision du projet et journalise le résultat. Attendre `completed`, contrôler le fichier réel et indiquer les limites observées.
- Importer la nouvelle prise, la comparer à la source, puis la sélectionner explicitement. Les médias d’origine sont conservés.
- Utiliser la sauvegarde complète pour transmettre un travail ; un export JSON seul ne contient pas les médias.

## Continuité ANGLE MORT

- Marvin conserve ses grillz. Dents inférieures liées à la mâchoire, lèvres libres, pas de plaque dorée rigide. Repos avant la réplique, fermeture après. Regard vers Carla pour le plan prioritaire.
- Ne pas remplacer une voix approuvée par une voix synthétique seulement « ressemblante ». Un nouveau profil ou un clonage reste à valider.
- Les identités, positions, vêtements, accessoires, regards et axes suivent les références de chaque plan. Une modification voulue doit être consignée.
- Les personnages blancs sont des mannequins de mise en scène ; ils ne sont pas des doubles numériques MASTER finalisés.
- Les 150 secondes existantes et les 450 secondes proposées n’ont pas le même statut de production. Une durée planifiée n’est pas une durée de film produite.

## Fin de tâche

Rapporter les plans et révisions modifiés, les nouveaux médias, les exports réellement testés et les décisions restant à prendre. Mettre la mission en `review` si un arbitrage artistique est encore nécessaire. Ne pas affirmer « épisode terminé » sur la base de contrôles automatiques seuls.

## Développement

- Serveur : Python 3.10+, bibliothèque standard ; FFmpeg et Blender exécutés comme processus bornés, sans shell arbitraire.
- Interface : `cd web && npm ci && npm run build`. Le build `web/dist` est livré pour l’utilisation sans Node.
- Vérification : `python -m unittest discover -s tests -v`. Ajouter uniquement des tests qui couvrent un risque concret.
- Aucun secret, média temporaire, jeton, DB utilisateur ou dossier `node_modules` dans Git.
- Ne pas modifier automatiquement les réglages globaux de Claude/Codex. Fournir les commandes de connexion et respecter leur propre mécanisme de confiance.
