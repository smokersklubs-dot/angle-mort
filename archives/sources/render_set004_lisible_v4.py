import json,trimesh,vtk,numpy as np
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
R=Path('/mnt/data'); scene=trimesh.load(R/'SET004_Maquette_Geometrique_V3_P01_Exterieure.glb',force='scene')
spec=json.loads((R/'SET004_Cameras_C1-C8_QA_V4.json').read_text())['cameras']
# Reposition cameras only; preserve geometry and opening positions
spec['C5']['position']=[10.3,1.5,1.65];spec['C5']['target']=[11.7,1.5,1.45]
spec['C6']['position']=[13.15,1.55,1.65];spec['C6']['target']=[13.5,2.6,1.2]
spec['C7']['position']=[10.45,4.25,1.7];spec['C7']['target']=[11.5,6.25,1.4]
(R/'SET004_Cameras_C1-C8_Lisibilite_V4.json').write_text(json.dumps({'unit':'m','geometry':'V3 P01', 'cameras':spec},indent=2,ensure_ascii=False))
ren=vtk.vtkRenderer();ren.SetBackground(.83,.86,.88)
for name,mesh in scene.geometry.items():
 if not isinstance(mesh,trimesh.Trimesh):continue
 poly=vtk.vtkPolyData();pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.asarray(mesh.vertices,dtype=np.float64),deep=True));poly.SetPoints(pts)
 faces=np.asarray(mesh.faces,dtype=np.int64);packed=np.column_stack([np.full(len(faces),3),faces]).ravel();cells=vtk.vtkCellArray();cells.SetCells(len(faces),numpy_to_vtkIdTypeArray(packed,deep=True));poly.SetPolys(cells)
 mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(poly);actor=vtk.vtkActor();actor.SetMapper(mapper)
 c=np.asarray(mesh.visual.face_colors[0] if len(mesh.visual.face_colors) else [180,180,180,255]);color=c[:3]/255
 if 'floor' in name.lower():color=np.array([.66,.61,.55])
 if 'ceiling' in name.lower():color=np.array([.85,.82,.76])
 actor.GetProperty().SetColor(*color);actor.GetProperty().SetOpacity(float(c[3])/255)
 actor.GetProperty().SetAmbient(.7);actor.GetProperty().SetDiffuse(.3);actor.GetProperty().LightingOn();ren.AddActor(actor)
ren.SetAmbient(.8,.8,.8)
light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(8,4,9);light.SetFocalPoint(8,4,0);light.SetIntensity(1.3);ren.AddLight(light)
w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetSize(960,600);w.AddRenderer(ren)
cam=ren.GetActiveCamera();cam.SetViewAngle(78);cam.SetViewUp(0,0,1)
imgs=[]
for key,item in spec.items():
 cam.SetPosition(*item['position']);cam.SetFocalPoint(*item['target']);cam.SetViewUp(0,0,1);ren.ResetCameraClippingRange();w.Render()
 f=vtk.vtkWindowToImageFilter();f.SetInput(w);f.SetInputBufferTypeToRGB();f.ReadFrontBufferOff();f.Update()
 writer=vtk.vtkPNGWriter();writer.SetInputConnection(f.GetOutputPort());path=R/f'SET004_{key}_LISIBLE_V4.png';writer.SetFileName(str(path));writer.Write();imgs.append((key,Image.open(path).convert('RGB')))
board=Image.new('RGB',(1920,1300),'#edf1f4');d=ImageDraw.Draw(board)
for i,(key,im) in enumerate(imgs):
 x=(i%4)*480;y=(i//4)*650;im=ImageOps.fit(im,(480,600));board.paste(im,(x,y+50));d.rectangle((x,y,x+480,y+50),fill='#1a3446');d.text((x+20,y+16),f'{key}  |  MAQUETTE V3 - LISIBLE',fill='white')
board.save(R/'SET004_C1-C8_Comparaison_Lisible_V4.png')
print('RENDERED',len(imgs))
