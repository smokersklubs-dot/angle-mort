# ANGLE MORT — Contraintes pour l’audit Three.js

29 novembre 2026. Lecture seule des sources historiques. La Bible V48 n’a pas été modifiée.

## Priorité : bouche et grillz de Marvin

**Marvin est PERS-001, anciennement Jo.** Le canon récent demande des **grillz en or poli, haut et bas, sans pierres**, portés pendant les dialogues, les sourires et la colère. Aucun nombre de dents, numéro dentaire ou modèle anatomique précis n’est spécifié. Le port permanent ne signifie pas que toutes les dents doivent rester exposées : le repos hors réplique et les fermetures labiales sont également documentés.

Sources : `V47_07_VOIX_MASTER!A2:H7`, `AM_V19_ACCESSOIRES!A9:D11`, `AM_V19_VISUELS!A5:D6`, `AM_V22_GUIDELINES!B11:E12` et `V47_02_DIALOGUES!K7:K15` dans la Bible V48.

Le protocole V32 et le rapport V33 retrouvés imposent **grillz_upper sous Head/crâne et grillz_lower sous Jaw**, un pivot mandibulaire, des mâchoires séparées, et des poses distinctes de bouche. Ils demandent aussi qu’aucune dent blanche ne traverse les grillz. Les candidats Tripo V33 sont explicitement refusés comme MASTER 3D : aucun morph target facial ni skin. Les fichiers originaux de ces deux rapports sont conservés dans `source_reports/`.

**Conflit historique résolu :** les anciens onglets génériques `01_IDENTITE_MASTER`, `13_PROMPT_LOCK` et `36_QA_EXPORT` parlent d’une dent supérieure or et interdisent les grillz. Ces règles ne doivent pas être réappliquées à Marvin : les décisions V19/V22 et les avenants V47/V48 disent le contraire.

## Décor et caméras existants retrouvés

Le ZIP WebGL V46 cité dans `V47_10_ASSETS_LIENS!A7:D7` a été récupéré et extrait intact dans `v46_original/`. Il contient `index.html`, Three.js local, `CONDUCTEUR.json`, les 14 vues, l’extrait V45 et deux images nommées `MARVIN_MASTER_APPROUVE.png` et `CARLA_REFERENCE_APPROUVEE.png`.

Les trois caméras historiques sont : ensemble `[5, 3.3, 8.8]`, FOV 36° ; Marvin `[2.1, 2.7, 1.75]`, FOV 26° ; Carla `[-0.82, 2.65, 1.55]`, FOV 27°. Les acteurs techniques sont placés à `Carla [-1.27, 0, -1.42]` et `Marvin [1.38, 0, -1.35]`.

Ces nombres sont **les paramètres du code historique**, pas des dimensions ou coordonnées physiques canoniques. La Bible qualifie S08/S09 de propositions et S10 d’héritage S10 V02, tous « Non transposé / QA ». Le gabarit V46 utilise des têtes sphériques **sans bouche ni mâchoire articulée**. Il ne démontre aucune conformité faciale. Sa hauteur technique ne correspond pas aux 1,78 m documentés pour Carla.

Le canon du décor confirme une **épicerie, une devanture, une route principale, une rue latérale, des pneus, de la fumée et des barricades**, dans la même matinée après l’aube. Axes, enseignes, géométrie et météo doivent rester cohérents. Aucune dimension métrique du commerce ou de la rue n’est donnée. Aucun conducteur Three.js S07 n’a été retrouvé dans ce pack.

## Périmètre et limites

Le JSON `bible_constraints.json` rassemble **4 scènes, 9 répliques S08–S10 et 14 caméras historiques**, avec références précises et statuts. Il sépare le canon écrit, le gabarit ancien, les critères techniques proposés et les valeurs inconnues. Les deux premières répliques de Marvin utilisent les transcriptions audio V49 fournies par root ; elles n’étaient pas transcrites dans V48.

L’audit ne valide ni le lipsync cinéma ni une nouvelle identité MASTER. Le gabarit actuel peut tester l’occlusion des lèvres, le parentage des deux rangées de grillz et le repos entre répliques, sans inventer un nombre de dents ou une anatomie canonique.
