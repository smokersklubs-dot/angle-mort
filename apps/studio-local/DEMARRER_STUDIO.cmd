@echo off
setlocal
cd /d "%~dp0"
if not defined STUDIO_WORKSPACE set "STUDIO_WORKSPACE=%~dp0workspace-local"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%~dp0studio.py" serve --workspace "%STUDIO_WORKSPACE%" --open %*
  goto :finished
)
where python >nul 2>nul
if not errorlevel 1 (
  python "%~dp0studio.py" serve --workspace "%STUDIO_WORKSPACE%" --open %*
  goto :finished
)
echo Python 3.10 ou plus recent est necessaire. Voir README.md.
:finished
if errorlevel 1 pause
endlocal
