@echo off
setlocal
cd /d "%~dp0"
echo ======================================
echo A3 - LADDER ANIMADO v2.3
echo Pagina: http://127.0.0.1:8878/#ladder-panel
echo Modbus: 127.0.0.1:1603
echo ======================================
start "" "http://127.0.0.1:8878/#ladder-panel"
py -3 gateway.py --mode local --http-port 8878 --modbus-port 1603
if errorlevel 1 python gateway.py --mode local --http-port 8878 --modbus-port 1603
pause
