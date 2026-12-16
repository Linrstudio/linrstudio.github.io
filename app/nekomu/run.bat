@echo off
setlocal
cd /d "%~dp0"
set "RUN_PORT=%PORT%"
if not defined RUN_PORT set "RUN_PORT=%~1"
if not defined RUN_PORT set "RUN_PORT=4173"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found in PATH. Please install Node.js.
  pause
  exit /b 1
)
echo Starting nekomu...
start "" "http://127.0.0.1:%RUN_PORT%/"
node "%~dp0serve.mjs" %*
if errorlevel 1 (
  echo.
  echo Server exited with an error.
  pause
)
endlocal
