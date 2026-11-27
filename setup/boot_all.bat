@echo off
setlocal
cd /d "%~dp0.."
if not defined FORMCITE_ENGINE_PORT set "FORMCITE_ENGINE_PORT=8330"
if not defined FORMCITE_UI_PORT set "FORMCITE_UI_PORT=5330"
set "ADDRESS=http://localhost:%FORMCITE_UI_PORT%"
if not defined FORMCITE_DESKTOP (
  for /f %%i in ('powershell -NoProfile -Command "-join ((48..57)+(97..122) ^| Get-Random -Count 24 ^| ForEach-Object { [char]$_ })"') do set "FORMCITE_LAUNCH_CODE=%%i"
  set "ADDRESS=%ADDRESS%/#launch=%FORMCITE_LAUNCH_CODE%"
)
start "formcite engine" cmd /k "cd /d %cd%\backend && boot_backend.bat"
start "formcite window" cmd /k "cd /d %cd%\frontend && boot_frontend.bat"
echo [formcite] engine http://127.0.0.1:%FORMCITE_ENGINE_PORT%
echo [formcite] open the window at: %ADDRESS%
