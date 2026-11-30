# ANGLE MORT — Whitebox Studio V34

**Préproduction privée · S08 19,042 s / S09 17 s · Bible V22 + noms V26**

## Nouveauté démontrée

Deux **têtes 3D isolées** à partir des reconstructions Tripo V33 (Marvin et Carla). La coupe a été corrigée pour tenir compte de la transformation interne FBX→glTF : dans ces modèles, l’axe vertical du monde correspond à l'axe Z local. La coupe ne modifie pas les textures et supprime les triangles situés hors de la région choisie.

| Acteur | Triangles V33 | Triangles V34 | Conservés |
|---|---:|---:|---:|
| Marvin | 101 288 | 32 764 | 32,3 % |
| Carla | 89 410 | 38 505 | 43,1 % |

Les deux fichiers **GLB valides glTF2** ont été produits, téléversés vers la bibliothèque Higgsfield existante et rendus avec Three.js/WebGL dans Chromium. L'aperçu montre principalement les têtes (les objets de café/main sont retirés de ce cadrage). La découpe peut laisser des bords ouverts, et les vues restent essentiellement de profil.

**Restriction absolue : 0 morph targets, 0 skin, pas de mâchoire articulée.** Les têtes V34 sont des *candidats géométriques non riggés*, pas des MASTER validés ni des assets prêts à la synchronisation labiale.

## Lancer le projet

Windows : extraire le ZIP et exécuter `LANCER_WINDOWS.bat` (Node.js 20+ et Python 3 nécessaires).
Linux : `bash LANCER_LINUX.sh`.
Ou manuellement :

```sh
npm install
npm run vendor:three
npm start
```

Puis ouvrir `http://127.0.0.1:8765/`.

- **Studio principal** : S08/S09, 24 ips, dialogue/visèmes, caméras, export QA, conserve V33.
- **Labo têtes V34** : `http://127.0.0.1:8765/head-lab.html` ou bouton « Ouvrir le labo têtes V34 ». Il compare **V33 source à gauche** et **V34 tête isolée à droite**.

### Commandes Head Lab

1. Sélectionner Marvin/Carla ; tourner le modèle (souris ou curseur), zoomer, afficher le maillage.
2. Charger l'image MASTER **localement** (aucun upload) pour une comparaison humaine.
3. Sélectionner un repère : `mouth_center`, `mouth_left`, `mouth_right`, `chin`, `jaw_hinge`. Cliquer sur le modèle de droite. Il s'agit de **repères manuels**, jamais d'une estimation fiable de la bouche.
4. Exporter `REPÈRES.json` (coordonnées locales dans le mesh) et `AUDIT.json` (verrous rig/identité). Le bouton de capture PNG enregistre le rendu WebGL du navigateur.

### Cache privé des GLB

Les GLB volumineux sont dans Higgsfield, et ne sont **pas emballés dans ce ZIP**. Depuis ce projet :

```sh
npm run head:cache         # télécharge les têtes V34 depuis les liens Higgsfield du manifeste
npm run candidate:cache    # facultatif : télécharge les modèles V33 complets
npm run head:audit         # audit des GLB mis en cache et des chiffres de géométrie
npm run head:crop          # reproductible : reconstruire les deux coupes depuis les modèles V33
```

Le mode cache local permet de recharger sans CDN après téléchargement. Il conserve les fichiers privés chez toi. Les URL de `assets/heads/manifest_v34.json` et `assets/candidates/manifest_v33.json` sont réservées à ce projet : **ne pas pousser les manifests ou les meshes dans un dépôt public**.

## Tests et périmètre

```sh
npm test
python3 tools/browser_smoke.py
npm run head:audit
```

- **56 tests Node réussis sur 56** : S08, S09, canon, phonèmes proxy, rig technique, revue des MASTER, coupes V34, verrous de sécurité, repères.
- Les GLB V34 ont été **vérifiés séparément dans un vrai rendu WebGL Chromium**. Le Head Lab complet nécessite l'installation et l'essai des dépendances Three.js sur le poste utilisateur ; cette étape n'est **pas** un PASS cinéma.
- Aucune retouche payante S08/S09 nouvelle dans V34. Les bandes-dialogues validées restent inchangées.

## Prochaine passe recommandée V35

Faire valider des vues frontales/3⁄4 authentiques du visage, et non inventées ; retopologie de la tête seule (bouche ouverte géométriquement), séparation mâchoire supérieure/inférieure, langue et rangées de grillz. Attacher les grillz inférieurs à Jaw, les supérieurs à Head. Créer au minimum les visèmes `jawOpen`, `mouthFunnel`, `mouthPucker`, `mouthSmile`, `mouthClose`, `mouthStretch` sur une topologie réellement déformable, tester le visème du locuteur à chaque image. **Ne pas relancer la synchronisation vidéo avant ces contrôles.**
