# Mission Codex / Claude Code — suite de Whitebox V32 vers V33

Travaille dans ce dépôt local privé. Commence par lire `README.md`, `STATUT_V32.md`, `scenes/S08.json`, `scenes/S09.json`, `docs/PROCHAINE_ETAPE_MASTERS_3D_V32.md` et les sources canoniques Excel V22/V26 fournies par l'utilisateur.

**Interdictions** : aucun remplacement automatique des visages MASTER ; ne pas générer de nouveaux personnages ou dialogues ; ne pas écraser les vidéos S08 et S09 d'origine ; ne pas rendre le dépôt public ; ne pas envoyer de clés, voix ou GLB privés sur un service public ; ne pas affirmer de lipsync photoréaliste à partir des gabarits clay. Pas de modification du casting ni de l'histoire.

## Ordre de travail

1. Installe `three@0.170.0` avec `npm install` puis `npm run vendor:three` et teste **réellement WebGL2** en Chromium : capture écran et journal `renderer=three`. Si impossible, arrête l'affirmation de validation et explique pourquoi.
2. Vérifie en GLTFLoader le chargement, les six morph targets, le pivot `Jaw`, les grillz haut/bas de Marvin ; reproduis le test à 3,25 s / 7,71 s / 12,58 s / 15,21 s dans S08.
3. Ajoute une option d'import de nouveaux GLB via sélecteur de fichiers local, sans transfert réseau ; conserve des identifiants canon `PERS-001`, `PERS-004`.
4. Prépare une procédure d'inspection multi-vues pour comparer les futurs vrais visages importés aux portraits MASTER. L'outil doit rester en statut REVIEW tant que les vraies têtes n'ont pas été approuvées humainement.
5. Branche si possible une vraie couche d'alignement acoustique mot/phonème français sur les voix validées ; sinon conserve les indications V32 comme **estimations**, jamais comme timings parfaits.
6. Exporte une animatique **Three.js/WebGL** et un rapport de test comportant les vrais temps de parole, pas un simple rendu 2.5D ; les deux formats doivent être distingués dans les fichiers.
7. Crée des tests de non-régression pour chaque intervention de Marvin et Carla ; un défaut sur la bouche de Carla doit mettre le rendu en échec.

## Critères de livraison

- `npm test` sans échec ; tests Chrome validant `getEngine() === 'three'` ; deux visages techniques animés suivant chaque cue ; `grillz_lower` parenté à `Jaw` ; export S08 et S09 ; vidéo d'essai courte ; rapport QA documenté.
- Le réalisme MASTER réel reste **PENDING** tant que des modèles fidèles n'ont pas été créés et approuvés.
- Aucun lancement de génération finale Higgsfield avant QA humaine du prototype.
