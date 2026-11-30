from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
R=Path(__file__).resolve().parents[1];OUT=R/'output';OUT.mkdir(exist_ok=True)
w,h=1060,760
canvas=Image.new('RGB',(w,h),(26,30,37));d=ImageDraw.Draw(canvas)
try:ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18);big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25)
except:ft=ImageFont.load_default();big=ft
d.text((24,16),'ANGLE MORT — V36 | ORIGINAL MASTER vs PROJECTION 3D',font=big,fill='#E8E8E8')
d.text((24,51),'Proxies frontaux techniques — pas de scan 360°, pas de validation finale des visages',font=ft,fill='#B8BDCA')
for i,name in enumerate(['MARVIN','CARLA']):
 y=91+i*320
 if name=='MARVIN': p=R/'assets-private/masters/MARVIN_MASTER_REFERENCE_V36.png'; crop=(190,17,371,231)
 else:p=R/'assets-private/masters/CARLA_MASTER_REFERENCE_V36.png';crop=(77,12,310,321)
 src=Image.open(p).convert('RGB').crop(crop)
 src=ImageOps.contain(src,(455,255))
 x=38+(455-src.width)//2;canvas.paste(src,(x,y+42))
 img=Image.open(OUT/f'{name}_FACE_PREVIEW_V36_OPENGL.png').convert('RGB')
 img=img.crop((165,72,490,437))
 img=ImageOps.contain(img,(455,255))
 x=557+(455-img.width)//2;canvas.paste(img,(x,y+42))
 d.text((38,y+7),f'{name} • portrait approuvé',font=ft,fill='#D8B16B')
 d.text((557,y+7),f'{name} • maillage projeté OpenGL (QA)',font=ft,fill='#A4BBD6')
 d.line((22,y+311,1038,y+311),fill='#485061',width=1)
canvas.save(OUT/'ANGLE_MORT_V36_COMPARAISON_MASTER_OPENGL.jpg',quality=89,optimize=True)
print(OUT/'ANGLE_MORT_V36_COMPARAISON_MASTER_OPENGL.jpg')
