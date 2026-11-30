@echo off
setlocal
cd /d "%~dp0"
echo ANGLE MORT - WHITEBOX STUDIO V32
where npm >nul 2>nul
if errorlevel 1 (
  echo Node.js et npm non trouves. Installer Node.js 20 ou superieur.
  pause
  exit /b 1
)
if not exist vendor\three.module.js goto :install
if not exist vendor\examples\jsm\loaders\GLTFLoader.js goto :install
goto :ready
:install
echo Installation de Three.js et de GLTFLoader en local...
call npm install
if errorlevel 1 goto :error
call npm run vendor:three
if errorlevel 1 goto :error
:ready
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 non trouve.
  pause
  exit /b 1
)
start "" "http://127.0.0.1:8765"
py -3 -m http.server 8765 --bind 127.0.0.1
exit /b 0
:error
echo Installation impossible. Verifier Internet, Node.js et permissions.
pause
exit /b 1
