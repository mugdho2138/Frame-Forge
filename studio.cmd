@echo off
rem FrameForge studio on Windows: studio new my_film
setlocal
set PYTHONUTF8=1
set FF_CMD=studio
if exist "%~dp0.venv\Scripts\python.exe" ("%~dp0.venv\Scripts\python.exe" "%~dp0studio.py" %*) else (python "%~dp0studio.py" %*)
