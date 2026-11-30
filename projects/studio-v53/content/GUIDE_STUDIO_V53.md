# ANGLE MORT Studio V53 — mode d’emploi

Le studio permet de placer les personnages, cadrer et préparer les prises. Three.js/WebGL affiche les scènes blanches ; Blender conserve les décors et animations éditables ; l’agent connecté à Higgsfield utilise le dossier du plan pour produire une prise.

**Ouvrir :** [ANGLE MORT Studio](https://angle-mort-controle-marvin-v50.guccimex.chatgpt.site). Le projet couvre dix minutes : 2 min 30 existantes et 7 min 30 proposées, réparties en quatre parties. La prévisualisation est muette. Les mannequins blancs servent au placement et au mouvement ; les références MASTER déterminent les visages et l’apparence finale.

## Préparer un plan en six étapes

1. **Choisir.** Dans « Découpage » ou la timeline, sélectionner la partie puis le plan. Le transport permet la lecture et l’examen image par image. Vérifier son statut : montage existant ou proposition.
2. **Explorer.** Dans « Plateau 3D », utiliser « Libre » pour tourner autour du décor, « Caméra » pour voir le cadrage enregistré et « Carte blanche » pour lire les positions depuis le dessus. La carte représente le plateau, sans prétendre reproduire une géographie réelle.
3. **Cadrer et placer.** Dans « Cadre », ajuster la focale, la caméra et sa cible. « Adopter la vue libre » transforme la vue explorée en caméra de plan. Dans « Placement », régler position et orientation ; consulter la cible du regard, modifiable par JSON ou MCP. Le déplacement à la souris fonctionne sur le plateau. Vérifier 16:9 et 9:16. « Cadrer les personnages » recule la caméra pour les inclure dans le format courant, notamment en vertical.
4. **Diriger.** Dans « Prompt », préciser le jeu, l’éclairage et l’action. Le texte de base reprend déjà le plan et ses contraintes. Ajouter une intention concrète, par exemple : « Marvin regarde Carla ; lèvres au repos avant sa phrase, fermeture naturelle après. » Conserver les références MASTER dans « Références ».
5. **Enregistrer et exporter.** Cliquer « Enregistrer ». « Image PNG » exporte une vue ; « Paquet du plan » rassemble cadrage, JSON, prompt et références ; « Projet JSON » exporte le conducteur. Le PNG correspond à l’image sélectionnée. Le paquet inclut deux portraits MASTER, Marvin et Carla, et deux images tirées de V52, Ji et Dylan. Ces dernières sont des références de continuité, pas de nouveaux MASTER.
6. **Produire et revenir au studio.** Transmettre le paquet à l’agent disposant du connecteur Higgsfield. Lui faire vérifier le modèle et le coût du test, puis produire la prise choisie. Ajouter l’URL HTTPS reçue dans « Ajouter au contrôle ». Cette opération conserve un lien vers la prise ; elle ne l’approuve pas et ne monte pas automatiquement l’épisode.

## Relier le studio à un agent

L’adresse prévue est [le MCP du studio](https://angle-mort-controle-marvin-v50.guccimex.chatgpt.site/mcp), accessible avec les droits du compte. Le client de l’agent doit être configuré pour l’utiliser. Le connecteur Higgsfield reste une connexion distincte : la page du studio ne lance pas directement de génération.

| Outil du studio | Utilité |
|---|---|
| `get_project` | Lire le conducteur privé et sa révision. |
| `list_shots` | Trouver les plans, leurs temps et leurs prises. |
| `get_shot_package` | Obtenir prompt, caméra, acteurs, dialogues et références. |
| `update_shot` | Modifier la préparation : caméra, placements, prompt et notes. |
| `record_take` | Rattacher une URL de prise reçue ou écartée. |

Les écritures utilisent la révision lue pour éviter d’écraser un autre travail. Elles ne changent pas silencieusement les dialogues, les timecodes ou les validations artistiques. Exemple de consigne : « Lis P02_S04, prépare son paquet avec mes références, propose un test court, puis rattache la prise au même plan. »

## Continuer dans Blender

« Ouvrir dans Blender » télécharge le vrai fichier `ANGLE_MORT_STUDIO_V53.blend`. La scène principale est `ANGLE_MORT_S01_PREVIS` ; les scènes `SETVIEW_…` servent à consulter les sept plateaux. Les caméras et pivots s’éditent nativement. Le dossier complet contient les scripts permettant de réappliquer le JSON exporté :

```bash
blender -b --python scripts/build_studio.py -- \
  --out "$PWD" --update-only --project ../content/project.json
```

Lancer cette commande depuis le dossier Blender du pack, après avoir remplacé le JSON par la version exportée. Sauvegarder d’abord une copie du `.blend` si des modifications natives doivent être conservées. Aucun MCP Blender local n’est installé par le studio ; la mise à jour repose ici sur le script de traitement.

Repères : [sources ANGLE MORT](https://github.com/smokersklubs-dot/angle-mort), [modèles GLB dans Three.js](https://threejs.org/docs/pages/GLTFLoader.html), [ligne de commande Blender](https://docs.blender.org/manual/en/latest/advanced/command_line/), [architecture MCP](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/docs/2026-07-28/learn/architecture.mdx).
