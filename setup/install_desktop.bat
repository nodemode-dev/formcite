@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist venv\Scripts\activate.bat ( echo [formcite] backend venv missing, run formcite.bat install & exit /b 1 )
call venv\Scripts\activate.bat
pip install pyinstaller || exit /b 1
where cargo >nul 2>nul || ( echo [formcite] Rust is not installed, get it from https://rustup.rs then rerun formcite.bat install-desktop & exit /b 1 )
if not exist ..\frontend\node_modules\.bin\tauri.cmd ( pushd ..\frontend & call npm install & popd )
if not exist ..\frontend\node_modules\.bin\tauri.cmd ( echo [formcite] error: the Tauri CLI is not in frontend\node_modules; @tauri-apps/cli belongs in frontend\package.json devDependencies & exit /b 1 )
echo [formcite] desktop toolchain ready
