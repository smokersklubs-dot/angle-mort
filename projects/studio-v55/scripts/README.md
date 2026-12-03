# Générer le classeur de contrôle V55

`build_workbook.mjs` reproduit le classeur à partir de
`projects/studio-v55/content/revision-v55.json` et de la réponse HeyGen conservée
dans `episodes/ep01/versions/v55/carla_synthesis.json`. Les références et les
sept médias décrits dans la révision doivent être présents dans le dépôt. Le
script vérifie les empreintes des cinq WAV Carla et des deux exports vidéo.

## Prérequis

Ce script de production utilise le **runtime primaire Codex** et la bibliothèque
**`@oai/artifact-tool`** fournie par ce runtime. Il requiert également les outils
de la compétence **Spreadsheets** (`container_tools`). Ces composants ne sont
pas des dépendances de l’interface du studio. Le script n’installe aucun paquet.

L’environnement doit fournir ces quatre variables :

| Variable | Contenu |
| --- | --- |
| `CODEX_PRIMARY_RUNTIME_NODE` | Exécutable Node du runtime primaire |
| `CODEX_PRIMARY_RUNTIME_NODE_MODULES` | Répertoire des modules de ce runtime, contenant `@oai/artifact-tool` |
| `CODEX_PRIMARY_RUNTIME_PYTHON` | Exécutable Python du runtime primaire |
| `SPREADSHEET_SKILL_ROOT` | Répertoire de la compétence Spreadsheets, contenant `container_tools` |

Le générateur déduit la racine du dépôt de son propre emplacement avec
`import.meta.url`. Il fonctionne quel que soit le répertoire courant. Il crée
son espace de travail dans le répertoire temporaire du système, avec un lien
vers les modules du runtime ; il ne crée pas de `node_modules` dans le dépôt.

## Exécution

Depuis la racine du dépôt, après configuration des variables :

```bash
pwd -P
"$CODEX_PRIMARY_RUNTIME_NODE" projects/studio-v55/scripts/build_workbook.mjs
```

Un chemin de révision peut être fourni en argument ; les chemins relatifs sont
résolus par rapport à la racine du dépôt. Le générateur est destiné à la V55 et
contrôle les comptes attendus de cette révision.

```bash
"$CODEX_PRIMARY_RUNTIME_NODE" projects/studio-v55/scripts/build_workbook.mjs --help
```

## Résultats et vérification

Le script écrit :

- `projects/studio-v55/outputs/ANGLE_MORT_DIALOGUES_VOIX_V55.xlsx`
- `projects/studio-v55/outputs/WORKBOOK_V55_QA.json`

Il recalcule les formules, vérifie le fichier sauvegardé, contrôle les totaux,
les références, la structure XML et le style. Il teste la propagation d’une
cible de parole modifiée et d’un statut Carla partiel, puis restaure les valeurs.
Les huit aperçus et les diagnostics intermédiaires restent dans le répertoire
temporaire indiqué à la fin de l’exécution.

**Une nouvelle exécution remplace le classeur et remet la revue visuelle du
rapport QA à l’état « pending ».** Relire les nouveaux aperçus avant d’attester
cette revue. Le rapport livré avec la V55 décrit les vérifications déjà réalisées
sur le classeur figé. Aucun contrôle dans Excel natif n’est revendiqué.

Les textes et leurs comptes sont un relevé de la révision JSON. Après une
réécriture, régénérer le classeur pour actualiser les comptes de mots. Les cibles
de timing et les états de contrôle modifiables dans Excel alimentent les totaux
et les statuts par formules.
