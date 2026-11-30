@echo off
setlocal
cd /d "%~dp0"
echo ANGLE MORT - WHITEBOX STUDIO V30
where npm >nul 2>nul
if errorlevel 1 (
  echo Node.js / npm non trouve. Installer Node.js 20+ depuis nodejs.org.
  pause
  exit /b 1
)
if not exist vendor\three.module.js (
  echo Installation de Three.js en local...
  call npm install || goto :error
  call npm run vendor:three || goto :error
)
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 non trouve : installer Python depuis python.org.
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
