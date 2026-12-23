@echo off
rem Double-click once: installs what is needed and finds the fastest settings for this computer.
setlocal
cd /d "%~dp0.."
set PYTHONUTF8=1
where ffmpeg >nul 2>&1 || winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
if exist ".venv\Scripts\python.exe" goto packages
py -3.12 -m venv .venv 2>nul || py -3 -m venv .venv 2>nul || python -m venv .venv
if not exist ".venv\Scripts\python.exe" (
 echo Python 3.12 is missing. Get it from python.org, tick "Add to PATH", then run this again.
 pause
 exit /b 1
)
:packages
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt || goto failed
echo Timing this computer. It takes a few minutes; leave other programs closed.
".venv\Scripts\python.exe" -m stickman speed --report "stickman\speed-report.txt" || goto failed
echo Done. The result is in stickman\speed-report.txt
pause
exit /b 0
:failed
echo Something failed. If FFmpeg was only just installed, close this window and run Setup.cmd again.
pause
exit /b 1
