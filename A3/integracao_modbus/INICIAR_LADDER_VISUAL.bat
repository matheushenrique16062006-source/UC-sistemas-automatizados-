@echo off
setlocal
cd /d "%~dp0"
echo ==============================================
echo A3 - VERSAO COM LADDER VISUAL v2.1
echo Supervisório: http://127.0.0.1:8877
 echo Modbus TCP: 127.0.0.1:1602
 echo ==============================================
echo Nao feche esta janela enquanto usar o supervisório.
start "" "http://127.0.0.1:8877/#ladder-panel"
py -3 gateway.py --mode local --http-port 8877 --modbus-port 1602
if errorlevel 1 python gateway.py --mode local --http-port 8877 --modbus-port 1602
pause
