@echo off
setlocal
cd /d "%~dp0"
set EV=%~dp0evidencia_final
if not exist "%EV%" mkdir "%EV%"
rem --- Forzar JDK 17 (el JAVA_HOME del equipo apunta a JDK 25)
for /f "tokens=2 delims==" %%i in ('java -XshowSettings:properties -version 2^>^&1 ^| findstr /C:"java.home"') do set JH=%%i
set JH=%JH:~1%
set JAVA_HOME=%JH%
set PATH=%JAVA_HOME%\bin;%PATH%
echo JAVA_HOME=%JAVA_HOME% > "%EV%\0_entorno.txt"
java -version >> "%EV%\0_entorno.txt" 2>&1
call mvn -v >> "%EV%\0_entorno.txt" 2>&1
echo === FASE 1: mvn clean verify (Edge) ===
cd /d "%~dp0..\producto"
call mvn -B clean verify -Dnavegador=edge > "%EV%\1_mvn_verify.txt" 2>&1
echo FIN_MVN_VERIFY exit=%ERRORLEVEL% >> "%EV%\1_mvn_verify.txt"
xcopy /E /I /Y target\surefire-reports "%EV%\surefire-reports" >nul 2>&1
xcopy /E /I /Y target\failsafe-reports "%EV%\failsafe-reports" >nul 2>&1
xcopy /E /I /Y target\site\jacoco "%EV%\jacoco" >nul 2>&1
echo === FASE 1b: EntradasMaliciosasIT ===
call mvn -B test -Dtest=EntradasMaliciosasIT -Dsurefire.failIfNoSpecifiedTests=false > "%EV%\2_entradas_maliciosas.txt" 2>&1
echo FIN_MALICIOSAS exit=%ERRORLEVEL% >> "%EV%\2_entradas_maliciosas.txt"
echo FASE1_TERMINADA > "%EV%\fase1.ok"
echo Listo. Puede cerrar esta ventana.
pause
