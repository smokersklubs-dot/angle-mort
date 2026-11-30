@echo off
cd /d "%~dp0"
where blender >nul 2>nul
if errorlevel 1 (
  echo Blender n'est pas dans le PATH. Ouvre Blender et execute le script tools\blender_import_photo_proxies_v36.py.
  pause
  exit /b 1
)
blender --background --python tools\blender_import_photo_proxies_v36.py
if errorlevel 1 (
 echo Le script Blender a signale une erreur.
 pause
 exit /b 1
)
echo Resultat dans output\ANGLE_MORT_V36_PHOTO_PROXY_EDITABLE.blend
pause
