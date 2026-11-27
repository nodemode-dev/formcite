@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\venv\Scripts\activate.bat ( echo [formcite] backend venv missing, run formcite.bat install & exit /b 1 )
call backend\venv\Scripts\activate.bat
where cargo >nul 2>nul || ( echo [formcite] Rust is required for the style engine: https://rustup.rs & exit /b 1 )
set "PROFILE=--release"
for %%A in (%*) do (
  if /i "%%A"=="--dev" set "PROFILE="
)
python -c "import maturin" 2>nul || pip install "maturin>=1.15,<2"
pushd native\formcite-style
maturin develop --locked %PROFILE% || ( popd & exit /b 1 )
popd
python -c "import formcite_style as s; print('[formcite] style engine', s.engine_version(), 'ready:', len(s.styles()), 'bundled style names,', len(s.bundled_locales()), 'bundled locales')"
