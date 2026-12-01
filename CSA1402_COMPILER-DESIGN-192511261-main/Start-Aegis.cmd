@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto usepython
py -3 -m backend.server %*
goto done
:usepython
python -m backend.server %*
:done
if errorlevel 1 pause

