@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fase2_selenium_junit.ps1" -Solo ej05_toggle,ej27_edge
echo LISTO.
pause
