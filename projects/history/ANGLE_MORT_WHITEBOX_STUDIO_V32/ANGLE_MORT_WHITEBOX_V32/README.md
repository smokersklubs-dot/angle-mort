# ANGLE MORT — Whitebox Studio V32 (S08 + S09)

**Prototype local de préproduction Three.js/WebGL.** Cette livraison ne répare pas automatiquement la vidéo Higgsfield S08 refusée. Elle prépare un guidage 3D plus rigoureux avant la prochaine génération, à partir des noms de l'avenant V26, du découpage V22 et des bandes de dialogue approuvées. **Ne jamais assimiler les modèles clay aux véritables visages 3D de Marvin et Carla.**

## Fichiers à ouvrir

- Windows : `LANCER_WINDOWS.bat`
- Linux : `bash LANCER_LINUX.sh`
- Application manuelle : `npm install && npm run vendor:three && npm start`, puis **http://127.0.0.1:8765/**.
- Prérequis : **Node.js 20+, Python 3**, navigateur WebGL2. Première installation de Three.js nécessitant l'accès au registre npm. `npm test` ne nécessite pas Three.js.
- Si `npm install` est indisponible, un **mode 2.5D de dépannage** s'affiche ; ce mode ne constitue pas un test de la vraie scène 3D ni des GLB.

## V32 — Nouveautés vérifiables

1. **Pré-aligneur français hors ligne** : eSpeak français fournit une approximation des phonèmes (IPA), projetés en 7 familles visuelles : A, E, O, U, M, F, S. Un état REST sert aux silences.
2. **S08 réajustée sur l'audio approuvé** : les débuts/fins de mots ont été estimés avec `faster-whisper base` puis regroupés manuellement pour les contractions. Premier mot Marvin à ~3,26 s et première réponse Carla à ~7,70 s, contre des fenêtres plus tardives en V31. Les pauses entre phrases restent fermées.
3. **S09** : pré-alignement phonétique textuel, sans faux alignement audio ; la reconnaissance automatique de son mixage était trop imprécise pour servir de mesure.
4. **Éditeur de visèmes zoomé sur la réplique**, avec mot et phonème IPA et correction par image à 24 ips, en gardant la bande MASTER sonore comme référence.
5. **Caméra « Suivi automatique locuteur (QA) »** : gros plan diagnostic alternant Marvin et Carla. La caméra maître canonique S08 reste un plan moyen et S09 un champ/contrechamp.
6. **Double grillz 3D** : la vérification exige désormais les groupes `grillz_upper` et `grillz_lower` et impose que les dents du bas soient **enfants de Jaw** dans le rig ; cela empêche des grillz flottants quand Marvin parle.
7. **Import JSON d'alignement corrigé** : chaque réplique conserve son identité et ne peut chevaucher une autre ; le contrôle manuel demeure obligatoire.
8. **Guides image par image** : `guides/ANGLE_MORT_EP01_S08_WHITEBOX_GUIDE_V32.json` (458 images) et `...S09...` (408 images) ; ils incluent la caméra canonique et la caméra QA. Ce sont des métadonnées, pas des commandes directement ingérées par tous les modèles Higgsfield.

## Audio et limites

- Les deux bandes-dialogues S08 et S09 ont été **approuvées** par l'utilisateur. Les scènes incluent les URL enregistrées de ces mixages pour la préécoute en ligne ; **l'application fonctionne aussi avec un MP3 local** via « CHARGER AUDIO ». Éviter de partager publiquement le pack puisqu'il contient des liens vers des médias de travail.
- Le calage S08 utilisé est **une estimation des débuts/fins de mots**, et non un alignement acoustique exact de chaque consonne ; il faut vérifier et corriger les visèmes à l'oreille et à l'image.
- Le calage S09 est encore **un découpage phonétique estimatif du texte**, pas une lecture forcée du son.
- Les fichiers de scène sont éditables. Pour importer une autre synchronisation : produire un JSON conforme à `guides/S08_MODELE_IMPORT_ALIGNEMENT_V32.json` ou `guides/S09_MODELE_IMPORT_ALIGNEMENT_V32.json`, puis cliquer **IMPORTER ALIGNEMENT JSON**.
- À la première ouverture V32, l'application utilise une clé de stockage locale dédiée à V32 et ne récupère pas silencieusement les anciennes formes de bouche V31.

## Modèles GLB inclus

- `assets/rigs/MARVIN_CLAY_TECH_RIG_V31.glb` : **rig technique neutre**, mâchoire mobile, 6 morph targets, grillz haut/bas parentés correctement.
- `assets/rigs/CARLA_CLAY_TECH_RIG_V31.glb` : **rig technique neutre**, mâchoire et 6 morph targets.
- Les vrais modèles faciaux photoréalistes fidèles aux portraits MASTER ne sont **pas** dans l'archive. Les ajouter par **IMPORTER UN GLB** après approbation des visages. Le GLB doit être autonome, sans textures/buffers distants, orienté +Z, vertical Y, pieds au sol, avec `Jaw` et les 6 morphs.
- **Attention :** l'outil vérifie la structure des riggings, pas l'identité du visage. Un vrai modèle ne devient canonique qu'après comparaison visuelle manuelle avec les portraits MASTER.

## Tests réalisés dans cet environnement

- `npm test` : **39 tests Node réussis**, dont séparation des locuteurs, visèmes, imports JSON et parentage des grillz.
- `python3 tools/browser_smoke.py` : **PASS** sur Chromium, **moteur de secours 2.5D seulement** ; boutons, visèmes, sélection de caméra, sauvegarde JSON et changement de scène.
- `python3 tools/validate_rigs.py` : **PASS** pour la structure des deux GLB.
- `python3 tools/audit_phonetics_v32.py` : audit bornes/continuité des visèmes S09 et S08.
- `npm run export:guides` : guides JSON V32 exportés.
- `python3 tools/render_animatic.py --scene all --width 480` : deux vidéos muettes de dépannage 2.5D, sorties `output/`.
- **Rendu réel Three.js/WebGL non validé ici** : npm ne pouvait pas télécharger la dépendance. Sur une machine connectée, `npm run vendor:three` et `python3 tools/render_animatic.py --scene S08 --require-three` doivent être exécutés pour valider le moteur 3D, plutôt que se contenter des exports fallback.

## Réglages et exports utiles

```bash
npm test
npm run audit:phonetics
npm run export:guides
python3 tools/browser_smoke.py
python3 tools/render_animatic.py --scene S08 --require-three
```

⚠️ `npm run build:phonetics` **reconstruit les estimations** à partir des scripts puis réapplique les bornes audio approximatives de S08. Exporter au préalable toute correction manuelle du réalisateur : la reconstruction écrase les cues JSON sauvegardés sur disque.

## Ce qui reste avant la vidéo finale

- Tester les deux GLB dans un vrai rendu WebGL2 et vérifier les mouvements à l'image.
- Créer **les véritables visages 3D riggés** de Marvin et Carla à partir de références multi-angles validées, en gardant les grillz des deux mâchoires de Marvin.
- Forcer l'alignement des phonèmes français sur les **vrais WAV/MP3**, et approuver les interventions des deux acteurs à l'image.
- Refaire **une courte prise d'essai Higgsfield**, vérifier bouche Carla + bouche Marvin + grillz image par image, puis seulement envisager la finition cinéma.
- **Ne pas déclarer S08 corrigée à ce stade.** Aucune nouvelle vidéo de production Higgsfield n'a été lancée pour V32, aucun dépôt GitHub n'a été modifié et rien n'a été déployé publiquement.
