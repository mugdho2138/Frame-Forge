@echo off
rem Render.cmd film_name [voice.mp3]     for a film in stickman\films
setlocal
if "%~1"=="" (
 echo Use: Render.cmd film_name [voice.mp3]
 pause
 exit /b 1
)
set PYTHONUTF8=1
set VOICE=
if not "%~2"=="" set VOICE=--audio "%~f2"
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
 echo Run stickman\Setup.cmd first.
 pause
 exit /b 1
)
if not exist "stickman\out" mkdir "stickman\out"
".venv\Scripts\python.exe" -m stickman film stickman.films.%~n1 --output "stickman\out\%~n1.mp4" %VOICE%
if errorlevel 1 pause
exit /b %errorlevel%
