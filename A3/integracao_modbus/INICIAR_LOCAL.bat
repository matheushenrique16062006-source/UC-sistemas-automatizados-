@echo off
cd /d "%~dp0"
start "" "http://127.0.0.1:8765"
py -3 gateway.py --mode local
if errorlevel 1 python gateway.py --mode local
pause
