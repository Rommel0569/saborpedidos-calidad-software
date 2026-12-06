@echo off
cd /d "%~dp0"
(
echo === java ===
java -version 2>&1
echo === mvn ===
call mvn -v 2>&1
echo === python ===
python --version 2>&1
echo === pip selenium ===
python -m pip show selenium 2>&1
echo === jmeter ===
where jmeter 2>&1
echo === node ===
node -v 2>&1
echo === JAVA_HOME ===
echo %JAVA_HOME%
echo === msedge/chrome ===
where msedge chrome 2>&1
) > entorno.txt 2>&1
exit
