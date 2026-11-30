import trimesh, numpy as np, json, matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pathlib import Path
out=Path('/mnt/data'); scene=trimesh.Scene()
def box(name,center,size,color):
 m=trimesh.creation.box(extents=size);m.apply_translation(center);m.visual.face_colors=color;scene.add_geometry(m,geom_name=name)
def wall_horizontal(name,y,x0,x1,opens=[],h=2.9,t=.12):
 p=x0
 for i,(a,b,kind) in enumerate(sorted(opens)):
  if a>p:box(name+f'_solid{i}',((p+a)/2,y,h/2),(a-p,t,h),[194,178,149,255])
  if kind=='window':
   box(name+f'_sill{i}',((a+b)/2,y,.45), (b-a,t,.9),[194,178,149,255]);box(name+f'_lintel{i}',((a+b)/2,y,2.5),(b-a,t,.8),[194,178,149,255])
   box(name+f'_glass{i}',((a+b)/2,y,1.5),(b-a,.025,1.2),[83,170,196,135])
  else:box(name+f'_lintel{i}',((a+b)/2,y,2.65),(b-a,t,.5),[194,178,149,255])
  p=b
 if x1>p:box(name+'_last',((p+x1)/2,y,h/2),(x1-p,t,h),[194,178,149,255])
def wall_vertical(name,x,y0,y1,opens=[],h=2.9,t=.12):
 p=y0
 for i,(a,b,kind) in enumerate(sorted(opens)):
  if a>p:box(name+f'_solid{i}',(x,(p+a)/2,h/2),(t,a-p,h),[194,178,149,255])
  if kind=='window':
   box(name+f'_sill{i}',(x,(a+b)/2,.45),(t,b-a,.9),[194,178,149,255]);box(name+f'_lintel{i}',(x,(a+b)/2,2.5),(t,b-a,.8),[194,178,149,255]);box(name+f'_glass{i}',(x,(a+b)/2,1.5),(.025,b-a,1.2),[83,170,196,135])
  else:box(name+f'_lintel{i}',(x,(a+b)/2,2.65),(t,b-a,.5),[194,178,149,255])
  p=b
 if y1>p:box(name+'_last',(x,(p+y1)/2,h/2),(t,y1-p,h),[194,178,149,255])
box('floor_main',(8,4,-.09),(16,8,.18),[220,206,184,255]);box('terrace',(8,-2.25,-.09),(16,4.5,.18),[207,165,112,255])
wall_horizontal('south',0,0,16,[(1.5,3,'window'),(3.7,5.3,'door'),(7,8.2,'window')]);wall_horizontal('north',8,0,16,[(1,3,'window'),(5.7,7.5,'window'),(13.95,15.05,'door')]);wall_vertical('west',0,0,8,[(4,5.8,'window')]);wall_vertical('east',16,0,8)
wall_vertical('partition_x9',9,0,8,[(1,2,'door'),(4.9,6.1,'door')]);wall_vertical('partition_x12',12,0,3,[(1,2,'door')]);wall_vertical('partition_x13',13,3,8,[(5.1,6.1,'door')]);wall_horizontal('partition_y3_P04_SOLID',3,9,16)
# Fixtures from Bible; exact proposed envelopes where known
box('counter',(7.9,4.9,.55),(1.2,2.8,1.1),[123,74,39,255]);
for name,coords in [('cooking',(9.2,11.7,7.15,7.7)),('sink',(9.2,11,3.5,4.15)),('fridge',(11.55,12.7,6.5,7.3)),('prep',(10.55,11.75,4.45,5.15))]:
 x0,x1,y0,y1=coords;box(name,((x0+x1)/2,(y0+y1)/2,.48),(x1-x0,y1-y0,.96),[127,149,159,255])
for i,(x,y) in enumerate([(13.7,4.1),(15,4.1),(13.7,7)]):box('shelf_'+str(i),(x,y,1.0),(.5,1.15,2),[147,115,73,255])
# sanitary wall is schematic; avoids inventing an unverified door
box('sanitary_divider_concept',(14.6,1.5,1.2),(.09,3,2.4),[181,187,181,255])
box('sink_sanitary',(12.6,2.15,.45),(.55,.5,.9),[232,233,230,255]);box('toilet_sanitary',(15.2,1.95,.4),(.55,.65,.8),[232,233,230,255])
cameras={'C1':((1,1,1.65),(8,5,1.3)),'C2':((1,7.1,1.65),(4.5,0,1.4)),'C3':((8,7.2,1.65),(2,4,1.4)),'C4':((8,1.1,1.65),(8,5,1.3)),'C5':((10,1,1.65),(12,1.5,1.3)),'C6':((14,1,1.65),(12,1.5,1.3)),'C7':((10,6.8,1.65),(12,5.6,1.3)),'C8':((14.7,6.8,1.65),(13,5.6,1.3))}
scene.export(str(out/'SET004_Maquette_Geometrique_V1.glb'))
with open(out/'SET004_Cameras_C1-C8.json','w') as f:json.dump({'unit':'m','coordinates':'x east, y north, z up','geometry':'V3','note':'Camera targets are proposed; sanitary divider is conceptual; no regulatory validation','cameras':{k:{'position':v[0],'target':v[1]} for k,v in cameras.items()}},f,indent=2,ensure_ascii=False)
fig,ax=plt.subplots(figsize=(12,7));ax.set_aspect('equal')
for x,y,w,h,c in [(0,0,9,8,'#e9d2ac'),(9,3,4,5,'#c6dfe4'),(13,3,3,5,'#e5e0ce'),(9,0,3,3,'#e1e4e0'),(12,0,4,3,'#d2e5d7'),(0,-4.5,16,4.5,'#f0d9b5')]:ax.add_patch(Rectangle((x,y),w,h,fc=c,ec='#5b646b',lw=1))
for x,y,w,h,label in [(0,0,9,8,'SALLE'),(9,3,4,5,'CUISINE'),(13,3,3,5,'RÉSERVE'),(9,0,3,3,'DÉGAGEMENT'),(12,0,4,3,'SANITAIRES')]:ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=10,weight='bold')
for k,(pos,tgt) in cameras.items():
 ax.scatter(pos[0],pos[1],c='#174c7e',s=110,zorder=4);ax.text(pos[0],pos[1]+.28,k,fontsize=9,weight='bold',ha='center');ax.annotate('',xy=tgt[:2],xytext=pos[:2],arrowprops={'arrowstyle':'->','color':'#d16b2d','lw':1.5})
for name,x,y in [('P01',4.5,0),('P02',9,1.5),('P03',9,5.5),('P05',13,5.6),('P06',12,1.5),('P07',14.5,8)]:ax.text(x+.2,y+.15,name,color='#7c371b',fontsize=8,weight='bold')
ax.text(10.5,3,'P04 = MUR PLEIN',fontsize=8,weight='bold',ha='center',color='#b03030')
ax.set_xlim(-.5,16.8);ax.set_ylim(-4.8,8.7);ax.axis('off');ax.set_title('SET-004 — Maquette géométrique 3D | Référentiel V3, axes C1–C8',weight='bold',fontsize=15)
fig.savefig(out/'SET004_Maquette_Plan_Controle.png',dpi=180,bbox_inches='tight');plt.close(fig)
print('done',len(scene.geometry))
