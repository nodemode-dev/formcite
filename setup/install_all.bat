@echo off
setlocal
cd /d "%~dp0.."
echo [formcite] installing backend
pushd backend
call oc_install.bat %* || ( popd & exit /b 1 )
popd
set "STYLE_ARGS=--soft"
for %%A in (%*) do if /i "%%A"=="--from-source" set "STYLE_ARGS=--from-source"
echo [formcite] installing the citation style engine
call setup\build_style.bat %STYLE_ARGS% || exit /b 1
echo [formcite] installing frontend
pushd frontend
call oc_install.bat %* || ( popd & exit /b 1 )
popd
echo [formcite] done. Boot with formcite.bat
