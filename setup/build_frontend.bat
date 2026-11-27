@echo off
setlocal
cd /d "%~dp0..\frontend"
if not exist node_modules ( echo [formcite] frontend packages missing, run formcite.bat install & exit /b 1 )
call npm run build || exit /b 1
echo [formcite] window built into frontend\dist
