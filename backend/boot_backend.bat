@echo off
setlocal
cd /d "%~dp0"
if not exist venv\Scripts\activate.bat ( echo [formcite] backend venv missing, run oc_install.bat & exit /b 1 )
call venv\Scripts\activate.bat
if not defined FORMCITE_HOST set "FORMCITE_HOST=127.0.0.1"
if not defined FORMCITE_ENGINE_PORT set "FORMCITE_ENGINE_PORT=8330"
uvicorn app.main:app --reload --host %FORMCITE_HOST% --port %FORMCITE_ENGINE_PORT%
