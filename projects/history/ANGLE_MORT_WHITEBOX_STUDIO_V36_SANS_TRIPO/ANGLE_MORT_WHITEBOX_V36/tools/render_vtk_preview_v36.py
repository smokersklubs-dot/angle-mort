#!/usr/bin/env python3
"""Offscreen glTF screenshot for structural/view-constrained preview; not Three.js QA."""
import pathlib,sys
import vtk
R=pathlib.Path(__file__).resolve().parents[1]
for person in ['MARVIN','CARLA']:
 file=R/'assets'/'rigs'/f'{person}_PHOTO_PROXY_FACIAL_RIG_V36.glb'
 win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(680,680)
 ren=vtk.vtkRenderer();ren.SetBackground(.17,.19,.22);win.AddRenderer(ren)
 importer=vtk.vtkGLTFImporter();importer.SetFileName(str(file));importer.SetRenderWindow(win)
 try:
  importer.Update()
  ren.ResetCamera()
  cam=ren.GetActiveCamera();cam.SetPosition(0,.95,3.2);cam.SetFocalPoint(0,1.4,0);cam.SetViewUp(0,1,0);ren.ResetCameraClippingRange()
  win.Render()
  filt=vtk.vtkWindowToImageFilter();filt.SetInput(win);filt.Update()
  writer=vtk.vtkPNGWriter();writer.SetInputConnection(filt.GetOutputPort());writer.SetFileName(str(R/'output'/f'{person}_FACE_PREVIEW_V36_OPENGL.png'));writer.Write()
  print(person,'rendered',file.stat().st_size)
 except Exception as e:print(person,'error',str(e));sys.exit(1)
