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
".venv\Scripts\python.exe" preview.py 9.52 11.75 17.21 30.2
if errorlevel 1 goto failed
echo Four renders are ready in rev.
where ffmpeg >nul 2>&1 || echo Install FFmpeg before exporting movies.
where ffprobe >nul 2>&1 || echo Install FFprobe before checking movies.
exit /b 0
:failed
echo Setup failed. Check Python 3.12, internet access and OpenGL drivers.
exit /b 1
