@echo off
setlocal
cd /d "%~dp0.."
set "ROOT=%cd%"
if not exist backend\venv\Scripts\activate.bat ( echo [formcite] backend venv missing, run formcite.bat install & exit /b 1 )
call backend\venv\Scripts\activate.bat
python -c "import PyInstaller" 2>nul || ( echo [formcite] PyInstaller missing, run setup\install_desktop.bat & exit /b 1 )
if not exist frontend\dist\index.html call setup\build_frontend.bat || exit /b 1
for /f "tokens=2" %%T in ('rustc -vV ^| findstr /b "host:"') do set "TRIPLE=%%T"
if "%TRIPLE%"=="" ( echo [formcite] rustc not found, install Rust from https://rustup.rs & exit /b 1 )
if not "%FORMCITE_STYLE_KEEP%"=="1" call setup\build_style.bat --wheel || exit /b 1
call backend\venv\Scripts\activate.bat
python -c "import formcite_style" 2>nul || ( echo [formcite] error: the style engine module is not in backend\venv; the frozen engine would answer 503 on every format: run setup\build_style.bat --wheel & exit /b 1 )
cd backend
if exist build\pyinstaller rmdir /s /q build\pyinstaller
if exist dist-engine rmdir /s /q dist-engine
set "WINDOWED=--noconsole"
if "%FORMCITE_ENGINE_WINDOWED%"=="0" set "WINDOWED="
set "PYTHONPATH=%ROOT%\backend"
pyinstaller --noconfirm --clean --onedir --contents-directory formcite-engine-files %WINDOWED% --name formcite-engine --distpath dist-engine --workpath build\pyinstaller --specpath build\pyinstaller ^
  --add-data "%ROOT%\frontend\dist;frontend_dist" ^
  --collect-submodules app --collect-data app --collect-submodules uvicorn ^
  --hidden-import formcite_style --collect-data tzdata ^
  --hidden-import certifi --collect-data certifi ^
  --collect-submodules keyring.backends ^
  --hidden-import winpty --collect-all winpty --collect-submodules websockets ^
  --hidden-import uvicorn.protocols.websockets.websockets_impl ^
  --hidden-import uvicorn.protocols.websockets.websockets_sansio_impl ^
  --hidden-import uvicorn.protocols.websockets.wsproto_impl ^
  "%ROOT%\backend\formcite_engine.py" || exit /b 1
if not exist "%ROOT%\src-tauri\binaries" mkdir "%ROOT%\src-tauri\binaries"
dist-engine\formcite-engine\formcite-engine.exe --selfcheck || exit /b 1
copy /y dist-engine\formcite-engine\formcite-engine.exe "%ROOT%\src-tauri\binaries\formcite-engine-%TRIPLE%.exe" >nul || exit /b 1
if exist "%ROOT%\src-tauri\binaries\formcite-engine-files" rmdir /s /q "%ROOT%\src-tauri\binaries\formcite-engine-files"
xcopy /e /i /q /y dist-engine\formcite-engine\formcite-engine-files "%ROOT%\src-tauri\binaries\formcite-engine-files" >nul || exit /b 1
echo [formcite] sidecar ready: src-tauri\binaries\formcite-engine-%TRIPLE%.exe and the folder formcite-engine-files beside it
