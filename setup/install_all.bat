@echo off
setlocal
cd /d "%~dp0.."
echo [formcite] installing backend
pushd backend
call oc_install.bat %* || ( popd & exit /b 1 )
popd
echo [formcite] installing frontend
pushd frontend
call oc_install.bat %* || ( popd & exit /b 1 )
popd
echo [formcite] done. Boot with formcite.bat
