@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fase1c_selenium_java.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fase2_selenium_junit.ps1"
echo TODO LISTO.
pause
