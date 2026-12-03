# ANGLE MORT — Studio V56, premier plan de l’épisode 2

Cette copie de travail ajoute la première prise cinéma de **P02_S01** aux médias du studio. Le plan dure **8 secondes**, avec les nouvelles répliques de Marvin et Carla, les clones demandés et une ambiance de revue. Le conducteur V55 reste la base de la saison.

**État : prise reçue, à reprendre artistiquement — exposition des grillz et expression de Marvin.** Elle reste non sélectionnée et n’est pas ajoutée automatiquement à la timeline de la saison. Les lèvres se ferment au repos et les deux rangées dentaires sont distinctes, mais les dents sont trop lumineuses/régulières et l’expression est exagérée pendant une partie de la phrase. La revue détaillée conserve les timecodes.

## Voir le premier plan

- [Vidéo de revue 16:9 — 8 s, 1920 × 1080, 24 i/s](../../episodes/ep02/versions/v56/outputs/ANGLE_MORT_EP02_P02_S01_V56_REVIEW_16x9.mp4)
- [Dossier de production, voix, coûts et décision de revue](../../episodes/ep02/versions/v56/README.md)
- [Observations visuelles](../../episodes/ep02/versions/v56/qa/visual_review_agent.md)
- [Guide vocal exact de huit secondes](../../episodes/ep02/versions/v56/audio/guide.wav)
- [Manifeste des médias importés](content/media-integration-v56.json)

Cette livraison ne termine pas l’épisode 2. Les corrections demandées sur les plans de l’épisode 1 restent des travaux distincts.

## Ouvrir la copie locale

Depuis la racine du dépôt :

- Sous Windows, lancer **`DEMARRER_STUDIO_V56.cmd`**.
- Sous macOS/Linux, lancer **`sh START_STUDIO_V56.sh`**.

Python 3.10 ou plus récent et FFmpeg/ffprobe doivent être disponibles. Les lanceurs préparent un dossier de travail séparé `apps/studio-local/workspace-v56`, puis ouvrent le studio sur `http://127.0.0.1:8765`. Garder le serveur ouvert. Un studio déjà lancé sur ce port doit être fermé ou un autre port choisi, par exemple `sh START_STUDIO_V56.sh --port 8766`.

Dans la liste des plans, choisir **P02_S01**, puis ouvrir ses prises. Le lecteur de comparaison permet de regarder la nouvelle vidéo. Le plan reste accompagné d’une mission au statut **revue**. Les sons individuels, le guide, le mix et la source brute sont dans les médias.

Le guide complet fournit le calage audio. Les WAV individuels conservent leurs silences initiaux : leur début de fichier et le premier mot n’ont pas le même timecode. Ils sont importés pour audition sans être associés automatiquement au premier mot dans l’éditeur. Les textes, profils, fenêtres de dialogue et maquette V55 restent inchangés.

## Traçabilité et contrôle

L’import vérifie les empreintes des fichiers, la présence de vrais flux audio/vidéo, la durée et la cadence. Il utilise les commandes versionnées du studio, sans génération fournisseur ni dépense. Une réouverture conserve les éditions ultérieures de l’utilisateur. Le dossier de travail et sa base SQLite ne sont pas inclus dans Git ; les médias, les scripts, le manifeste et les rapports permettent de reconstruire cette copie.

Le rendu 16:9 est issu de la vraie file de jobs du studio, dans une timeline temporaire de revue, à révision figée. La source à 25 i/s est limitée à huit secondes et convertie à 24 i/s ; les voix gardent leur vitesse et leur hauteur. Le fichier a été décodé intégralement sans erreur. Ces contrôles ne valident pas l’interprétation, le lipsync ni l’écoute artistique.

Les détails du lancement, des offsets audio et de la sélection après revue se trouvent dans [EP02_V56.md](../../apps/studio-local/docs/EP02_V56.md). La connexion des agents au MCP local et les sauvegardes complètes sont décrites dans [INTEGRATIONS.md](../../apps/studio-local/docs/INTEGRATIONS.md).
