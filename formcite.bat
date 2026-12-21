@echo off
setlocal
set "FORMCITE_CALLER_DIR=%cd%"
cd /d "%~dp0"
set "CMD=%~1"
set "REST="
for /f "tokens=1,*" %%a in ("%*") do set "REST=%%b"
:dispatch
if "%CMD%"=="" set "CMD=boot"
if /i "%CMD%"=="boot" ( call setup\boot_all.bat %REST% & goto :eof )
if /i "%CMD%"=="dev" ( call setup\boot_all.bat %REST% & goto :eof )
if /i "%CMD%"=="serve" ( call backend\boot_backend.bat %REST% & goto :eof )
if /i "%CMD%"=="backend" ( call backend\boot_backend.bat %REST% & goto :eof )
if /i "%CMD%"=="install" ( call setup\install_all.bat %REST% & goto :eof )
if /i "%CMD%"=="frontend" ( call frontend\boot_frontend.bat %REST% & goto :eof )
if /i "%CMD%"=="build" ( call setup\build_frontend.bat %REST% & goto :eof )
if /i "%CMD%"=="install-desktop" ( call setup\install_desktop.bat %REST% & goto :eof )
if /i "%CMD%"=="freeze" ( call setup\freeze_backend.bat %REST% & goto :eof )
if /i "%CMD%"=="cli" ( pushd backend & venv\Scripts\python.exe -m app.cli %REST% & popd & goto :eof )
if /i "%CMD%"=="run" goto :run
if /i "%CMD%"=="mcp" ( pushd backend & venv\Scripts\python.exe formcite_engine.py mcp %REST% & popd & goto :eof )
if /i "%CMD%"=="--mcp" ( pushd backend & venv\Scripts\python.exe formcite_engine.py mcp %REST% & popd & goto :eof )
if /i "%CMD%"=="agents" ( python setup\agents.py %REST% & goto :eof )
if /i "%CMD%"=="desktop" goto :desktop
if /i "%CMD%"=="help" goto :usage
if /i "%CMD%"=="--help" goto :usage
if /i "%CMD%"=="-h" goto :usage
echo [formcite] unknown command: %CMD%
:usage
echo usage: formcite.bat [boot^|serve^|install^|backend^|frontend^|build^|install-desktop^|freeze^|desktop build^|cli ...^|run mcp [--allow-write]^|run mcp --check^|agents install^|agents check^|agents sync^|help]
exit /b 2
:run
set "SUB="
set "SUBREST="
for /f "tokens=1,*" %%a in ("%REST%") do (set "SUB=%%a" & set "SUBREST=%%b")
if /i "%SUB%"=="mcp" ( pushd backend & venv\Scripts\python.exe formcite_engine.py mcp %SUBREST% & popd & goto :eof )
echo [formcite] unknown command: run %SUB%
goto :usage
:desktop
set "SUB=build"
set "SUBREST="
for /f "tokens=1,*" %%a in ("%REST%") do (set "SUB=%%a" & set "SUBREST=%%b")
if /i "%SUB%"=="build" ( call setup\desktop_build.bat %SUBREST% & goto :eof )
if /i "%SUB%"=="dev" ( echo [formcite] desktop dev runs from Git Bash: ./formcite desktop dev & exit /b 2 )
echo usage: formcite.bat desktop build [tauri build options]
exit /b 2
