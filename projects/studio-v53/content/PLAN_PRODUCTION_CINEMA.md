# ANGLE MORT — du studio aux plans cinéma

Le prochain résultat cinéma reste un extrait de Marvin convaincant, puis l’extension de la méthode aux autres plans. Le studio prépare cette fabrication : il stabilise le découpage, les cadres et la continuité. Il ne prouve pas que la bouche des vidéos existantes est corrigée. Le conducteur contient 42 nouveaux plans, leurs mouvements et leurs intentions ; leurs voix restent à produire.

## 1. Fermer le problème de bouche sur un seul plan

Prendre `E01_FINAL_P02`, « Même par les petites rues ? » : **2,5 secondes utiles**, images 2643–2703 à 24 i/s. Préparer le plan cinéma avant, la référence MASTER de Marvin, la référence de Carla pour le regard et l’audio approuvé exact.

Demander un essai de **5 à 10 secondes**, selon les durées proposées par le modèle, avec marge de repos avant et après. Extraire ensuite les 2,5 secondes utiles. Le cadrage blanc guide la composition ; il ne remplace pas le portrait MASTER et ne doit pas imposer un rendu de mannequin au film.

Comparer avant/après à vitesse normale, puis au ralenti : visage reconnaissable, lèvres réellement mobiles, grillz inférieurs suivant la mâchoire, fermeture qui masque naturellement les dents, regard vers Carla. Écouter la même voix. La présence des grillz n’impose pas leur exposition permanente. Une prise ratée reçoit une note précise avant la tentative suivante.

## 2. Valider la seconde phrase et le bloc final

Appliquer la méthode à `E01_FINAL_P04`, « On coupe par les petites rues. On peut pas rester là. » : **4,125 secondes**, images 2814–2913. Ce test plus long vérifie que l’articulation tient sur une phrase complète.

Reprendre ensuite seulement les plans nécessaires des 52 dernières secondes. Préserver les trois caméras A/M/C, les positions, vêtements, regards et dialogues retenus. Le mix approuvé reste la référence sonore ; une vidéo nouvellement générée ne remplace pas automatiquement sa voix. Remonter la première partie, puis contrôler ses 150 secondes en continu.

## 3. Produire la suite par familles de plans

| Partie | Travail cinéma à partir de la proposition |
|---|---|
| P02 — La route se ferme | Embarquement, quatre places cohérentes, dialogues d’habitacle, barrage et séparation. |
| P03 — Le mauvais choix | Marche et regards Ji–Carla, attente Marvin–Dylan, téléphone et patrouille. |
| P04 — Le port | Regroupement, même utilitaire, arrivée, réactions et attente finale. |

Pour chaque famille, retenir d’abord une image de décor et de personnages, puis une courte prise pilote. Réutiliser ces choix sur les plans voisins. Produire les dialogues nouveaux avec les identités vocales déjà retenues, puis les valider avant le lipsync. Garder les propositions textuelles clairement identifiées tant que cette décision n’est pas prise.

## 4. Choisir MAGI-2 sur un essai comparable

MAGI-2 peut être candidat si le catalogue du compte le propose et si son devis est avantageux pour les entrées requises. Aucune égalité de rendu ne se déduit du nom du modèle. Comparer un même plan, les mêmes références et le même audio ; examiner identité, articulation, stabilité, durée utile et nombre de reprises. Le coût pertinent est celui de la **prise retenue**, pas seulement celui d’une tentative. Aucun prix ni budget n’est supposé ici.

## 5. Monter et contrôler les deux formats

Assembler uniquement les prises retenues. Vérifier les dix minutes, les transitions entre les quatre parties, l’intelligibilité des voix et les niveaux sonores. Préparer le 16:9 et un 9:16 plein écran avec des cadrages adaptés, puis relire chaque fichier exporté avec son. Une prévisualisation blanche muette de dix minutes reste une animatique.

## 6. Garder un dossier réutilisable

| Dossier de travail | Contenu |
|---|---|
| `content/` | Conducteur JSON, canon, découpage et décisions. |
| `blender/` | `.blend`, scripts, GLB et rendus de préparation. |
| `plans/<id>/` | Paquet de référence, audio, essais numérotés et comparaison. |
| `montage/` | Sélection des prises et timecodes de réintégration. |
| `exports/` | Versions 16:9 et 9:16 contrôlées. |

Les trois derniers dossiers sont une organisation conseillée pour la production à venir. Ce système permet de revenir sur un plan sans reconstruire son contexte, et d’utiliser le même studio pour préparer une photo, un insert ou une scène dialoguée.

Références : [EDL V52 et plages exactes](https://github.com/smokersklubs-dot/angle-mort/blob/66199c9a5066c21c521cfe571ed6f41809fa4cd9/episodes/ep01/versions/v52/episode_v52_github_edl.json), [contraintes de bouche et de continuité](https://github.com/smokersklubs-dot/angle-mort/blob/66199c9a5066c21c521cfe571ed6f41809fa4cd9/web/controle-v50/dist/assets/bible_constraints.json), `CANON_CONTINUITE.md` et `PROPOSITION_600S.md`.
