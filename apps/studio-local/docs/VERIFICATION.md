# Vérification de la livraison V54

30 novembre 2026. Ce rapport porte sur le logiciel du studio local, ses fichiers et ses intégrations techniques. La validation artistique des épisodes est distincte.

## Résultats observés

| Contrôle | Résultat |
|---|---|
| Tests Python | **19 tests réussis** : 8 backend, 7 pipeline/MCP, 4 sauvegarde/audit |
| Tests de logique de l’interface | **8 tests réussis**, zéro échec |
| TypeScript et build de production | Réussis ; le dossier `web/dist` est livré |
| Distribution extraite dans un nouveau dossier | Contrôle des empreintes, initialisation, HTML/JS/CSS servis, deux exports réels et MCP réussis sans le dépôt de développement |
| Initialisation avec les sources | 20 assets copiés et indexés, environ 47 Mo ; 60 plans et conducteur de 600 s |
| Montage cinéma réel initial | V1 et A1 utilisent le même média V52 de 150 s ; pas de doublage implicite de son |
| Export source réel 16:9 | 2,5 s, 640 × 360, 24 fps, H.264 + AAC stéréo 48 kHz ; décodage complet réussi |
| Export source réel 9:16 | 2,5 s, 360 × 640, 24 fps, H.264 + AAC stéréo 48 kHz ; décodage complet réussi |
| MCP réel | Initialisation stdio, liste de 19 outils, appels HTTP, commandes partagées Claude/Codex et conflit 409 vérifiés |
| Blender via la file locale | Frame Marvin et deux frames drone/véhicule réellement rendues, sorties importées au coffre |
| Projet Blender généré | Nouvelle copie `.blend` réouverte ; 9 scènes, 60 caméras et 60 marqueurs vérifiés |
| Animation native | Véhicule et caméra ont des positions distinctes aux deux extrémités du plan testé |
| Rig de grillz | Grillz inférieurs parentés à la mâchoire, supérieurs à la tête dans le fichier natif |
| Import GLB dans Blender | Véhicule GLB réellement chargé depuis le coffre, nouveau `.blend` produit |
| Conservation des sources | Empreinte de la scène V53 inchangée après les rendus |
| Sauvegarde/restauration | Archive de 47 837 771 octets créée, vérifiée et restaurée ; médias contrôlés par SHA-256 |
| Génération payante | Aucune déclenchée pour cette livraison |

Les exports de test isolent `E01_FINAL_P02`, « Même par les petites rues ? », à partir de la **source V52 existante**. Ils vérifient l’encodage, les plages et le son. Ils ne constituent pas une nouvelle correction de la bouche.

## Ce que les tests couvrent

Les tests backend vérifient la concurrence de deux agents, le refus des écritures périmées, la restauration conservant l’historique, l’immuabilité du coffre, les plages de clips et leur vitesse. Ils contrôlent aussi les tokens/origines/adresses de l’API, les imports et les lectures partielles HTTP 206/416.

Le moteur FFmpeg est vérifié sur de vrais fichiers : couleurs de plans et inserts, fréquences et gains de deux pistes audio, vitesse ×2, trous noirs et silencieux, snapshot indépendante d’une modification ultérieure, proxy, forme d’onde, normalisation et annulation d’un processus réellement démarré.

Les tests de l’interface couvrent le patch des clips sources, le calcul du temps source, les fondus, l’ordre des couches, les états muets, les bornes, le recadrage vertical, la fenêtre de forme d’onde et les déplacements de trajectoires. Ils ne remplacent pas une revue visuelle dans le navigateur d’usage.

Les contrôles MCP portent sur le vrai protocole stdio et ses appels au studio. Une notification ne modifie pas le projet. Un paquet de fournisseur conserve les références, les empreintes, les répliques, les plages et les entrées manquantes. Les coûts, comptes et capacités externes inconnus restent marqués comme inconnus.

## Environnement testé

- Linux, Python 3.12.14.
- Node 24.22.3 pour construire l’interface ; non nécessaire pour utiliser le build livré.
- FFmpeg/ffprobe 7.1.5.
- Blender 4.3.2.
- CLI Codex disponible pour vérifier sa syntaxe MCP.
- Distribution officielle Higgsfield CLI 1.2.2 inspectée temporairement, sans connexion de production ni workspace sélectionné.

Les lanceurs Windows et les chemins de configuration sont fournis, mais **le lancement sur Windows n’a pas été exécuté dans cet environnement Linux**. La version installée de Blender sur la machine utilisateur devra être vérifiée par un court rendu local.

## Limite de vérification du navigateur

L’extension de navigateur de l’utilisateur n’était pas accessible. Le navigateur cloud ne pouvait pas joindre le serveur local de l’environnement d’exécution ; son écran d’erreur ne pouvait ensuite pas être inspecté par la politique de navigation. Aucun contournement de ce blocage n’a été utilisé.

En conséquence, **la revue visuelle et interactive complète reste à effectuer au premier lancement local**. Le build, les calculs de montage, l’API, le MCP, les fichiers rendus et leur décodage ont été testés. La checklist ciblée est dans `web/README.md`.

## Limites fonctionnelles assumées

1. Le moniteur est un aperçu HTML5 temps réel. Le contrôle fin de lèvres et de synchronisation se fait sur un export court rendu. La correction colorimétrique CSS et le limiteur sonore du navigateur ne reproduisent pas exactement FFmpeg.
2. Les mannequins blancs ne sont pas des personnages photoréalistes finalisés. Le rig de bouche ne corrige pas directement les pixels des prises cinéma.
3. Le projet initial contient 150 s de film et 450 s proposées. L’audit signale les plages sans média et les 42 plans supplémentaires sans prise sélectionnée.
4. Les travaux externes passent par un agent réellement connecté. Une mission créée dans le studio ne lance pas un agent à elle seule. La CLI Higgsfield détectée ne prouve pas l’authentification.
5. Le profil de voix Marvin importé est une référence historique en statut `draft`. Le mix approuvé demeure conservé dans V52 ; une piste de parole isolée pour le plan court doit être identifiée ou extraite puis contrôlée.
6. La timeline accepte jusqu’à 1 000 clips et 24 pistes au niveau du schéma. Un export est borné à 128 clips actifs dans sa plage. Les longs montages très denses peuvent être exportés par chapitres.
7. La résolution d’export n’augmente pas la résolution native d’une source. Les sources V52 et leurs défauts connus restent identifiables.

## Preuves conservées

Les fichiers suivants se trouvent dans `docs/evidence/` :

- `integration-report.json` : tests réels média/HTTP/MCP/Blender.
- `pipeline-smoke.json` : scène native, trajectoires, parentage des grillz et conservation de la source.
- `restored-audit.json` : audit après restauration et contrôle des médias.
- `portable-report.json` : démarrage et chaîne média/MCP depuis une copie extraite du pack.
- `qa-marvin-whitebox.png`, `qa-drone-1.png`, `qa-drone-2.png` : rendus de prévisualisation.
- `qa-source-v52-youtube-2_5s.mp4`, `qa-source-v52-tiktok-2_5s.mp4` : extraits source réencodés pour tester la chaîne.

Le contenu des rapports n’est pas une approbation artistique automatique. Les plans cinéma devront être revus avec leurs voix, visages, regards, grillz et raccords avant d’être déclarés terminés.

## Reproduire les contrôles

Depuis la racine du dépôt :

```bash
python -m unittest discover -s apps/studio-local/tests -v
python apps/studio-local/scripts/verify_release.py --workspace /tmp/angle-mort-qa --output-dir /tmp/angle-mort-evidence --blender
```

Puis, dans `apps/studio-local/web` :

```bash
npm ci
npm test
npm run build
```

Utiliser un workspace de test pour reproduire les exports. Les rendus et médias vérifiés ne doivent pas être confondus avec une nouvelle version artistique de l’épisode.
