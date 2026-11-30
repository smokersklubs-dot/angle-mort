# ANGLE MORT — Whitebox Studio **V31** (S08/S09)

**Statut : prévisualisation 3D technique, pas le rendu final de la série.** La V31 ajoute au projet V30 deux véritables **fichiers glTF/GLB articulés** (morph targets et mâchoire), un moteur de retarget facial pour Three.js/WebGL, un import de GLB privés et un diagnostic des deux rangées de grillz de Marvin. **Les GLB fournis sont des silhouettes clay entièrement originales et neutres, PAS les visages MASTER réels des personnages.**

## Démarrage sur PC

Prérequis : Node.js 20+, Python 3 et navigateur moderne ; connexion Internet au premier démarrage pour `npm install` uniquement.

- **Windows** : double-cliquer `LANCER_WINDOWS.bat`.
- **Linux** : `bash LANCER_LINUX.sh`.
- **Manuellement** :

```bash
npm install
npm run vendor:three
npm test
npm start
```

Ouvrir **http://127.0.0.1:8765/**. Ne pas utiliser le protocole `file://` pour ouvrir l'HTML : JavaScript charge les scènes et les GLB par `fetch`. `vendor:three` copie les modules nécessaires pour **Three.js et GLTFLoader** afin que l'application puisse fonctionner hors ligne après installation. Si les modules ne sont pas présents, l'interface utilise son mode de secours **2.5D**, qui ne teste PAS le rendu des GLB.

## Déjà intégré

| Fonction | V31 | Limite |
|---|---|---|
| Durées et scènes S08/S09, Bible V22, noms V26 | Oui | Sources historiques inchangées |
| Timeline 24 ips + dialogues approuvés | Oui | Timecodes détaillés restent à affiner manuellement |
| Deux fichiers GLB techniques | Oui | Visages neutres, aucun visage MASTER modélisé |
| Articulation `Jaw` | Oui, sur les GLB techniques | Rotations génériques, pas de muscles faciaux |
| Six morph targets faciaux | Oui (`jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmile`, `mouthClose`, `mouthStretch`) | Visèmes heuristiques (NON alignement phonétique sur l'audio) |
| Marvin : grillz supérieurs et inférieurs | Deux groupes de géométrie 3D | Placement réel à contrôler après import du vrai modèle |
| Carla : bouche animée sur sa piste | Oui en whitebox et rig technique | Pas de garantie de lipsync dans Higgsfield |
| Import de vrais GLB personnels | Oui, un par personnage, **local et temporaire** | Requiert un GLB avec morph targets, bon axe et unité |
| Contrôle de rig GLB | Oui, canaux + mâchoire + grillz | Ce n'est pas une validation d'identité physique |
| Caméras QA | MASTER, MARVIN_FACE_QA, CARLA_FACE_QA, SPLIT_QA, OVERHEAD | Master canonique de S08 inchangé |
| Export JSON/QA, captures, animatique | Oui | Export vidéo technique, pas un rendu cinéma |

## Remplacer les rigs techniques par les vrais GLB

1. Générer dans un modeleur 3D, Blender, Tripo AI, Meshy ou un autre outil **un modèle fidèle au visage MASTER**, avec plusieurs vues de référence, puis **le retopologiser et le rigger** pour la déformation du visage.
2. Exporter un **`.glb` autonome** (textures et buffers intégrés), **orienté vers +Z, vertical Y, pieds à Y=0**, échelle approximative en mètres. La V31 renormalise automatiquement la taille des personnages.
3. Ajouter un noeud de mâchoire `Jaw` et des morph targets compatibles : au minimum `jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmile`, `mouthClose`, `mouthStretch`. Certains alias ARKit et Oculus (`viseme_aa`, `viseme_PP`, etc.) sont reconnus, mais **le rapport du rig signale les canaux manquants**.
4. Pour Marvin, utiliser des maillages distincts nommés `grillz_upper` et `grillz_lower` ; **le bas doit être enfant de la mâchoire**. On refuse l'affirmation de conformité si l'un manque.
5. Cliquer **MARVIN · IMPORTER UN GLB** ou **CARLA · IMPORTER UN GLB**. L'import reste dans la mémoire du navigateur et **n'est pas envoyé au réseau**.
6. Ouvrir les caméras `MARVIN_FACE_QA`, `CARLA_FACE_QA` puis `SPLIT_QA` ; déplacer le curseur jusqu'aux fenêtres parlées. Vérifier que la bouche du locuteur s'anime et que celle de l'autre reste fermée.
7. Exporter le rapport QA. Le drapeau `facialMasterReady` reste **false** tant que la conformité des véritables visages n'a pas été vérifiée humainement.

Attention : la V31 **n'extrait pas automatiquement la vraie 3D d'un GIF**, ne crée pas un clone facial fidèle sans références multi-vues et n'entraîne pas de modèle de lipsync à partir du son. Les personnages clay fournis servent uniquement à tester la mécanique.

## Visèmes et audio

Le tableau `scenes/S08.json` conserve les quatre plages : Marvin A 3,50–6,74 s ; Carla A 8,10–11,50 s ; Marvin B 12,80–14,37 s ; Carla B 15,20–16,35 s. S09 reprend 17,0 s et ses quatre prises. Utiliser les **bandes approuvées** et non les essais sonores rejetés.

Les visèmes proxy V30/V31 n'ont **pas été calculés à partir des phonèmes français du signal audio**. L'outil propose un éditeur image par image pour les corriger manuellement. Un futur alignement forcé (mots/phonèmes) devra fournir les vraies bornes de chaque son ; une animation d'ouverture seule ne suffit pas à obtenir un lipsync cinéma.

## Tests de vérification

```bash
npm test                   # 28 assertions Node, dont géométrie morphs et sécurité GLB
python3 tools/browser_smoke.py  # Tests UI ; indique si renderer=three ou fallback
python3 tools/validate_rigs.py   # Inspecte réellement les GLB livrés
python3 tools/render_animatic.py --scene S08 --require-three
```

**État des essais réalisés ici** : tests Node et navigateur du mode de secours réussis, validation glTF par parser `trimesh` réussie. Le rendu Three.js réel n'a pas pu être testé dans ce conteneur sans installer le module npm ; aucune affirmation de validation visuelle WebGL n'est faite. `--require-three` refuse l'export fallback.

## Production et confidentialité

- `assets/rigs/*` : **clay technique uniquement**.
- `assets-private/` : emplacement réservé à tes véritables GLB et voix, exclu des archives publiques par conception. Import par sélecteur local recommandé.
- Déploiement **localhost uniquement** ; pas de GitHub, Vercel, Higgsfield, ni transfert de visages à l'exécution.
- Aucun nouveau rendu Higgsfield ni dépense vidéo lancé par cette V31.
- Les vidéos S08 précédemment générées ne sont **pas automatiquement corrigées** par ce logiciel. Il faut utiliser les exports whitebox pour guider une nouvelle prise puis vérifier manuellement les lèvres des **deux** acteurs.
