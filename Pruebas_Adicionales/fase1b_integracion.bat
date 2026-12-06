@echo off
setlocal
cd /d "%~dp0"
set EV=%~dp0evidencia_final
for /f "tokens=2 delims==" %%i in ('java -XshowSettings:properties -version 2^>^&1 ^| findstr /C:"java.home"') do set JH=%%i
set JH=%JH:~1%
set JAVA_HOME=%JH%
set PATH=%JAVA_HOME%\bin;%PATH%
cd /d "%~dp0..\producto"
echo === Integracion + Selenium Java (Edge): *IT ===
call mvn -B test "-Dtest=*IT" -Dnavegador=edge > "%EV%\2b_integracion_selenium_java.txt" 2>&1
echo FIN_IT exit=%ERRORLEVEL% >> "%EV%\2b_integracion_selenium_java.txt"
xcopy /E /I /Y target\surefire-reports "%EV%\surefire-reports-IT" >nul 2>&1
xcopy /E /I /Y target\capturas-selenium "%EV%\capturas-java" >nul 2>&1
echo FASE1B_TERMINADA > "%EV%\fase1b.ok"
echo === Fase 2: JUnit Anexo 1 + Selenium Python ===
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0fase2_selenium_junit.ps1"
echo TODO LISTO. Puede cerrar esta ventana.
pause
