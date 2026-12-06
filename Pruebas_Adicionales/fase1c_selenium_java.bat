@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fase1c_selenium_java.ps1"
echo Listo.
pause
