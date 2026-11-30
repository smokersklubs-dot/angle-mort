# ANGLE MORT — WHITEBOX STUDIO V33

**S08 (19,042 s) / S09 (17 s) · Préviz 3D + audit des candidats Tripo**

## Lancement

Sur Windows : `LANCER_WINDOWS.bat`. Sur Linux : `bash LANCER_LINUX.sh`.
Ou manuellement avec Node.js 20+ et Python 3 :

```bash
npm install
npm run vendor:three
npm start
```

Ouvrir `http://127.0.0.1:8765/`. Il faut un navigateur prenant en charge WebGL2.

Si Three.js n'a pas été installé, un **mode de secours 2.5D** s'affiche. Il n'est pas une validation WebGL.

## Nouveautés V33

- Deux **candidats Tripo H3.1 texturés** générés depuis les vrais portraits validés, vérifiés au format GLB 2.0 et **rendus en WebGL**. Aucun rig facial et aucun morph target : ils ne parlent pas ; ne jamais les qualifier de modèles MASTER.
- **CHARGER CANDIDATS TRIPO V33** : importe les GLB depuis les URL privées du manifeste, avec CORS, ou depuis le cache local. Un chargement Internet est nécessaire la première fois.
- **MARVIN / CARLA — IMAGE MASTER** : charger les images approuvées depuis ton appareil. Elles restent locales et ne sont pas téléversées.
- **CAPTURER 14 POSES / QA** : exporte un contact sheet PNG des sept visèmes A/E/O/U/M/F/S pour Marvin et Carla. Les visèmes indisponibles sont marqués absent.
- **EXPORTER AUDIT MASTER V33** : JSON indépendant par acteur, avec absence de morphs, mâchoire, grillz et séparation des locuteurs. Aucune certification « prêt cinéma » automatique.
- **S08/S09** : les dialogues, timecodes et fichiers clay validés précédemment demeurent inchangés.

## Mode hors ligne / cache local

Les GLB convertis, volontairement absents de l'archive légère, sont dans la bibliothèque Higgsfield privée.

```bash
npm run candidate:cache
npm run candidate:audit
```

Ce script récupère les deux GLB depuis les URL du manifeste dans `assets/candidates/manifest_v33.json` et valide leurs entêtes. **Il ne transmet pas les fichiers ailleurs**. Ne pas publier le manifeste ou les modèles si tu souhaites protéger tes créations.

## Contrôles

```bash
npm test
python3 tools/browser_smoke.py
python3 tools/validate_rigs.py
npm run candidate:audit
```

- Tests Node V33 : **45 PASS**.
- Test de l'interface dans Chromium : **PASS en fallback 2.5D**.
- Test WebGL indépendant : **deux candidats Tripo chargés et rendus**, mais **aucun rig facial**.
- **Limite** : vérification finale du composant Three.js V33 entier sur PC toujours nécessaire ; la séparation des locuteurs côté JSON ne garantit pas le mouvement réellement convaincant des lèvres dans Higgsfield.

Lire `docs/RAPPORT_3D_MASTERS_V33.md` pour la production, les défauts observés et les étapes restantes. S08 reste **refusée** en qualité cinéma, S09 n'a pas été finalisée.
