# ANGLE MORT — Pipeline officiel WHITEBOX / CLAY 3D (Option A)

**Version proposée : V29 — 26 novembre 2026**  
**Périmètre :** toute la série, pilote S08 et S09 de l'épisode 1.  
**Statut :** cahier des charges de préproduction ; ne constitue pas une application développée ni une vidéo finale validée.

## 1. Sources non négociables et ordre de priorité

1. `ANGLE_MORT_BIBLE_COMPLETE_V22_EP01_GUIDELINES_STORYBOARD.xlsx` — scénario, décors, durées, mise en scène ; lecture seule.
2. `ANGLE_MORT_REGISTRE_CANON_V26_MARVIN_CARLA.xlsx` — noms et identités courantes : `PERS-001 = Marvin « Le M »`, `PERS-004 = Carla`, `PERS-002 = Jimy « Ji »`, `PERS-003 = Dylan`.
3. Portraits et références MASTER autorisés, sans recast ni remplacement de visage.
4. Pistes voix acceptées par l'utilisateur, avec dialogue et timing séparés ; ne pas considérer les transcriptions automatiques comme vérité.
5. Whitebox / animatique 3D APPROUVÉE comme référence spatiale et temporelle.
6. Génération Higgsfield finale : résultat sujet au contrôle qualité ; jamais une nouvelle vérité canonique en cas de défaut.

**Attention :** whitebox/Three.js/WebGL ne verrouille pas mécaniquement un modèle génératif. Pour une synchronisation exacte, il faut un véritable rig facial/morph targets et une animation déterministe ; les modèles génératifs peuvent toujours dévier. La whitebox est un contrat de production et un moyen de déceler les écarts, pas une garantie magique.

## 2. Deux sorties de la préproduction

- **Guidage technique** : projet Three.js éditable, fichiers scène JSON, positions 3D, focales, caméras, mouvements du corps, regards, gestes, bouche et visèmes temporels, rendu clay et MP4 24 ips avec bande-dialogue.
- **Contrôle de conformité** : comparateur whitebox / vidéo IA, captures aux instants des répliques, rapport QA avec incohérences de lipsync, identité et décor, validation manuelle obligatoire.

## 3. Étapes imposées à chaque scène

| Stade | Entrées | Livrable contrôlé | Critère de sortie |
|---|---|---|---|
| 0. Canon | V22 / V26 / MASTER | `scene-manifest.json` | Durée, casting, décors exacts, rien inventé |
| 1. Voix | WAV/MP3 approuvés + répliques | `dialogue.json` + audio maître | Dates et plages de parole sans chevauchement non voulu |
| 2. Blocking | Géométrie simple + acteurs | Whitebox 3D placée au sol | Continuité avec références visuelles |
| 3. Caméra | Contraintes V22 | Timeline caméra | Les deux visages sont lisibles pendant leurs paroles |
| 4. Animation | audio + visèmes | tête, regard, mâchoire et lèvres | Pas de parole avec bouche immobile |
| 5. Animatique | Tous les canaux | MP4 clay 24 ips + JSON | Synchronisation manuellement approuvée |
| 6. Higgsfield | MASTER + animatique + audio | Nouveau brouillon vidéo | Respect scène / identité / audio à vérifier |
| 7. QA | Vidéo finale vs master | Scorecard et comparaison | Aucune régression critique |
| 8. Finition | Brouillon validé | Export HD/4K si pertinent | Validation éditoriale préalable à dépense |

### Ce qui relève du rig 3D

- **Mâchoire** : pivot anatomique de la mandibule et vitesse d'ouverture bornée.
- **Lèvres** : jeu de visèmes (minimum fermeture, ouverture, arrondi O/U, lèvres larges E/I, bilabiales M/B/P, labiodentales F/V, etc.) ; mapping ajustable.
- **Grillz Marvin** : rangée supérieure attachée au maxillaire, rangée inférieure à la mandibule, matériau métal doré, pas de rangée blanche par intermittence.
- **Regard** : cible = interlocuteur pendant la phrase, avec regard caméra uniquement si prévu par l'histoire.
- **Réactions** : micro-mouvements lorsque l'autre parle, mais lèvres fermées.
- **Audio français** : alignement phonétique spécialisé si disponible ; Rhubarb `phonetic` en solution dégradée, puis correction manuelle. Les visèmes doivent pouvoir être déplacés à l'image près.

## 4. Pilote S08 — épisode 1, partie 1

- **Timecode canon** : `01:38–01:57`, **19 s** ; source vidéo ≈19,042 s.
- **Décor** : rue devant l'épicerie, mêmes véhicules / barrages / atmosphère que S07.
- **Mise en scène canonique** : **plan moyen à deux personnages**. Les caméras de diagnostic (gros plans individuels) n'imposent pas un nouveau montage final sans validation.
- **Caractères** : Marvin `PERS-001`, Carla `PERS-004` ; mêmes tenues et visages approuvés.
- **Piste** : `https://d2ol7oe51mr4n9.cloudfront.net/user_3DAxx6t2fQsSeBz75UaAsxCJ6QA/2fbd86e9-b1e3-44d9-8268-1b386ecb8227.mp3`
- **Origine vidéo archivée** : `https://d8j0ntlcm91z4.cloudfront.net/user_3DAxx6t2fQsSeBz75UaAsxCJ6QA/hf_20261123_134143_cbba9fe8-f975-4013-a16d-4b7a9afcfded.mp4`

**Fenêtres audios approximatives à affiner selon la forme d'onde (secondes locales dans S08) :**

| Parole | De | À | Texte proposé et voix déjà acceptée |
|---|---:|---:|---|
| Marvin M-A | 3,50 | 6,74 | « Carla, dis-moi que t'as du nouveau. Ça passe ou pas ? » |
| Carla C-A | 8,10 | 11,50 | « Non. Derrière l'épicerie, c'est bloqué. » |
| Marvin M-B | 12,80 | 14,37 | « Même par les petites rues ? » |
| Carla C-B | 15,20 | 16,35 | « Faut voir. » |

Les silences et réactions ne sont pas perdus. Ne pas confondre une sortie ASR incorrecte avec un mot mal dit ; écouter l'audio réel et contrôler les lèvres.

## 5. Pilote S09 — épisode 1, partie 1

- **Timecode canon** `01:57–02:14`, **17 s**.
- **Même décor, mêmes axes et personnages**, mais mise en scène `champ/contrechamp` comme le prévoit V22.
- **Piste** : `https://d2ol7oe51mr4n9.cloudfront.net/user_3DAxx6t2fQsSeBz75UaAsxCJ6QA/5d0c9696-eadb-48e7-9996-fc2fcd146e01.mp3`

| Parole | De | À | Texte proposé et voix déjà acceptée |
|---|---:|---:|---|
| Marvin M-C | 1,00 | 3,77 | « On coupe par les petites rues. On peut pas rester là. » |
| Carla C-C | 5,40 | 8,48 | « Tu vois le barrage ? Ils nous attendent au tournant. » |
| Marvin M-D | 10,10 | 11,75 | « Alors tu proposes quoi ? » |
| Carla C-D | 12,90 | 15,49 | « De réfléchir avant de foncer. » |

## 6. Contrôle QA non négociable

### P0 — rejet automatique / manuel
- Personnage audible mais bouche immobile ; mauvaise personne anime les lèvres.
- Visème actif hors de sa fenêtre ou silence sans fermeture.
- Début/fin des répliques déplacé de plus d'**une image (41,7 ms à 24 ips)** pour le rendu technique déterministe.
- Visage/corps du mauvais personnage, coiffure ou costume dérivés.
- Grillz haut/bas absents ou blanchis pendant l'ouverture de bouche.
- Décor ou axes incompatibles avec la continuité V22.

### P1 — retouche avant approbation
- Articulation exagérée ; clignements anormaux ; dérive du regard.
- Visage trop petit pour lire les lèvres pendant la parole.
- Collisions mains/corps, pieds au-dessus du sol ; écran noir, ralentissements.

### Preuves d'approbation
Pour chaque scène : `clay.mp4`, `dialogue.json`, `visemes.json`, `scene.json`, quatre à huit captures datées, `qa-report.json`, comparatif côte à côte, et commentaire de validation humaine.

## 7. Architecture et confidentialité

- App **React + TypeScript + Three.js / React Three Fiber** (WebGL2), Vite, Zustand, Zod, Drei.
- `data/canon/` = copie de travail versionnée des identifiants, sans réécrire les Excel originaux.
- `assets-private/` = voix sources, portraits MASTER et vidéos sources privés, exclus des commits publics ; `assets-demo/` = modèles techniques neutres libres et redistribuables.
- `scenes/EP01/P01/S08`, `scenes/EP01/P01/S09` = manifests, animations et rapports.
- CLI Playwright + FFmpeg = export image par image, puis remultiplexage audio master ; timeline déterministe liée au temps absolu, pas au framerate du navigateur.
- Interface : viewport 3D, timecode, curseur, lecteur voix, liste des speakers, gizmos caméra, éditeur de visèmes, bascule `whitebox / silhouettes / camera faces / split QA`.
- Déploiement éventuel sur Vercel en **mode privé** après revue ; aucun asset sensible dans le dossier `public/` sans choix conscient.

## 8. Plan de livraison

**P0 — prototype réellement testable S08/S09 :** lecteur WebGL, acteurs whitebox, même épicerie, dialogue 19/17 s, quatre régions de parole par scène, rotation mandibule, visèmes modifiables, 2 caméras diagnostic, export MP4/PNG/JSON, blocage QA.

**P1 — poste de travail série :** import Excel V22/V26 en lecture seule, bibliothèque acteurs/décors, glTF/GLB riggé, calibration de corps, transitions caméra, parallaxe, comparaison côte à côte, journal de versions.

**P2 — industrialisation 40 plans / 10 min :** bibliothèque de presets, batch render, rapports automatiques, assistants d'import de références Higgsfield, versions révisables, tableaux de production.

## 9. Sources techniques

- Three.js WebGLRenderer (WebGL2) : https://threejs.org/docs/pages/WebGLRenderer
- React Three Fiber `useFrame` : https://github.com/pmndrs/react-three-fiber/blob/master/docs/API/hooks.mdx
- glTF morph targets : https://github.com/KhronosGroup/glTF-Tutorials/blob/main/gltfTutorial/gltfTutorial_018_MorphTargets.md
- Rhubarb Lip Sync : https://github.com/DanielSWolf/rhubarb-lip-sync
