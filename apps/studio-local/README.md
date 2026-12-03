# ANGLE MORT — Studio cinéma local V54

Montage local, bibliothèque de médias, plateau Three.js, scènes Blender, historique et serveur MCP commun à Claude Code et Codex. L’interface est en français. Le logiciel est livré avec son build : **Node n’est pas nécessaire pour l’utiliser**.

Cette livraison reprend le conducteur de **60 plans / 600 secondes**, les **7 décors**, les quatre personnages de la maquette et le montage V52 de **150 secondes** avec son audio. Les 450 secondes de suite restent des plans proposés, sans prises cinéma produites. Le studio ne déclare pas les défauts de bouche corrigés par le seul fait qu’un rig fonctionne.

## Projet V55 — nouvelle Carla et échanges enrichis

La [révision de contenu V55](../../projects/studio-v55/README.md) utilise ce même logiciel avec les cinq prises Carla Studio réellement intégrées dans un film de travail et les 103 répliques de la suite. À la racine du dépôt, ouvrir **`DEMARRER_STUDIO_V55.cmd`** ou lancer **`sh START_STUDIO_V55.sh`**. Ce lancement prépare une copie séparée, `workspace-v55`, et conserve les montages précédents. Les instructions ci-dessous restent celles du studio de base V54.

## Démarrer

### Windows

1. Extraire entièrement le pack, ou récupérer le dépôt avec les dossiers de production indiqués plus bas.
2. Disposer de **Python 3.10+**. Pour monter et exporter, installer **FFmpeg et ffprobe**. Pour les rendus 3D, installer **Blender**.
3. Ouvrir `DEMARRER_STUDIO_LOCAL.cmd` à la racine du pack, ou `DEMARRER_STUDIO.cmd` dans ce dossier.
4. Le navigateur ouvre `http://127.0.0.1:8765`. Garder la fenêtre du serveur ouverte pendant le travail.

Le lancement direct équivalent est :

```powershell
py -3 apps/studio-local/studio.py serve --open
```

Pour choisir un dossier de données et un port :

```powershell
py -3 apps/studio-local/studio.py serve --workspace "D:\AngleMort\Travail" --port 8765 --open
```

Si Blender ou FFmpeg ne sont pas dans le PATH, indiquer leurs **vrais chemins installés** dans le terminal qui lancera le studio :

```powershell
$env:ANGLE_MORT_BLENDER = "C:\chemin-reel\blender.exe"
$env:ANGLE_MORT_FFMPEG = "C:\chemin-reel\ffmpeg.exe"
$env:ANGLE_MORT_FFPROBE = "C:\chemin-reel\ffprobe.exe"
```

Ces exemples de chemins sont à remplacer. Le studio n’installe pas silencieusement les logiciels ni les comptes de l’utilisateur. Le lanceur `.cmd` évite d’avoir à changer une politique PowerShell pour démarrer.

### Linux et macOS

```bash
sh apps/studio-local/start-studio.sh
```

Ou, pour choisir les données :

```bash
python3 apps/studio-local/studio.py serve --workspace "$PWD/mon-travail" --open
```

Le serveur écoute uniquement en local. Il ne faut pas l’exposer à Internet ni l’utiliser comme un service partagé sur le réseau.

## Ce qui fonctionne dans cette base

| Fonction | Portée de la V54 |
|---|---|
| Médias | Import par fichier ou chemin local, copie dans le coffre, SHA-256, inspection FFprobe, lecture par plages HTTP |
| Montage | Pistes vidéo et audio, placement, trim, division, vitesse, gain, mute, fondus de bord, recadrage |
| Lecture | Lecteur du montage et audition des pistes ; export court pour vérifier le résultat encodé |
| Export | FFmpeg : prévisualisation, 16:9 et 9:16, plage choisie, H.264 + AAC, média résultat réimporté |
| Son | Génération de forme d’onde, proxy vidéo, normalisation d’une source audio, mix des pistes |
| Plateau | Modèles GLB existants, vues libre/caméra/carte, placements, regards, propriétés de caméra |
| Drone et objets | Presets caméra modifiables, objets/véhicules du plan et clés de trajectoire ; prévisualisation à contrôler |
| Blender | Rendu d’une frame du plan et nouvelle copie `.blend` du projet, via script livré et paramètres JSON |
| Prises | Variantes par plan, checklist de revue, choix de prise, conservation de l’original |
| Dialogue et voix | Répliques rattachées aux plans, profils et références vocales, statuts de validation |
| Agents | 19 outils MCP stdio lisant et modifiant le même projet que l’interface |
| Missions | Consignes attribuées à Claude/Codex, plans concernés, suivi et résultat |
| Historique | Révisions SQLite, contrôle de conflits, restauration créant une nouvelle révision |
| Sauvegarde | Archive complète de la DB et du coffre, vérification des empreintes, restauration dans un nouveau dossier |
| Higgsfield | Paquet de plan, détection de CLI et guide officiel ; la connexion et les générations passent par l’agent local authentifié |

**Limites à connaître :** cette version constitue un premier studio utilisable et extensible. Les outils avancés de rotoscopie, suivi, étalonnage avec scopes, simulation de véhicule, animation faciale photoréaliste et synchronisation labiale IA automatique ne sont pas livrés comme fonctions achevées. Les comparaisons de prises et contrôles de bouche demandent une revue humaine. Le moteur d’export accepte jusqu’à 128 clips actifs dans une plage ; pour un montage plus dense, travailler par chapitre et réimporter les masters intermédiaires.

La lecture navigateur reste une prévisualisation. Le fichier encodé sert de référence pour valider précisément les fondus, les traitements et le mix. Les profils export YouTube et TikTok utilisent par défaut 1920 × 1080 et 1080 × 1920, sans prétendre recréer des détails absents des sources. Le test de livraison utilise de plus petites résolutions pour contrôler la chaîne rapidement.

## Premier travail : le plan Marvin

1. Choisir `E01_FINAL_P02`, « Même par les petites rues ? », à 110,125 s dans la référence.
2. Consulter le plan, son MASTER et le son conservé dans le montage V52. La plage utile fait 60 frames à 24 fps, soit 2,5 s.
3. Préparer le paquet du plan et la consigne de correction. La maquette doit servir à contrôler l’axe, le regard et le placement.
4. Faire produire une nouvelle prise par un moteur réellement connecté, ou travailler le plan dans Blender/compositing selon le niveau de contrôle retenu.
5. Importer le résultat, vérifier le repos avant la phrase, la fermeture après, les lèvres, la mandibule et les grillz. Comparer à l’original avec le son approuvé.
6. Sélectionner la prise retenue **puis remplacer explicitement la portion correspondante du montage**. Les deux opérations sont distinctes.
7. Exporter une courte plage et la relire avant d’étendre la reprise au bloc final.

La génération externe n’a pas été déclenchée pour fabriquer cette version du logiciel. Les petits clips produits dans les preuves de test sont des réencodages de la source V52, pas une nouvelle correction de bouche.

## Brancher Claude Code et Codex

Lancer d’abord le studio, puis connecter le MCP avec le chemin absolu réel :

```bash
claude mcp add --transport stdio angle-mort-local -- python /chemin/absolu/angle-mort/apps/studio-local/studio.py mcp --url http://127.0.0.1:8765
codex mcp add angle-mort-local -- python /chemin/absolu/angle-mort/apps/studio-local/studio.py mcp --url http://127.0.0.1:8765
```

Sur Windows, utiliser `py -3` ou le chemin exact de `python.exe` selon l’installation. Les commandes et exemples complets sont dans [INTEGRATIONS.md](docs/INTEGRATIONS.md).

Exemple de consigne :

> Utilise angle-mort-local. Lis le projet et les missions. Sur le plan E01_FINAL_P02, prépare une nouvelle prise de « Même par les petites rues ? » en conservant le MASTER, la voix et le regard vers Carla. Vérifie les médias nécessaires et les capacités du fournisseur connecté. N’intègre aucune prise avant la comparaison. Inscris tes modifications avec ton acteur et la révision courante.

Créer une mission dans l’interface ne lance pas tout seul Claude ou Codex. Une fois l’agent connecté, lui demander de lire ses missions et de les traiter. Cette séparation rend visible la différence entre le travail demandé, le travail exécuté et le résultat validé.

## Higgsfield

La voie officielle pour un agent de code utilise :

```bash
npm i -g @higgsfield/cli
higgsfield auth login
npx skills add higgsfield-ai/skills
```

Suivre ensuite le guide d’intégration pour vérifier le compte, le workspace, les capacités et les crédits. La connexion présente dans ChatGPT ne vaut pas connexion sur cet ordinateur. Le paquet local n’inclut aucun secret ni jeton.

Le choix MAGI-2 reste une préférence à tester si le compte l’expose. La V54 ne promet ni sa disponibilité, ni un tarif inférieur, ni un résultat égal sur la bouche. Comparer un même plan avant de choisir un moteur pour toute la suite.

## Diagnostics, contrôles et sauvegarde

```bash
python apps/studio-local/studio.py doctor
python apps/studio-local/scripts/audit_project.py --workspace /chemin/du/travail --verify-hashes
python apps/studio-local/scripts/backup_workspace.py create --workspace /chemin/du/travail --output /chemin/sauvegarde-001.zip
python apps/studio-local/scripts/backup_workspace.py verify /chemin/sauvegarde-001.zip
python apps/studio-local/scripts/backup_workspace.py restore /chemin/sauvegarde-001.zip --workspace /chemin/nouveau-travail
```

La sauvegarde comprend SQLite, les médias importés et un snapshot lisible. Elle n’écrase jamais un dossier de travail existant. Les caches temporaires et fichiers incomplets de jobs ne sont pas nécessaires à la restauration ; les sorties terminées et importées dans le coffre sont conservées.

Pour arrêter le studio, utiliser `Ctrl+C` dans sa fenêtre. Les travaux encore en cours seront arrêtés ; les jobs interrompus sont signalés et peuvent être relancés. Un travail ne reprend pas au milieu d’un encodage.

## Code et données

Le dossier de données par défaut est `apps/studio-local/workspace-local/`, ignoré par Git. Il contient `studio.sqlite3`, `media/`, `jobs/` et `snapshots/`. Les médias originaux du dépôt restent des références ; le travail courant est copié dans le coffre.

La distribution portable garde les chemins de dépôt nécessaires. Ne déplacer pas seulement le dossier `apps/studio-local` : les modèles et les références se trouvent aussi dans :

```text
projects/studio-v53/content/
projects/studio-v53/blender/
web/studio-v53/public/
episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4
assets/characters/marvin/references/
```

Ces chemins sont décrits comme fichiers et dossiers, pas comme un schéma de fonctionnement. Le pack rassemble le sous-ensemble utile ; GitHub conserve également les archives historiques complètes du projet.

## Développer et vérifier

```bash
cd apps/studio-local/web
npm ci
npm run build
```

Depuis la racine du dépôt :

```bash
python -m unittest discover -s apps/studio-local/tests -v
python apps/studio-local/scripts/verify_release.py --workspace /tmp/angle-mort-qa --output-dir /tmp/angle-mort-evidence --blender
```

Le second test utilise les vrais médias et crée un workspace de test. Il vérifie HTTP, MCP, les exports audio/vidéo et, avec `--blender`, un rendu 3D. Ne pas l’utiliser comme une commande de validation artistique du film.

## Documentation

- [STUDIO_COMPLET.md](docs/STUDIO_COMPLET.md) — produit, architecture, tous les ateliers et ordre d’évolution.
- [INTEGRATIONS.md](docs/INTEGRATIONS.md) — Claude, Codex, MCP, Higgsfield et Blender.
- [CONTRACT.md](docs/CONTRACT.md) — API, objets et commandes.
- [VERIFICATION.md](docs/VERIFICATION.md) — résultats réels, environnement testé et limites.
- [AGENTS.md](AGENTS.md) — règles communes de pilotage et de continuité.

Sources officielles d’installation : [Python](https://www.python.org/downloads/), [FFmpeg](https://ffmpeg.org/download.html), [Blender](https://www.blender.org/download/), [Higgsfield CLI](https://higgsfield.ai/CLI).
