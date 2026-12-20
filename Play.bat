@echo off
cd /d "%~dp0"
"runtime\python.exe" -B main.py %*
if errorlevel 1 pause
