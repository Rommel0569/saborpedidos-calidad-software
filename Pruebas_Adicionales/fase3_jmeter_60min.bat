@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fase3_jmeter_60min.ps1"
echo Listo.
pause
