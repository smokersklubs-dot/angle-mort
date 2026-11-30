from pathlib import Path
import json, math, hashlib, csv, copy

OUT = Path(__file__).resolve().parent
FPS = 24
COMMIT = '66199c9a5066c21c521cfe571ed6f41809fa4cd9'
BASE = f'https://github.com/smokersklubs-dot/angle-mort/blob/{COMMIT}/'
V48 = 'episodes/ep01/bibles/ANGLE_MORT_BIBLE_COMPLETE_V48_VALIDATION.xlsx'

CHARACTERS = [
 {'id':'marvin','canonicalId':'PERS-001','name':'Marvin « Le M »','previousNames':['Jonathan « Jo »','Dorian'],'role':'Faux protagoniste apparent, homme de terrain','visualRules':['Visage MASTER existant','Longues locks, musculature et tatouages existants','Grillz or haut et bas, exposition naturelle pendant la parole','Chaîne or, aucun accessoire emprunté à Ji'],'referenceStatus':'existing_2d_master','proxyStatus':'whitebox_not_master'},
 {'id':'ji','canonicalId':'PERS-002','name':'Jimy « Ji »','previousNames':['Kael'],'role':'Conducteur, stratège dont le rôle central reste discret','visualRules':['Visage MASTER existant','Cheveux courts, barbe courte, silhouette plus mince que Marvin','Cartier Giverny dorées, Rolex Datejust bicolore champagne','Aucun autre bijou, aucun grillz'],'referenceStatus':'existing_2d_master','proxyStatus':'whitebox_not_master'},
 {'id':'dylan','canonicalId':'PERS-003','name':'Dylan','previousNames':['Léo'],'role':'Jeune impatient, recherche de reconnaissance','visualRules':['Visage MASTER existant','Cornrows à motifs, silhouette mince','Jogging, sandales et bijoux propres à Dylan','Aucun grillz, ni Cartier ou Rolex de Ji'],'referenceStatus':'existing_2d_master','proxyStatus':'whitebox_not_master'},
 {'id':'carla','canonicalId':'PERS-004','name':'Carla','previousNames':['Karla','Naïa'],'role':'Interface et connaissance du terrain','visualRules':['Visage MASTER existant','1,78 m ; longues locks coiffées selon référence','Manucure et bijoux discrets existants','Tenue raccord à la fin de V52 ; pas de changement de coiffure'],'referenceStatus':'existing_2d_master','proxyStatus':'whitebox_not_master'}
]
SETS = [
 ('station_service','Station-service','SET-EP01-01','Pompes hors service, file, pénurie ; lumière d’aube.','AM_V22_EP01_ASSETS!A5:G5'),
 ('ti_marche','Le Ti Marché et sa rue','SET-EP01-02','Devanture, trottoir, rue latérale ; raccord à la fin V52.','AM_V22_EP01_ASSETS!A6:G6'),
 ('utilitaire','Habitacle de l’utilitaire noir','SET-EP01-03','Quatre places ; conduite à gauche ; Ji devant à gauche, Carla devant à droite, Marvin et Dylan derrière.','AM_V22_EP01_ASSETS!A7:G7'),
 ('carrefour_bloque','Carrefour bloqué','SET-EP01-04','Barrages, véhicules et deux fourgons ; même utilitaire arrêté en retrait.','AM_V22_EP01_ASSETS!A8:G8'),
 ('petites_rues','Ruelle et ateliers','SET-EP01-05','Murs et accès secondaire ; continuité de la marche Ji–Carla.','AM_V22_EP01_ASSETS!A9:G9'),
 ('route_port','Route du port','SET-EP01-06-APPROCHE','Approche du même accès portuaire ; prolongement proposé, pas une carte géographique réelle.','AM_V22_EP01_SHOTLIST!A35:M35'),
 ('port_controle','Accès portuaire','SET-EP01-06','Grilles, file, contrôles, grues et entrepôts ; contenu de caisse et identité du contact restent hors champ.','AM_V22_EP01_ASSETS!A10:G10')
]

CAMERAS = {
 'station_service': {'A':([7,5,10],[0,1,0],35),'M':([3,1.7,5],[0,1.2,0],50)},
 'ti_marche': {'A':([0,1.8,6.4],[0,1.45,0],35),'M':([-0.1,1.67,2.9],[-1.1,1.62,0],65),'C':([0.1,1.67,2.9],[1.1,1.62,0],65),'B':([5.5,2,4.5],[0,1.2,0],35)},
 'utilitaire': {'A':([0,1.6,2.8],[0,1.35,0],28),'M':([0.5,1.6,0.35],[-0.48,1.38,-0.68],50),'C':([-0.65,1.6,1.55],[0.48,1.38,0.65],50),'J':([0.65,1.6,1.55],[-0.48,1.38,0.65],50),'D':([-0.5,1.6,0.35],[0.48,1.38,-0.68],50),'R':([0,1.62,0.4],[0,1.35,-0.68],28),'I':([0.2,1.75,1.1],[-0.4,0.95,1.2],65)},
 'carrefour_bloque': {'A':([8,4.6,10],[0,1,1.5],35),'M':([0.4,1.7,4.3],[-1.5,1.55,-0.7],60),'D':([-0.3,1.7,4.3],[1.5,1.55,-0.7],60),'B':([5,1.8,5],[0,1.3,0],35),'I':([1.1,1.6,0.5],[1.5,1.1,-0.7],70),'P':([7,1.8,7],[0,1.2,6],50)},
 'petites_rues': {'A':([0,2,10],[0,1.5,0],35),'C':([-1.3,1.72,9],[0.65,1.58,5.5],50),'J':([1.3,1.72,9],[-0.65,1.58,5.5],50),'I':([-0.5,1.8,6.6],[0.65,1.1,5.5],70),'R':([0,2,-9],[0,1.5,0],35)},
 'route_port': {'A':([7,4,-9],[0,1,1],35)},
 'port_controle': {'A':([8,5,11],[0,1.5,1],35),'B':([5,1.8,8],[0,1.3,4],50),'I':([3,1.7,7],[0,1.4,5],65)}
}

SEATS={'ji':[-0.48,0,0.65],'carla':[0.48,0,0.65],'marvin':[-0.48,0,-0.68],'dylan':[0.48,0,-0.68]}
STREET={'ji':[-1.5,0,1],'carla':[1.5,0,1],'marvin':[-1.5,0,-0.7],'dylan':[1.5,0,-0.7]}

def camera(set_id, key):
 p,t,f=CAMERAS[set_id][key]
 return {'id':f'{set_id}_{key}','position':p.copy(),'target':t.copy(),'focalMm':f,'sensorHeightMm':20.25,'movement':'locked','geometryStatus':'proposed_previsualization'}

def actor(actor_id, set_id, motion='idle', target=None, position=None, yaw=0):
 if position is None:
  if set_id in ('utilitaire','route_port','port_controle'):position=SEATS[actor_id]
  elif set_id=='ti_marche':position={'marvin':[-1.1,0,0],'carla':[1.1,0,0],'ji':[-2.8,0,-0.5],'dylan':[2.8,0,-0.5]}[actor_id]
  elif set_id=='petites_rues':position=[-0.65 if actor_id=='ji' else 0.65,0,5.5]
  else:position=STREET[actor_id]
 result={'id':actor_id,'position':position.copy(),'yaw':yaw,'motion':motion,'gaze':{'targetActorId':target} if target else {'targetPoint':[position[0],1.55,position[2]+5]},'pose':'seated' if set_id in ('utilitaire','route_port','port_controle') else 'standing','geometryStatus':'whitebox_not_master'}
 return result

def lineup(set_id, ids=('ji','carla','marvin','dylan')):
 return [actor(i,set_id) for i in ids]

def walk(a, duration, start, end, yaw=0):
 a['position']=start.copy();a['yaw']=yaw;a['motion']='walk';a['pose']='standing'
 a['keyframes']=[{'frame':0,'position':start.copy(),'yaw':yaw,'motion':'walk'},{'frame':duration*FPS-12,'position':end.copy(),'yaw':yaw,'motion':'walk'},{'frame':duration*FPS,'position':end.copy(),'yaw':yaw,'motion':'idle'}]
 a['gaze']={'targetPoint':[end[0],1.55,end[2]+(4 if yaw==0 else -4)]}
 return a

# Each row is: seconds, set, camera, action, speaker, text, source shot rows.
P2=[
 (8,'ti_marche','A','Raccord après « Il sait déjà. » : même devanture, Marvin à gauche et Carla à droite. L’utilitaire attend au bord de la rue ; bref regard vers Ji.',None,None,[15]),
 (8,'ti_marche','B','Dylan libère la place avant droite pour Carla et rejoint l’arrière droit. Marvin rejoint l’arrière gauche. Montrer l’échange de sièges avant l’ellipse.',None,None,[15]),
 (12,'utilitaire','A','Quatre personnages à bord. Ji conduit lentement, Carla regarde les fumées devant eux ; Marvin et Dylan restent à l’arrière.',None,None,[15]),
 (11,'utilitaire','M','Marvin demande le temps restant ; il s’adresse à Ji par le centre de l’habitacle. Bouche fermée avant puis retour au repos.', 'marvin','Il nous reste combien de temps ?',[16]),
 (9,'utilitaire','J','Ji répond sans quitter la circulation des yeux. Interprétation proposée pour ce découpage : le délai concerne le rendez-vous au port.', 'ji','Moins d’une heure.',[17]),
 (11,'utilitaire','D','Dylan propose un contact carburant. Son empressement doit rester plus visible que la fiabilité de son idée.', 'dylan','J’ai un contact. Il peut nous trouver du carburant.',[18]),
 (11,'utilitaire','C','Carla rejette la zone industrielle et garde l’attention sur la route.', 'carla','Pas dans la zone industrielle. Avec les barrages, on n’en ressortira pas.',[19]),
 (11,'utilitaire','M','Marvin recadre Dylan. Ji reste conducteur, la confrontation appartient à Marvin.', 'marvin','Tu veux nous envoyer où, sans savoir qui nous attend ?',[20]),
 (11,'carrefour_bloque','A','Le carrefour est bloqué : barrages, voitures et deux fourgons. L’utilitaire s’arrête en retrait, avant le carrefour.',None,None,[21]),
 (11,'utilitaire','C','Carla propose une reconnaissance à pied ; elle indique une rue praticable sans promettre un passage certain.', 'carla','Je passe à pied. On peut encore rejoindre les ateliers par la ruelle.',[22]),
 (12,'utilitaire','J','Ji répartit les rôles en voix basse, sans démonstration de pouvoir.', 'ji','Carla, je viens. Marvin, tu restes avec Dylan. Personne ne bouge l’utilitaire.',[23]),
 (12,'carrefour_bloque','B','Moteur coupé. Ji sort côté conducteur ; Carla côté passager. Marvin et Dylan descendent à l’arrière. Raccorder chaque porte à son siège.',None,None,[24]),
 (11,'carrefour_bloque','A','Deux groupes se forment. Marvin se place près de l’utilitaire avec Dylan ; Ji et Carla prennent la ruelle.', 'marvin','Vous revenez ici.',[24]),
 (12,'petites_rues','A','Ji et Carla quittent le carrefour à pied. Le cadre garde leur trajectoire lisible ; la séparation clôt la partie.',None,None,[24,25])
]
P3=[
 (11,'petites_rues','A','Ji et Carla avancent d’un pas rapide, sans course. La ruelle continue le trajet établi à la fin de P02.',None,None,[25]),
 (12,'petites_rues','C','Au coin de l’atelier, Carla décrit l’accès secondaire. Elle s’arrête pour parler, puis regarde l’issue.', 'carla','La ruelle ressort derrière les hangars. Le contrôle est sur l’axe principal.',[26]),
 (10,'petites_rues','J','Ji revient à la pénurie. Bref poignet visible, sans insert qui transforme la Rolex en indice artificiel.', 'ji','Et pour le carburant ?',[27]),
 (12,'petites_rues','C','Carla confirme une disponibilité à un prix élevé. Le contact garde son anonymat.', 'carla','Un contact peut nous dépanner. Mais il double le prix.',[28]),
 (10,'petites_rues','I','Carla consulte son téléphone hors axe de lecture. Aucun nom, message nouveau ou voix de contact n’est montré. Ji surveille la sortie.',None,None,[28]),
 (10,'carrefour_bloque','M','Marvin surveille la rue à côté de l’utilitaire arrêté. Il reste en position de protection, sans nouvelle action violente.',None,None,[29]),
 (10,'carrefour_bloque','I','Dylan consulte son téléphone avec impatience. Insert mains et écran non lisible ; ses propres bijoux seulement.',None,None,[30]),
 (13,'carrefour_bloque','D','Dylan propose de payer tout de suite pour reprendre l’initiative.', 'dylan','Je lui envoie l’argent maintenant. On gagne du temps.',[31]),
 (13,'carrefour_bloque','M','Marvin refuse et reprend la maîtrise de l’échange. Grillz haut et bas présents, naturellement masqués au repos.', 'marvin','Tu n’envoies rien. On attend leur retour.',[32]),
 (8,'carrefour_bloque','D','Dylan encaisse le refus sans répondre. Sa réaction ne constitue ni aveu ni trahison.',None,None,[33]),
 (12,'carrefour_bloque','P','Une patrouille approche et traverse le champ au loin. Les deux personnages restent au même bord de rue.',None,None,[34]),
 (10,'carrefour_bloque','I','Dylan baisse son téléphone lorsque la patrouille passe. Marvin ne surjoue pas la menace.',None,None,[34]),
 (9,'petites_rues','R','Ji et Carla reviennent par le trajet reconnu. Le retour est montré en plan à deux avant de retrouver le véhicule.',None,None,[28,34]),
 (10,'carrefour_bloque','A','Ji et Carla s’arrêtent à l’angle pendant que la patrouille finit de passer. Marvin les voit ; les quatre restent séparés par quelques mètres.',None,None,[34,35])
]
P4=[
 (10,'carrefour_bloque','B','La patrouille passée, le groupe rejoint les mêmes places dans l’utilitaire. Carla confirme que le carburant est réservé ; aucun achat ni remplissage n’est inventé à l’image.', 'carla','Il peut garder le carburant. Pas longtemps.',[35,36]),
 (12,'route_port','A','Le même utilitaire noir reprend la route au ralenti. Transition géographique vers l’accès portuaire.',None,None,[35]),
 (11,'utilitaire','A','Ji conduit, Carla observe. La décision relie la disponibilité du carburant au détour par le port.', 'ji','On va au port. Après, on récupère l’essence.',[36]),
 (10,'utilitaire','R','Marvin fait signe à Dylan de ranger son téléphone. Raccord de sièges et regards ; aucun nouveau message.',None,None,[37]),
 (12,'port_controle','A','L’utilitaire arrive dans la file. Grilles, grues et véhicules donnent une géographie claire du contrôle.',None,None,[38]),
 (12,'port_controle','B','Des policiers figurants vérifient papiers et coffres des véhicules devant eux. Pas de visage secondaire défini ni de dialogue attribué.',None,None,[39]),
 (11,'utilitaire','C','Carla reconnaît que le dispositif a changé ; son regard va du contrôle à Ji.', 'carla','Ça a changé depuis ce matin.',[40]),
 (12,'utilitaire','M','Marvin exprime son inquiétude, puis observe le contrôle. Garder son statut de centre apparent de la scène.', 'marvin','Ça sent mauvais.',[41]),
 (10,'port_controle','I','Détail de la barrière et de la file qui se resserre. L’utilitaire avance d’une seule longueur puis s’immobilise.',None,None,[38,39]),
 (12,'utilitaire','J','Ji vérifie le rétroviseur et la route. Son anticipation reste discrète ; rien n’établit qu’il connaît l’issue.',None,None,[42]),
 (13,'utilitaire','J','Ji donne l’ordre final calmement. Pas de zoom héroïque et pas de révélation sur son passé.', 'ji','Personne ne bouge un muscle sans mon signal.',[42]),
 (10,'utilitaire','R','Marvin et Dylan attendent. Réactions muettes au signal ; bouches au repos.',None,None,[43]),
 (8,'utilitaire','C','Carla garde les yeux sur le contrôle, puis vers Ji. Dernier regard sans commentaire.',None,None,[43]),
 (7,'port_controle','A','L’utilitaire attend derrière la grille. Plan fixe, puis fondu au noir sur la dernière seconde. Le cycle « À sec » se ferme sur un cliffhanger.',None,None,[44])
]

sources=[{'id':'bible_v48','title':'Bible complète V48','repoPath':V48,'url':BASE+V48,'sha256':hashlib.sha256((OUT/'sources/ANGLE_MORT_BIBLE_COMPLETE_V48_VALIDATION.xlsx').read_bytes()).hexdigest()},
 {'id':'bible_v20','title':'Bible historique de saison V20','repoPath':'archives/sources/ANGLE_MORT_Bible_V20_Saison1_Synopsis_Sequencier.xlsx','url':BASE+'archives/sources/ANGLE_MORT_Bible_V20_Saison1_Synopsis_Sequencier.xlsx','sha256':hashlib.sha256((OUT/'sources/ANGLE_MORT_Bible_V20_Saison1_Synopsis_Sequencier.xlsx').read_bytes()).hexdigest(),'status':'historical_format_superseded_by_v22'},
 {'id':'scenario_v1','title':'Scénario de travail V1','repoPath':'archives/sources/SCENARIO_EP01_V1.md','url':BASE+'archives/sources/SCENARIO_EP01_V1.md','status':'historical_alternative_not_reused'},
 {'id':'v52_edit','title':'Montage existant EP01 V52','repoPath':'episodes/ep01/versions/v52/episode_v52_github_edl.json','url':BASE+'episodes/ep01/versions/v52/episode_v52_github_edl.json','sha256':hashlib.sha256((OUT/'sources/episode_v52_github_edl.json').read_bytes()).hexdigest()},
 {'id':'constraints_v50','title':'Contraintes et hiérarchie des sources','repoPath':'web/controle-v50/dist/assets/bible_constraints.json','url':BASE+'web/controle-v50/dist/assets/bible_constraints.json'}]

project={'schemaVersion':'1.0','id':'angle-mort-studio-s1-v1','title':'ANGLE MORT · Studio « À sec »','language':'fr','version':'1.0-draft','fps':24,'totalFrames':14400,'durationSeconds':600,
 'coordinateSystem':{'up':'Y','units':'meters','actorForward':'+Z','blenderTransform':'(x, -z, y)'},
 'status':'preproduction','scope':'150 secondes de montage existant + 450 secondes de suite proposée. Prévisualisation 3D, pas rendu cinéma validé.',
 'formatDecision':{'totalSeconds':600,'existingSeconds':150,'newSeconds':450,'parts':4,'partSeconds':150,'rationale':'Demande actuelle de suite jusqu’à dix minutes. Réemploi du découpage V22 conservé dans V48. Le format historique 8 × 45–50 minutes est explicitement remplacé en V22.','sourceRefs':['bible_v48:AM_V22_GUIDELINES!C7:D7','bible_v48:AM_V22_GUIDELINES!C23:D23','bible_v48:V47_01_TIMELINE!A2']},
 'geometryStatus':'proposed_metric_whitebox_not_measured_real_set','characters':CHARACTERS,
 'sets':[{'id':i,'name':n,'sourceSetId':sid,'description':desc,'status':'draft_whitebox','sourceRefs':['bible_v48:'+ref]} for i,n,sid,desc,ref in SETS],
 'chapters':[{'id':'P01','title':'Plus une goutte','startFrame':0,'endFrame':3600,'status':'existing_edit'}, {'id':'P02','title':'La route se ferme','startFrame':3600,'endFrame':7200,'status':'draft_preproduction'}, {'id':'P03','title':'Le mauvais choix','startFrame':7200,'endFrame':10800,'status':'draft_preproduction'}, {'id':'P04','title':'Le port','startFrame':10800,'endFrame':14400,'status':'draft_preproduction'}],
 'sources':sources,'shots':[],
 'productionNotes':['Les proxies blancs ne sont pas les visages MASTER.','Les voix et fichiers audio approuvés de V52 sont conservés. Aucune voix nouvelle n’est produite pour la suite.','Les dialogues proposés sont des textes de travail à enregistrer dans les identités vocales déjà retenues.','Les mesures 3D et les caméras de prévisualisation ne sont pas une reconstitution métrique des images tournées.','Les 42 nouveaux plans restent à valider avant génération cinéma.','Le contenu de la caisse, l’identité du contact et le passé de Ji ne sont pas révélés.'],
 'media':{'existingEpisode':{'id':'EP01_V52','durationFrames':3600,'videoRepoPath':'episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4','videoUrl':f'https://raw.githubusercontent.com/smokersklubs-dot/angle-mort/{COMMIT}/episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4','audioStatus':'existing_approved_mix_preserve','visualApprovalStatus':'mouth_correction_requires_review'}},
 'outputTargets':[{'id':'youtube','aspect':'16:9','width':1920,'height':1080,'fps':24,'status':'planned_final_export'},{'id':'tiktok','aspect':'9:16','width':1080,'height':1920,'fps':24,'status':'alternate_framing_required'}]
}

baseline=[('S01',0,288,'station_service','A','Station-service à l’aube et pénurie.',[],5,None),('S02',288,624,'station_service','M','Automobilistes et attente.',[],6,None),('S03',624,936,'utilitaire','I','Jauge, Ji au volant et Dylan passager avant.',['ji','dylan'],7,None),('S04_PRE',936,1029,'utilitaire','C','Début de scène Dylan conservé du montage source.',['ji','dylan'],8,None),('DYLAN_DIALOGUE',1029,1188,'utilitaire','C','Dylan dans l’utilitaire ; prise et voix existantes.',['ji','dylan'],8,'DYLAN_DIALOGUE'),('WATCH_INSERT',1188,1245,'utilitaire','I','Insert de la montre retenu dans V52.',['ji'],8,'WATCH_INSERT'),('DYLAN_REACTION',1245,1345,'utilitaire','C','Réaction muette de Dylan ; pas de répétition de sa phrase.',['ji','dylan'],8,'DYLAN_REACTION'),('JI_DIALOGUE',1345,1753,'utilitaire','J','Ji conducteur ; prise et voix existantes.',['ji','dylan'],9,'JI_DIALOGUE'),('S06_CONSOLE',1753,1993,'utilitaire','I','Téléphone de Ji, notification et console V52.',['ji'],10,'S06_CONSOLE'),('S07',1993,2352,'ti_marche','C','Carla devant l’épicerie.',['carla'],11,'ORIGINAL_1993_2352')]
existing_lines=[('dylan',43.8,45.56,'On va pas faire le port avec ça.'),('ji',61.3,64.1877,'Si on tourne pour rien, on finit à pied.'),('marvin',101.35,104.85,'Carla, dis-moi que t’as du nouveau. Ça passe ou pas ?'),('carla',105.9,109.55,'Non. Derrière l’épicerie, c’est bloqué.'),('marvin',110.55,112.3,'Même par les petites rues ?'),('carla',113.1,114.35,'Faut voir.'),('marvin',117.8,120.85,'On coupe par les petites rues. On peut pas rester là.'),('carla',122.25,125.35,'Tu vois le barrage ? Ils nous attendent au tournant.'),('marvin',126.9,128.85,'Alors tu proposes quoi ?'),('carla',129.7,132.35,'De réfléchir avant de foncer.'),('carla',139.321,140.7316,'Il sait déjà.')]
finalcuts=[('P01',2352,2643,'A','Plan à deux, premières répliques.'),('P02',2643,2703,'M','Marvin : « Même par les petites rues ? »'),('P03',2703,2814,'C','Carla : « Faut voir. »'),('P04',2814,2913,'M','Marvin : « On coupe par les petites rues. »'),('P05',2913,3034,'C','Carla montre le risque au barrage.'),('P06',3034,3101,'M','Marvin demande une solution.'),('P07',3101,3282,'C','Carla demande de réfléchir.'),('P08',3282,3600,'A','Plan à deux et « Il sait déjà. »')]

def existing_shot(sid,start,end,set_id,cam,action,ids,refs,kind):
 actors=lineup(set_id,ids)
 for a in actors:
  if a['id']=='dylan' and start<1992:
   a['position']=[0.48,0,0.65]
  if set_id=='ti_marche' and 'marvin' in ids and 'carla' in ids:
   a['gaze']={'targetActorId':'carla' if a['id']=='marvin' else 'marvin'}
   a['yaw']=math.pi/2 if a['id']=='marvin' else -math.pi/2
 dialogue=[]
 for speaker,st,en,txt in existing_lines:
  if start <= round(st*FPS) < end:
   dialogue.append({'speaker':speaker,'text':txt,'startFrame':round(st*FPS)-start,'endFrame':min(round(en*FPS),end)-start,'status':'existing_approved_text','audioUrl':None,'audioSource':'EP01_V52','timingStatus':'reference_audio_window_not_phoneme_alignment'})
 return {'id':sid,'chapterId':'P01','sceneId':sid,'setId':set_id,'startFrame':start,'endFrame':end,'durationFrames':end-start,'camera':camera(set_id,cam),'actors':actors,'action':action,'dialogue':dialogue,'status':'existing_edit','renderStatus':'reference_only','inventoryPrecision':kind,'sourceRefs':refs,'mediaRef':'EP01_V52','mediaInFrame':start,'mediaOutFrame':end,'continuityNotes':['Le montage cinéma V52 prime sur les proxies et les coordonnées 3D.']}

for sid,st,en,set_id,cam,action,ids,row,edl_id in baseline:
 refs=[f'bible_v48:V47_01_TIMELINE!A{row}:M{row}']
 if edl_id:refs.append('v52_edit:segments.'+edl_id)
 else:refs.append('v52_edit:segments.ORIGINAL_0000_1029')
 project['shots'].append(existing_shot('E01_'+sid,st,en,set_id,cam,action,ids,refs,'v52_exact_edit_cut' if edl_id else 'reference_subdivision_within_original_0000_1029'))
for sid,st,en,cam,action in finalcuts:
 project['shots'].append(existing_shot('E01_FINAL_'+sid,st,en,'ti_marche',cam,action,['marvin','carla'],['v52_edit:final_block_98_150'],'v52_exact_edit_cut'))

start=3600
for chapter, rows in [('P02',P2),('P03',P3),('P04',P4)]:
 for index,(seconds,set_id,cam,action_text,speaker,words,refs) in enumerate(rows,1):
  sid=f'{chapter}_S{index:02d}'
  ids=('ji','carla') if set_id=='petites_rues' else ('ji','carla','marvin','dylan')
  actors=lineup(set_id,ids)
  dialogue=[]
  if speaker:
   # About 2.8 words/s with silent pre-roll and >=0.75 s post-roll. All are provisional.
   duration=min(seconds-2.75,max(1.4,len(words.split())/2.8))
   dialogue=[{'speaker':speaker,'text':words,'startFrame':36,'endFrame':round((1.5+duration)*24),'status':'proposed','audioUrl':None,'timingStatus':'editorial_placeholder_not_recorded'}]
   for a in actors:
    a['motion']='talk' if a['id']==speaker else 'listen'
    if a['id']==speaker:
     dest={'marvin':'dylan' if chapter=='P03' else 'ji','carla':'ji','ji':'carla','dylan':'marvin'}[speaker]
     a['gaze']={'targetActorId':dest}
     a['speechWindows']=[{'startFrame':dialogue[0]['startFrame'],'endFrame':dialogue[0]['endFrame']}]
     a['mouthRestOutsideSpeech']=True
    else:a['gaze']={'targetActorId':speaker}
  shot={'id':sid,'chapterId':chapter,'sceneId':f'{chapter}_{set_id}','setId':set_id,'startFrame':start,'endFrame':start+seconds*24,'durationFrames':seconds*24,'camera':camera(set_id,cam),'actors':actors,'action':action_text,'dialogue':dialogue,'status':'draft_preproduction','renderStatus':'whitebox_only','sourceRefs':[f'bible_v48:AM_V22_EP01_SHOTLIST!A{r}:M{r}' for r in refs],'continuityNotes':['Même matin, même météo, mêmes vêtements que V52.','Tout déplacement ou cadrage métrique est une proposition de mise en scène.'],'soundNotes':['Ambiance du lieu à produire ; voix nouvelles non enregistrées.']}
  if set_id in ('utilitaire','route_port','port_controle'):shot['seatMap']={'driver':'ji','frontPassenger':'carla','rearLeft':'marvin','rearRight':'dylan'}
  if speaker=='marvin':shot['continuityNotes'].append('Mâchoire basse et grillz inférieurs solidaires ; repos avant/après, lèvres mobiles, regard vers interlocuteur. Le proxy ne valide pas le lipsync cinéma.')
  if chapter=='P02' and index==1:
   shot['actors']=[actor('marvin',set_id,target='carla',yaw=math.pi/2),actor('carla',set_id,target='marvin',yaw=-math.pi/2)]
  if chapter=='P02' and index==2:
   shot['actors']=[walk(actor('dylan',set_id),seconds,[1.4,0,0.8],[1.4,0,-1],math.pi),walk(actor('carla',set_id),seconds,[1.1,0,2],[1.4,0,0.8],math.pi),walk(actor('marvin',set_id),seconds,[-1.1,0,2],[-1.4,0,-1],math.pi)]
   shot['continuityNotes'].append('Ce raccord d’embarquement est un ajout proposé pour expliquer Dylan avant dans P01 puis derrière dans P02.')
  if chapter=='P02' and index==12:
   for a in shot['actors']:
    a['keyframes']=[{'frame':0,'position':SEATS[a['id']].copy(),'yaw':0,'motion':'idle'},{'frame':seconds*24-24,'position':STREET[a['id']].copy(),'yaw':0,'motion':'walk'},{'frame':seconds*24,'position':STREET[a['id']].copy(),'yaw':0,'motion':'idle'}]
  if chapter=='P02' and index==13:
   for a in shot['actors']:
    if a['id'] in ('ji','carla'):walk(a,seconds,a['position'],[a['position'][0],0,6])
  if (chapter=='P02' and index==14) or (chapter=='P03' and index==1):
   for a in shot['actors']:walk(a,seconds,[a['position'][0],0,-5.5],[a['position'][0],0,5.5])
   shot['camera']['movement']='proposed_dolly_back'
   shot['camera']['keyframes']=[{'frame':0,'position':[0,2,0],'target':[0,1.5,-5.5]},{'frame':seconds*24,'position':[0,2,11],'target':[0,1.5,5.5]}]
  if chapter=='P03' and index==13:
   for a in shot['actors']:walk(a,seconds,[a['position'][0],0,5.5],[a['position'][0],0,-4.5],math.pi)
  if chapter=='P03' and 6<=index<=12:
   shot['actors']=[a for a in shot['actors'] if a['id'] in ('marvin','dylan')]
   for a in shot['actors']:a['gaze']={'targetActorId':'dylan' if a['id']=='marvin' else 'marvin'}
  if chapter=='P03' and index==14:
   for a in shot['actors']:
    if a['id'] in ('ji','carla'):a['position']=[a['position'][0],0,6];a['gaze']={'targetPoint':[0,1.5,6]}
  if chapter=='P04' and index==1:
   for a in shot['actors']:
    a['keyframes']=[{'frame':0,'position':STREET[a['id']].copy(),'yaw':math.pi,'motion':'walk'},{'frame':seconds*24-24,'position':SEATS[a['id']].copy(),'yaw':0,'motion':'idle'},{'frame':seconds*24,'position':SEATS[a['id']].copy(),'yaw':0,'motion':'idle'}]
  if chapter=='P04' and index==2:
   shot['vehicles']=[{'id':'utilitaire_noir','startPosition':[0,0,-4],'endPosition':[0,0,5],'yaw':0,'motion':'drive_slow'}]
  if chapter=='P04' and index==14:shot['transition']={'type':'fade_to_black','startFrame':seconds*24-24,'endFrame':seconds*24}
  project['shots'].append(shot);start+=seconds*24

assert start==14400
assert len([s for s in project['shots'] if s['status']=='draft_preproduction'])==42
assert sum(s['durationFrames'] for s in project['shots'])==14400
for a,b in zip(project['shots'],project['shots'][1:]):assert a['endFrame']==b['startFrame'],(a['id'],b['id'])
for s in project['shots']:
 assert s['endFrame']-s['startFrame']==s['durationFrames']
 for d in s['dialogue']:assert 0<=d['startFrame']<d['endFrame']<=s['durationFrames'],s['id']
(OUT/'project.json').write_text(json.dumps(project,ensure_ascii=False,indent=2)+'\n')
with (OUT/'shotlist_600s.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Plan','Partie','Début_s','Fin_s','Durée_s','Décor','Caméra','Focale_mm','Personnages','Action','Dialogue','Statut','Sources'])
 for s in project['shots']:w.writerow([s['id'],s['chapterId'],s['startFrame']/24,s['endFrame']/24,s['durationFrames']/24,s['setId'],s['camera']['id'],s['camera']['focalMm'],', '.join(a['id'] for a in s['actors']),s['action'],' / '.join(d['speaker']+' : '+d['text'] for d in s['dialogue']),s['status'],' ; '.join(s['sourceRefs'])])
validation={'fps':24,'totalFrames':14400,'existingFrames':3600,'newFrames':10800,'newShotCount':42,'existingReferenceSegments':18,'noGapsOrOverlaps':True,'newDialogueAudioPresent':False,'newDialogueStatus':'proposed','whiteboxIsFinalCinema':False}
validation['projectSha256']=hashlib.sha256((OUT/'project.json').read_bytes()).hexdigest()
validation['cameraFramingCorrections']=[{'shotId':sid,'focalMm':28,'status':'authorized_previsualization_adjustment'} for sid in ['P04_S04','P04_S12']]
(OUT/'validation_content.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(validation,ensure_ascii=False))
