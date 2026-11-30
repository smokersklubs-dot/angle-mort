# ANGLE MORT — Studio V53

Studio de préparation du cycle « À sec » : 600 secondes, 4 parties, 60 segments. Les 150 premières secondes référencent le montage cinéma V52 ; les 450 suivantes sont 42 propositions de plans. Ce projet ne prétend pas livrer dix minutes de cinéma terminées.

## Ouvrir

Studio privé publié : https://angle-mort-controle-marvin-v50.guccimex.chatgpt.site

- `app/studio.tsx` : plateau, découpage, références, caméra, placement, prompts et prises.
- `viewer/stage.js` : Three.js r170 / WebGL ; moteur SVG compatible si WebGL indisponible, clairement signalé.
- `public/models/` : vrais GLB exportés de Blender, mètres Y-up.
- `data/project.json` : conducteur commun, 24 i/s, 14 400 images.
- `lib/` et `app/api/` : sauvegarde D1 par identité Sites, contrôle des révisions, validation des entrées.
- `app/mcp/` : serveur MCP du studio, cinq outils.
- `public/legacy/` : ancien contrôle V50 conservé.
- `public/downloads/` : Blender et documents de préparation.

## Préparer un plan

Choisir un plan, explorer le plateau, ajuster la caméra ou les personnages, puis enregistrer. Les formats 16:9 et 9:16 utilisent le même angle vertical et des cadres horizontaux différents. Le paquet ZIP d’un plan contient la consigne, le JSON caméra, le plan, les contraintes, les références disponibles et une capture de composition.

Les fichiers Blender sont la source de géométrie. Les mannequins blancs ne sont pas les identités MASTER. L’animation de bouche indique une fenêtre de parole ; elle ne constitue pas un alignement phonétique sur la voix approuvée.

## MCP

Le Site expose `POST /mcp`, MCP 2026-07-28 et initialisation compatible :

- `get_project`
- `list_shots`
- `get_shot_package`
- `update_shot`
- `record_take`

Sites gère l’authentification du connecteur ; les données restent rattachées à l’identité du visiteur. Le serveur ne détient pas de clé Higgsfield. Un agent connecté au studio et à Higgsfield peut préparer une génération ; aucun crédit n’est utilisé par l’ouverture du studio ou l’export d’un paquet. L’API Higgsfield intégrée à une page serait une autre configuration et une autre facturation.

## Développement

Node 22.13+ ; utiliser le profil et les scripts Sites conservés. `npm run install:ci`, `npm run dev`, `npm run build`. En environnement Sites géré, utiliser `sites-preview start <checkout>` conformément à la skill Sites.

Le manifeste `.openai/hosting.json` réutilise le projet existant, demande D1 `DB` et la capacité `mcp`. Générer les migrations avec `npm run db:generate`. Le déploiement applique les migrations ; ne jamais créer de tables pendant les requêtes.

Tests ciblés : `node --import tsx --test lib/backend.test.ts` si tsx est disponible ; `node lib/integration-worker.mjs` après build pour le Worker et une D1 éphémère. Le rapport de vérification décrit la voie effectivement utilisée.

## Statuts

Les nouveaux textes restent proposés et leur audio est nul. Une prise reçue est « à contrôler », jamais automatiquement approuvée. Les timecodes, sources et dialogues du conducteur sont conservés par le serveur. Les modifications de mise en scène restent séparées des médias V52.

La connexion locale de Blender par MCP n’est pas installée par ce projet. Le transfert de mise en scène utilise le JSON commun et le script de réimport livré avec le `.blend`.
