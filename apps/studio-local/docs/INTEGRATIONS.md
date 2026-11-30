# Claude Code, Codex, Blender et Higgsfield

Le studio local est le dossier de travail commun : les agents utilisent la même API, les mêmes médias et les mêmes révisions que l’interface. Blender produit une prévisualisation ou un fichier de scène éditable. Higgsfield reçoit ensuite un paquet de plan préparé et contrôlé. La connexion à un fournisseur et la validation d’un plan cinéma restent des étapes distinctes.

## 1. Démarrer le studio sur sa machine

Depuis `apps/studio-local` :

```bash
python3 studio.py doctor
python3 studio.py serve --workspace /chemin/vers/mes-projets/angle-mort --port 8765 --open
```

Le serveur écoute sur `http://127.0.0.1:8765`. Il doit rester ouvert pendant le travail des agents. Une autre fenêtre de terminal peut lancer Claude Code ou Codex. L’application Web doit avoir été construite selon le README principal. `doctor` distingue les programmes trouvés et absents. Détecter la CLI Higgsfield ne prouve pas une connexion à un compte.

Variables facultatives, quand les programmes ne sont pas dans le PATH : `ANGLE_MORT_BLENDER`, `ANGLE_MORT_FFMPEG`, `ANGLE_MORT_FFPROBE`, `ANGLE_MORT_HIGGSFIELD`. Leur valeur est le chemin de l’exécutable, pas une commande avec des arguments.

Ne pas lancer deux serveurs sur le même dossier de travail. Les agents lancent seulement leur pont MCP vers le serveur existant. Ce choix évite que plusieurs processus tentent d’exécuter la même file de rendus.

## 2. Relier Claude Code et Codex au studio

Remplacer le chemin ci-dessous par le chemin absolu de `studio.py` sur sa machine.

### Claude Code

Depuis la racine du projet :

```bash
claude mcp add --transport stdio --scope project angle-mort-local -- python3 /chemin/angle-mort/apps/studio-local/studio.py mcp --url http://127.0.0.1:8765
claude mcp get angle-mort-local
```

La configuration de projet peut aussi être partagée avec ce contenu `mcpServers` :

```json
{
  "mcpServers": {
    "angle-mort-local": {
      "type": "stdio",
      "command": "python3",
      "args": ["/chemin/angle-mort/apps/studio-local/studio.py", "mcp", "--url", "http://127.0.0.1:8765"]
    }
  }
}
```

Claude Code gère ses propres autorisations de projet lors du premier chargement. Les détails et la syntaxe proviennent de la [documentation officielle MCP de Claude Code](https://code.claude.com/docs/en/mcp).

### Codex

```bash
codex mcp add angle-mort-local -- python3 /chemin/angle-mort/apps/studio-local/studio.py mcp --url http://127.0.0.1:8765
codex mcp get angle-mort-local
codex mcp list
```

Cette syntaxe a été vérifiée avec `codex mcp add --help` dans l’environnement de développement. Un chemin absolu évite de dépendre du dossier courant de l’agent. Sous Windows, utiliser `python` et un chemin absolu Windows correctement cité. Claude et Codex peuvent être connectés en même temps.

### Premier échange utile

Demander à l’agent :

> Lis get_project et studio_audit. Ouvre E01_FINAL_P02 et prépare son paquet de génération. Conserve la réplique « Même par les petites rues ? », les références MASTER et le son approuvé. Signale les éléments réellement manquants. N’appelle pas de génération payante tant que le modèle, ses entrées et son allocation de crédits ne sont pas définis.

L’agent doit lire la révision actuelle, modifier un objet précis avec cette révision et relire le résultat. Un conflit HTTP 409 signifie qu’une autre action a changé le projet : relire avant de décider comment appliquer sa correction. Restaurer une révision ajoute une nouvelle révision, sans effacer l’historique.

### Les 19 outils MCP disponibles

| Groupe | Outils | Comportement |
|---|---|---|
| Projet et plans | `get_project`, `list_shots`, `get_shot`, `get_shot_package` | Lecture limitée au projet ou au plan demandé ; listes paginées |
| Médias et montage | `list_media`, `get_timeline`, `import_media`, `apply_command` | Import dans un coffre immuable ; changements versionnés |
| Caméras et rendu | `set_camera_preset`, `queue_job`, `list_jobs`, `cancel_job` | Vrais jobs FFmpeg/Blender et annulation de processus |
| Historique | `list_revisions`, `get_revision_shot`, `restore_revision` | Lecture historique et restauration sans destruction |
| Direction | `list_missions`, `create_mission` | Instructions datées et assignées ; créer une mission ne lance pas un autre agent |
| Contrôle | `diagnostics`, `studio_audit` | Programmes disponibles, couverture cinéma, références, voix, prises et contrôles manuels |

Le pont utilise JSON-RPC par lignes sur stdio. Les notifications n’exécutent aucune mutation. Les entrées ont des schémas ; les listes sont limitées à 100 éléments par page. Les commandes acceptées sont décrites dans `CONTRACT.md`. Aucun outil ne permet d’exécuter du Python, un shell ou un script Blender envoyé dans un prompt.

## 3. Blender : une vraie scène native, une nouvelle copie par job

Le worker charge `projects/studio-v53/blender/ANGLE_MORT_STUDIO_V53.blend` avec l’exécution automatique désactivée. Il conserve les décors natifs et applique le JSON figé de la révision demandée : acteurs, positions, poses debout/assises, regards, caméra, animation et accessoires. Il utilise uniquement le script livré dans `scripts/blender_worker.py` et le constructeur V53 du dépôt. Le fichier source n’est jamais la destination d’un job.

Les deux tâches disponibles sont :

```json
{"type":"blender_frame","shotId":"E01_FINAL_P02","frame":0,"width":960,"height":540,"expectedRevision":3}
```

```json
{"type":"blender_project","expectedRevision":3}
```

La première rend une image PNG au frame **local** demandé. La seconde produit une nouvelle copie `.blend` avec les 60 caméras de la timeline courante, ses marqueurs et ses neuf scènes natives. Chaque résultat est importé comme asset et peut être retrouvé dans `outputAssets` du job. Les rapports de rendu sont conservés près des fichiers temporaires sous `workspace/jobs/<jobId>`.

Les coordonnées d’auteur restent celles de Three.js : mètres, axe Y vertical. Blender reçoit `(x, -z, y)`. Les positions des sept plateaux natifs sont décalées de 90 m en X pour l’organisation ; ce décalage n’est pas à ajouter dans l’éditeur. Les frames JSON sont des intervalles `[début, fin)` ; le premier frame Blender est `début + 1`.

### Mouvements éditables

| Preset | Paramètres | Résultat |
|---|---|---|
| `locked` | Aucun | Caméra fixe, keyframes retirées |
| `drone_reveal` | `lift`, `distance` en mètres | Montée et recul en gardant la cible |
| `drone_orbit` | `radius`, `height`, `angleDegrees` | Arc autour de la cible, échantillonné en clés modifiables |
| `dolly_in` | `distance` | Approche de la cible sans la traverser |
| `follow_vehicle` | `propId`, `offset:[x,y,z]`, `height` | Caméra et regard suivant la trajectoire d’un véhicule |

Le navigateur et Blender lisent les mêmes `camera.keyframes` : `{frame,position,target,focalMm}`. Blender interpole les cibles et les focales, pas seulement la position. Pour un véhicule, ajouter un prop de type `vehicle` et ses clés de position. Un GLB importé dans le coffre peut remplacer sa géométrie blanche. Le GLB doit contenir ses textures et buffers ; le worker refuse les références externes et les fichiers situés hors du coffre.

Pour le pilotage JSON avancé, un acteur peut recevoir `mouthKeyframes:[{frame,amount,pucker}]` et `jointOverrides:{Head:[x,y,z],...}`. `amount` est une ouverture relative ; les rotations de joints sont en radians dans la convention Three.js. Cela sert au contrôle technique. La courbe procédurale de bouche héritée de V53 et une courbe manuelle ne sont pas un alignement phonétique approuvé. Le rendu conserve explicitement ce statut dans la scène et dans son rapport.

Le rendu portable utilise Cycles CPU, 64 samples, sans dépendance au débruitage OpenImageDenoise. Une image blanche ne remplace ni le visage MASTER ni un plan cinéma corrigé.

## 4. Higgsfield : connecter son propre compte local

Les instructions officielles actuelles pour les agents de code recommandent la CLI et les skills compagnon. Sur la machine qui exécutera Claude/Codex :

```bash
npm i -g @higgsfield/cli
higgsfield auth login
higgsfield workspace list
higgsfield workspace set <workspace_id>
higgsfield account status --json
```

Le navigateur de connexion OAuth demande l’intervention de l’utilisateur. Le studio ne récupère pas une session ChatGPT et n’enregistre pas de jeton dans le projet. Si la CLI affiche « No workspace selected », sélectionner explicitement le workspace de facturation voulu. Ne jamais utiliser `higgsfield auth token` dans un journal partagé.

Les skills officiels sont facultatifs :

```bash
npx skills add higgsfield-ai/skills
```

Leur installation se fait dans l’environnement local choisi par l’utilisateur. Aucun skill personnel ChatGPT n’est créé par ce projet. Voir les [instructions CLI officielles](https://higgsfield.ai/CLI), le [guide des intégrations](https://higgsfield.ai/enterprise-help-center/platform/integrations) et le [dépôt de la CLI](https://github.com/higgsfield-ai/cli).

L’autre connexion possible est le MCP externe Higgsfield, à `https://mcp.higgsfield.ai/mcp`. Il est distinct du MCP local `angle-mort-local` : l’un monte et contrôle le projet, l’autre communique avec le fournisseur. Les deux peuvent être utilisés par le même agent. Le guide Higgsfield explique l’authentification ; le compte et le workspace doivent être vérifiés avant une génération.

### Ce qui a été réellement vérifié pour ce projet

La CLI officielle **1.2.2**, binaire du 16 octobre 2026, a été récupérée temporairement depuis sa distribution officielle et son SHA-256 comparé au manifeste npm. Ses aides `generate create`, `generate cost`, `account`, `workspace`, `model` et `generate get` ont été lues. Aucun modèle n’a été généré. L’environnement de développement ne disposait pas d’un workspace sélectionné : aucune authentification opérationnelle ni aucun solde n’est prétendu.

La préparation locale peut être utilisée sans compte :

```bash
python3 scripts/provider_packet.py export --shot E01_FINAL_P02 --out /chemin/paquets/marvin-r003
python3 scripts/provider_packet.py status
python3 scripts/provider_packet.py catalog
python3 scripts/provider_packet.py model kling3_0
```

Le paquet contient `package.json`, `shot.json`, `camera.json` et `prompt.md`, avec l’ID du plan, la révision, un hash de snapshot, les références locales et leurs empreintes, les dialogues, la caméra, les voix et les contrôles à faire. Les médias ne sont pas envoyés par l’export du paquet. Un chemin `/media/...` n’est pas une URL publique utilisable directement par Higgsfield.

Une réplique conservée dans le mix V52 est indiquée comme **audio approuvé à extraire du montage**, tant qu’aucun stem de voix isolé n’a été associé. Le paquet n’invente pas un fichier de voix absent. Les fenêtres du montage source sont indiquées pour éviter d’envoyer tout l’épisode lorsqu’un court extrait suffit.

### Préparer une commande concrète sans la lancer

Le helper `build_cli_generation_plan` produit des listes d’arguments, vérifie les hashes des médias et ne lance aucune commande. Deux profils sont documentés et contrôlés localement : `kling3_0` et `seedance_2_0`. Ce choix fournit une base vérifiable, pas un classement des modèles. Les autres modèles passent par la lecture de leur schéma vivant avec la CLI ou le MCP officiel.

Exemple `params.json` :

```json
{"duration":5,"aspect_ratio":"16:9","mode":"pro","sound":"off"}
```

Exemple `media.json`, avec un ID réel du coffre :

```json
{"start-image":["ID_ASSET_IMAGE_REFERENCE"]}
```

```bash
python3 scripts/provider_packet.py plan --shot E01_FINAL_P02 --model kling3_0 --params params.json --media media.json --workspace /chemin/vers/mes-projets/angle-mort --out /chemin/paquets/plan-kling-r003.json
```

Le fichier contient `accountCheckCommand`, `catalogCheckCommand`, `costCommand` et `submitCommand`. Il reste `executed:false`, avec coût et allocation vides. L’agent connecté doit vérifier le schéma vivant, le compte, le workspace, les entrées, puis obtenir le coût exact avant d’exécuter la soumission dans le budget autorisé. Les commandes `generate cost` avec des chemins médias locaux **téléversent automatiquement ces fichiers**, selon l’aide officielle : une estimation n’est donc pas nécessairement une opération locale.

Le souhait d’utiliser MAGI-2 reste inscrit dans le paquet. Sa présence, son prix actuel et l’équivalence de rendu ne sont pas présumés : il n’apparaissait pas dans le catalogue statique `MODELS.md` consulté le 30 novembre 2026. Vérifier le catalogue du compte connecté et comparer un extrait de Marvin avant tout remplacement de modèle.

Les appels CLI/MCP utilisent les crédits du workspace sélectionné. Ne pas traiter une formule Web illimitée comme un quota CLI illimité. Les règles actuelles sont décrites dans le [guide officiel des crédits et intégrations](https://higgsfield.ai/enterprise-help-center/platform/integrations).

### Réception d’une prise

Conserver l’ID du job fournisseur, son modèle, ses paramètres, le coût annoncé, la révision et les références utilisées. Télécharger le résultat sur sa machine, l’importer avec `import_media`, puis exécuter `take.add` avec un statut `received`. Effectuer la revue MASTER, bouche/grillz, regard, raccords, son et lecture avant `take.select`. Une prise sélectionnée doit être placée ou substituée dans la timeline pour apparaître dans un export ; la sélection seule ne constitue pas un montage final.

## 5. Contrôler et reprendre à tout moment

Les missions consignent les directions artistiques. Les révisions permettent de revenir à un état entier du projet. Les prises rejetées et les médias immuables restent disponibles. Les jobs réussis ont le statut `completed` ; un job en attente ou un paquet préparé n’est jamais annoncé comme un film livré.

Pour sauvegarder la vraie base SQLite et le coffre média :

```bash
python3 scripts/backup_workspace.py create --workspace /chemin/vers/mes-projets/angle-mort --output /chemin/sauvegardes/angle-mort-r003.zip
python3 scripts/backup_workspace.py verify /chemin/sauvegardes/angle-mort-r003.zip
python3 scripts/backup_workspace.py restore /chemin/sauvegardes/angle-mort-r003.zip --workspace /chemin/vers/projet-restaure
```

La restauration exige un dossier nouveau ou vide. Les sauvegardes ne sont pas des clés de connexion fournisseur et n’incluent pas les sessions OAuth.

## 6. Vérifications reproductibles

```bash
python3 -m unittest discover -s tests -p test_pipeline.py -v
python3 tests/blender_smoke.py --workspace /tmp/angle-mort-test-blender-neuf
```

Le premier vérifie le protocole MCP réel en subprocess, la route de job, les conflits de révision, l’absence de mutations par notification, les paquets et les références hachées. Le second lance le vrai serveur HTTP, écrit une trajectoire de véhicule et une orbite de drone via MCP, rend deux frames différents puis sauvegarde un `.blend` indépendant. Il contrôle que la source native reste inchangée. Il exige Blender et un dossier neuf ; il ne fait aucun appel payant.
