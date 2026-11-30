@echo off
cd /d "%~dp0"
where blender >nul 2>&1
if errorlevel 1 (
 echo Blender est introuvable dans le PATH. Installer Blender 4.x ou ajouter blender.exe au PATH.
 pause
 exit /b 1
)
blender -b -P SET004_V6_Cinema_Blender.py -- --render
if errorlevel 1 (
 echo ECHEC du rendu Blender. Consulter les messages ci-dessus.
 pause
 exit /b 1
)
py -3 valider_rendus.py
pause
