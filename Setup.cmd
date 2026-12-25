@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
if exist ".venv\Scripts\python.exe" goto packages
where py >nul 2>&1
if errorlevel 1 goto fallback
py -3.12 -m venv .venv
if not errorlevel 1 goto packages
:fallback
python -m venv .venv
if errorlevel 1 goto failed
:packages
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
call "%~dp0studio.cmd" doctor
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup failed. Check Python 3.12, internet access and OpenGL drivers.
exit /b 1
