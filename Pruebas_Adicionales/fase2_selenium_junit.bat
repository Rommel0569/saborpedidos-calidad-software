@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fase2_selenium_junit.ps1"
echo Listo.
pause
