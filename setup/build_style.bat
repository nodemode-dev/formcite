@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\venv\Scripts\activate.bat ( echo [formcite] backend venv missing, run formcite.bat install & exit /b 1 )
call backend\venv\Scripts\activate.bat
set "ROOT=%cd%"
set "NATIVE=%ROOT%\native\formcite-style"
set "PROFILE=--release"
set "MODE=auto"
set "SOFT=0"
for %%A in (%*) do (
  if /i "%%A"=="--dev" set "PROFILE="
  if /i "%%A"=="--from-source" set "MODE=source"
  if /i "%%A"=="--wheel" set "MODE=wheel"
  if /i "%%A"=="--soft" set "SOFT=1"
)
if not "%MODE%"=="auto" goto build
for %%D in ("%FORMCITE_STYLE_WHEELS%" "%ROOT%\wheels" "%NATIVE%\dist") do (
  if not "%%~D"=="" if exist "%%~D\formcite_style-*.whl" (
    pip install --quiet --force-reinstall --no-deps --no-index --find-links "%%~D" formcite-style 2>nul && ( echo [formcite] prebuilt style engine installed from %%~D & goto ready )
    echo [formcite] the wheels in %%~D do not fit this platform or Python
  )
)
echo [formcite] no prebuilt style engine for this platform; building it from source with Rust
set "MODE=source"
:build
where cargo >nul 2>nul || goto norust
python -c "import maturin" 2>nul || pip install "maturin>=1.15,<2"
pushd "%NATIVE%"
if "%MODE%"=="wheel" goto wheel
maturin develop --locked %PROFILE% || ( popd & exit /b 1 )
popd
goto ready
:wheel
if exist dist\formcite_style-*.whl del /q dist\formcite_style-*.whl
maturin build --release --locked --out dist || ( popd & exit /b 1 )
pip install --force-reinstall --no-deps --no-index --find-links dist formcite-style || ( popd & exit /b 1 )
popd
pushd "%ROOT%\backend"
python -m app.style.regression.run || ( popd & echo [formcite] error: the style regression set failed against the built wheel; this build would format citations differently and must not ship & exit /b 1 )
popd
echo [formcite] style wheel passed the regression set
goto ready
:norust
if "%SOFT%"=="1" ( echo [formcite] no prebuilt style engine for this platform and no Rust to build one: citation formatting stays off until you run setup\build_style.bat --from-source with Rust installed ^(https://rustup.rs^) & exit /b 0 )
echo [formcite] Rust is required to build the style engine from source: https://rustup.rs
exit /b 1
:ready
python -c "import formcite_style as s; print('[formcite] style engine', s.engine_version(), 'ready:', len(s.styles()), 'bundled style names,', len(s.bundled_locales()), 'bundled locales')"
