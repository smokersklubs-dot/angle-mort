# ANGLE MORT — conception du studio cinéma local

Version de conception : V54, 30 novembre 2026. Ce document décrit le produit à construire dans la durée et les limites de la première version locale. Le rapport `VERIFICATION.md` fait foi sur les fonctions effectivement vérifiées dans cette livraison.

## 1. Le résultat recherché

Un espace de travail dans lequel le réalisateur peut regarder son montage, naviguer dans ses décors, choisir ses caméras, diriger ses personnages, régler les voix et demander une correction précise à Claude Code ou Codex. L’agent retrouve les éléments du plan, prépare les changements, exécute les outils disponibles, puis remet une prise ou un montage que le réalisateur peut regarder, comparer, retenir ou remplacer.

Le projet doit survivre au changement d’agent, de fournisseur et de machine. Les fichiers, les choix artistiques et les références restent chez le propriétaire. Un fournisseur produit des médias ; il ne possède pas la logique du film. Un service extérieur absent n’empêche pas d’ouvrir les médias, de monter ou de préparer une scène locale.

La durée de travail reprise est de **2 min 30 de montage cinéma existant vers un conducteur de 10 minutes**. Les 10 minutes regroupent quatre parties de mini-saison dans la proposition V53. Elles ne signifient pas que 10 minutes de film final ont déjà été générées. La mention antérieure de « 2h30 » n’est pas transformée silencieusement en un projet de deux heures et demie.

## 2. Les espaces de travail

| Espace | Ce que le réalisateur y fait | Objets conservés |
|---|---|---|
| Montage | Lit, coupe, déplace, règle le son et choisit la plage d’export | Pistes, clips, entrées/sorties, gains, cadrages, révision |
| Plateau 3D | Explore le décor, place une caméra, contrôle le champ et les regards | Décor, caméra, acteurs, accessoires, trajectoires |
| Conducteur | Consulte le découpage, les répliques, la durée et le statut de chaque plan | Chapitres, plans, dialogue, notes, état de production |
| Médias et références | Importe les vrais fichiers, les références MASTER et les résultats des outils | Chemin géré, SHA-256, métadonnées, rôle et provenance |
| Voix | Rattache une référence vocale au personnage et compare les nouvelles interprétations | Référence, modèle éventuel, statut de validation, prises audio |
| Prises | Conserve les variantes et sélectionne celle qui doit être utilisée | Source, modèle, paramètres connus, revue, prise retenue |
| Missions | Confie une consigne à Claude, Codex ou au prochain agent disponible | Texte, plans concernés, agent, révision de départ, résultat |
| Travaux | Suit les rendus et exports, lit les erreurs, annule un travail | Snapshot, paramètres, progression, journal, fichiers produits |
| Historique | Relit les décisions, restaure une version et reprend autrement | Commandes, auteur, date, snapshot, lien avec les médias |

Le texte libre reste une consigne jusqu’à ce qu’un agent connecté l’interprète et produise des actions. Le bouton qui crée une mission ne simule pas une génération vidéo. Les travaux Blender et FFmpeg, eux, exécutent réellement un processus local lorsqu’ils sont lancés.

## 3. Une seule source de vérité pour tous les pilotes

L’application sert son interface depuis `127.0.0.1`. Elle conserve l’état dans SQLite et les médias dans un coffre de fichiers. Le navigateur, Claude Code et Codex lisent le même projet. Les agents passent par le serveur MCP local ; le MCP traduit des outils bornés en appels à l’API du studio.

Chaque modification indique la révision lue. Si quelqu’un a modifié le projet entre-temps, la nouvelle commande est rejetée avec un conflit. L’agent doit alors relire et résoudre le conflit. Cela protège notamment une coupe faite manuellement pendant qu’un agent prépare une autre proposition.

La restauration d’une ancienne version crée une nouvelle révision. L’historique précédent reste disponible. Les médias sont copiés lors de l’import, identifiés par empreinte et jamais remplacés en place. Une nouvelle image, un nouveau WAV ou une nouvelle prise reçoit sa propre entrée.

### Objets importants

- **Projet** : cadence, durée planifiée, espaces, réglages et références.
- **Plan** : scène, durée, acteurs, caméra, dialogue, accessoires et prises.
- **Média** : fichier réel, empreinte, format, durée, résolution, provenance.
- **Clip de montage** : une portion d’un média placée sur une piste à un moment donné.
- **Prise** : variante de plan, assortie de sa source et d’un statut de revue.
- **Profil vocal** : référence associée à un personnage ; il ne vaut pas autorisation ni qualité de clonage.
- **Mission** : intention du réalisateur et résultat attendu.
- **Travail** : exécution technique sur un état figé.
- **Révision** : état du projet après une commande acceptée.

Une prise sélectionnée et un clip placé dans la timeline restent deux choix distincts. Sélectionner une prise dans la fiche d’un plan ne doit pas faire croire qu’elle a déjà remplacé la bonne plage de montage. L’agent doit effectuer et vérifier les deux opérations lorsqu’on lui demande une réintégration.

## 4. La maquette blanche et Blender

La prévisualisation sert à vérifier l’espace : qui se trouve où, dans quelle direction chacun regarde, ce qui entre dans le cadre et comment une caméra circule. Three.js affiche les objets GLB de la scène et permet une inspection rapide. Blender conserve une scène native pour les rendus, les caméras, les éclairages et l’animation éditable.

Les objets utilisent des mètres et un repère commun documenté. La conversion du repère Y vertical de la scène web au repère de Blender est explicite. Les plans conservent leurs coordonnées locales ; les décalages de plateaux dans le fichier Blender sont une organisation technique et ne doivent pas contaminer les positions du projet.

### Caméras

La base comprend les positions et cibles, la focale, les cadres de chaque plan et des trajectoires déterministes. Les presets disponibles servent à préparer un plan fixe, une avancée, une révélation en hauteur, une orbite de drone ou un suivi de véhicule. Ils produisent des paramètres modifiables, pas un cadrage imposé définitivement.

Pour un vrai système caméra de production, la suite prévue comprend la taille du capteur, la mise au point animée, les limites de netteté, le décentrement, l’obturateur, le roulis, les courbes d’accélération et les zones à protéger pour le recadrage vertical. Les valeurs devront être exportées dans le paquet du plan et, quand le fournisseur le permet, dans ses paramètres de génération.

Le mouvement de drone de la V54 est une trajectoire de caméra dans la maquette. Il ne garantit pas qu’un moteur vidéo externe respectera chaque coordonnée. Pour un contrôle strict, le chemin fiable est un rendu Blender de la caméra et de la scène, utilisé comme image finale ou comme guide pris en charge par le moteur choisi.

### Personnages

Les mannequins blancs représentent Marvin, Carla, Ji et Dylan pour le placement. Ils servent au contrôle de silhouettes, regards et angles. Les références MASTER restent les sources d’identité. Ces mannequins ne sont pas annoncés comme des doubles numériques photoréalistes déjà finis.

Le système doit distinguer la posture globale, le regard, l’expression, la parole et le mouvement des mains. Pour une évolution vers des personnages 3D finaux, prévoir un squelette cohérent, des contraintes de regard, des contrôles faciaux, des formes de lèvres et un système de contacts. Les vêtements, accessoires et matériaux ont leurs versions séparées.

### Véhicules et accessoires

Chaque objet de plan garde un identifiant, un type, une source de modèle, une position, une rotation, une échelle et, si nécessaire, des clés d’animation. Le même véhicule peut être réutilisé sans recréer sa géométrie à chaque plan. Les variantes de couleur et d’état doivent rester rattachées à ce véhicule.

La V54 pose et anime des objets de prévisualisation. La simulation automobile complète — roues, suspensions, adhérence, collisions et occupants — reste une extension. Un véhicule ajouté comme objet simple n’est pas présenté comme un asset final détaillé. L’interface et le paquet doivent indiquer la source utilisée et le statut de l’objet.

### Décors et lumière

Les sept plateaux repris sont la station-service, le Ti Marché, l’utilitaire, le carrefour bloqué, les petites rues, la route du port et l’accès au port. Chaque scène de film doit pouvoir associer un état de décor et une fiche de lumière : heure, météo, sources, direction, température et contraste.

Les presets d’éclairage et la gestion complète de matériaux sont une étape ultérieure. La priorité actuelle est le raccord spatial et la possibilité d’ouvrir une vraie scène Blender modifiée, sans dégrader le fichier de référence V53.

## 5. Voix, dialogue et son

Le montage contient une piste dédiée au mix de référence, puis des pistes d’ambiance, de musique et d’effets. L’audio d’un clip vidéo n’est pas ajouté une deuxième fois implicitement. Pour isoler ou remplacer une réplique, on place le son correspondant sur une piste audio, avec ses propres points d’entrée et de sortie.

Le profil de voix conserve le personnage, un fichier de référence, le fournisseur et un identifiant de voix seulement s’il existe réellement. La référence Marvin historique est disponible. La voix déjà approuvée dans le montage V52 reste un média source ; l’existence d’une référence ne transforme pas automatiquement un nouveau modèle vocal en voix approuvée.

Un futur atelier de dialogue complet devra gérer les prises par réplique, les intentions de jeu, les respirations, la prononciation, la vitesse, les silences et les raccords. Il devra produire une comparaison entre l’ancienne et la nouvelle voix et conserver les paramètres réellement retournés par le fournisseur. Les réglages d’intonation qui n’existent pas dans un moteur ne seront pas affichés comme s’ils fonctionnaient.

La normalisation audio locale et le mix par FFmpeg sont des fonctions techniques. La validation du timbre, de l’interprétation et de la synchronisation demande une écoute. La mesure d’une sonie ne garantit pas l’absence de défaut artistique ni la qualité d’un doublage.

## 6. Corriger la bouche de Marvin

Changer de modèle ou ajouter « bouche naturelle » dans un prompt ne constitue pas un contrôle suffisant. La correction doit être évaluée sur une réplique courte, avec sa voix approuvée, avant de relancer les 52 dernières secondes.

Le premier cas demeure **« Même par les petites rues ? »**, environ 2,5 secondes utiles. Il faut une bouche au repos avant la phrase et une fermeture après. Les grillz restent portés ; leur visibilité varie avec l’articulation. Les dents inférieures suivent la mandibule, les dents supérieures restent attachées au haut du visage et les lèvres passent naturellement devant elles. Le regard reste tourné vers Carla.

Le bon découpage de travail est : préparer les références et la plage de son ; produire une nouvelle prise ; importer le résultat ; comparer les frames de repos, d’ouverture et de fermeture ; écouter la synchronisation à vitesse normale ; retenir ou rejeter la prise ; intégrer uniquement la portion validée. La seconde priorité est « On coupe par les petites rues… ».

Le rig de mâchoire prouve une relation mécanique dans la prévisualisation. Il ne prouve pas qu’un plan vidéo généré est corrigé. Les contrôles automatiques signalent les fichiers et plages manquants ; ils ne déclarent pas seuls que la bouche est réussie.

Si une identité très stricte et des grillz parfaitement cohérents sont nécessaires sur de nombreux plans, deux voies doivent être évaluées sur le même court test : une génération guidée suivie d’une correction ciblée, ou un personnage 3D final avec rig facial et rendu/compositing. La deuxième voie demande une vraie fabrication d’asset ; elle ne se résume pas à améliorer le mannequin blanc.

## 7. Higgsfield et les autres moteurs

L’application locale prépare un paquet de plan : réplique, durée, références, caméra, acteurs, contraintes et médias. Claude ou Codex peuvent utiliser leur connexion officielle Higgsfield pour choisir une capacité compatible, vérifier le prix applicable, lancer une génération autorisée, suivre son identifiant et importer le fichier reçu.

Higgsfield documente une CLI officielle pour les agents de code et un MCP distant. Leur présence dans ce compte ChatGPT n’installe pas automatiquement l’authentification sur l’ordinateur de l’utilisateur. La CLI installée, le compte authentifié, le catalogue visible et le crédit disponible sont quatre états distincts.

Le souhait « MAGI-2 si moins cher à rendu égal » est conservé comme critère de choix. La disponibilité actuelle, les paramètres, la résolution, la durée et les crédits doivent être lus dans le catalogue du compte au moment de produire. Aucun tarif ni résultat équivalent n’est garanti par la V54. Une comparaison utile se fait sur le même plan, la même voix et les mêmes critères de validation.

Le coût à suivre est le coût d’une **seconde retenue**, pas seulement le prix d’une génération. Pour un lot, enregistrer les tentatives, les crédits réellement débités, les secondes produites et les secondes retenues. Une prise moins chère mais presque toujours rejetée peut augmenter le coût total.

L’architecture doit accepter plusieurs fournisseurs sans réécrire le montage. Chaque adaptateur expose ses capacités réelles : image, vidéo, parole, synchronisation, retouche, profondeur, pose ou référence de mouvement. Si une capacité manque, l’outil doit le signaler et proposer une étape manuelle ou un autre moteur disponible.

## 8. Montage, formats et qualité

Le montage opère en frames à la cadence du projet. Les points d’entrée source, les durées, les vitesses, les gains et les pistes doivent être pris en compte par l’export réel. Un rendu est lié à une révision figée pour pouvoir expliquer exactement ce qui a été exporté.

L’export de prévisualisation sert à vérifier une petite plage avant un rendu long. Les profils YouTube et TikTok produisent des cadres distincts. Le recadrage vertical doit garder les visages, les regards et l’action importante. Un mode plein écran peut couper les bords ; un mode de conservation intégrale peut laisser des bandes. Ce choix doit être visible, pas subi.

La V54 fournit un premier montage multipiste et des exports FFmpeg. Les extensions prévues pour un atelier de postproduction complet sont les fondus de transition entre plans, les titres et sous-titres composités, les courbes de vitesse avancées, la stabilisation, le suivi, le détourage, la correction colorimétrique par plans, les LUT, les scopes, l’égalisation et la réduction de bruit audio. Une fonction future reste étiquetée comme telle tant qu’elle n’a pas un export réel et un test de bout en bout.

Un rendu 1920 × 1080 ne crée pas les détails absents d’une source 1280 × 720. La résolution du fichier et celle des sources sont conservées séparément. L’épisode de référence de 150 secondes reste une source existante avec ses limites connues.

## 9. Réversibilité, sauvegarde et reprise

Les révisions permettent de revenir sur les décisions de montage. Les sauvegardes complètes permettent de reprendre le travail sur une autre machine. Le script fourni fait une copie cohérente de SQLite, récupère les médias de ce snapshot, contrôle leurs empreintes et écrit une archive vérifiable.

Une restauration se fait dans un dossier vide ou neuf. Elle ne fusionne pas silencieusement deux bases de travail. Le code du studio et les données de travail sont deux sauvegardes différentes : GitHub conserve le logiciel et les archives de production suivies ; le coffre local conserve les nouveaux imports et résultats de l’utilisateur.

Les rendus peuvent être annulés. Les travaux interrompus par une fermeture de la machine doivent être explicitement signalés lors de la reprise ; la V54 ne prétend pas reprendre un encodeur à la frame exacte où il s’est arrêté.

## 10. Exploitation et performances

La lecture utilise les vrais fichiers et les requêtes de plages HTTP. Les proxies permettent de travailler sur des versions légères ; les originaux restent disponibles pour le rendu. La concurrence des travaux lourds est bornée : deux workers locaux, avec un seul rendu Blender à la fois, pour limiter la pression sur la machine.

Le navigateur, FFmpeg et Blender n’utilisent pas nécessairement le même processeur graphique. Les performances réelles dépendent du codec, de la résolution, des pilotes, du disque et de la scène. L’application doit fournir des diagnostics observés plutôt qu’une promesse de temps réel sur toute configuration.

Une extension pourra proposer des profils machine après mesure d’un test court : résolution de proxy, limite de travaux simultanés, encodeur matériel disponible, mémoire et espace disque. L’encodage matériel doit avoir une voie de repli explicite lorsque le matériel ou le pilote ne le permet pas.

## 11. Ordre de développement après V54

| Priorité | Livraison suivante | Critère de réussite |
|---|---|---|
| 1 | Installer le studio sur la machine cible, brancher les deux agents et le compte Higgsfield | Une modification manuelle et une modification MCP apparaissent dans le même historique ; un vrai fichier reçu est importé |
| 2 | Corriger le court plan Marvin avec la voix approuvée | Comparaison avant/après regardable, contrôle de bouche et de visage validé |
| 3 | Reprendre le bloc final de 52 secondes | Raccords, dialogues, trois axes stables, son et prises intégrées vérifiés |
| 4 | Finaliser l’épisode existant dans les deux cadres | Lecture complète, mix et cadrages des deux exports contrôlés |
| 5 | Produire la suite du conducteur, scène par scène | Chaque plan passe par maquette, prise, revue et intégration ; aucune minute blanche annoncée produite |
| 6 | Approfondir les outils de postproduction | Chaque outil ajouté modifie un vrai rendu et préserve le retour arrière |
| 7 | Industrialiser la mini-saison | Assets réutilisables, continuité, budgets réels, sauvegardes et journal de décisions par épisode |

Cette progression permet d’utiliser le studio dès sa première version tout en construisant l’atelier complet autour d’un cas réel de production.

## Sources techniques

- [Higgsfield — CLI officielle](https://higgsfield.ai/CLI)
- [Higgsfield — intégrations et agents](https://higgsfield.ai/enterprise-help-center/platform/integrations)
- [Claude Code — serveurs MCP](https://code.claude.com/docs/en/mcp)
- [FFmpeg — filtres et mixage](https://ffmpeg.org/ffmpeg-filters.html)
- [Three.js — documentation](https://threejs.org/docs/)
- [Blender — manuel](https://docs.blender.org/manual/en/latest/)

Les commandes Codex de connexion ont également été vérifiées dans l’aide locale `codex mcp add --help`. Les disponibilités des modèles et les prix des fournisseurs doivent être revérifiés dans le compte utilisé lors de chaque production.
