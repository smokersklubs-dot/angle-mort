@echo off
setlocal
set "STUDIO_APP=%~dp0apps\studio-local"
if not defined STUDIO_WORKSPACE set "STUDIO_WORKSPACE=%STUDIO_APP%\workspace-v56"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%STUDIO_APP%\scripts\prepare_v56_workspace.py" --workspace "%STUDIO_WORKSPACE%"
  if errorlevel 1 goto :failed
  py -3 "%STUDIO_APP%\studio.py" serve --workspace "%STUDIO_WORKSPACE%" --open %*
  goto :finished
)
where python >nul 2>nul
if not errorlevel 1 (
  python "%STUDIO_APP%\scripts\prepare_v56_workspace.py" --workspace "%STUDIO_WORKSPACE%"
  if errorlevel 1 goto :failed
  python "%STUDIO_APP%\studio.py" serve --workspace "%STUDIO_WORKSPACE%" --open %*
  goto :finished
)
echo Python 3.10 minimum est requis.
:failed
pause
exit /b 1
:finished
if errorlevel 1 pause
endlocal
