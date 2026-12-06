# Ejecuta TODAS las pruebas nuevas y deja la evidencia en la carpeta evidencia_final\ (para armar las diapositivas).
# Requisitos: Java 17, Maven, Python 3, Chrome y Edge, JMeter 5.6.3 en el PATH.
# Ejecutar desde la carpeta Pruebas_Adicionales del repositorio.
$ErrorActionPreference = "Continue"
$raiz = Resolve-Path ".."
$ev = Join-Path (Get-Location) "evidencia_final"
New-Item -ItemType Directory -Force -Path $ev | Out-Null

Write-Host "== 1/5 Suite completa de Maven (unitarias + integracion + Selenium Java + cobertura) ==" -ForegroundColor Cyan
Push-Location (Join-Path $raiz "producto")
mvn clean verify 2>&1 | Tee-Object -FilePath (Join-Path $ev "1_mvn_verify.txt")
Copy-Item -Recurse -Force "target\surefire-reports" (Join-Path $ev "surefire-reports") -ErrorAction SilentlyContinue
Copy-Item -Recurse -Force "target\site\jacoco" (Join-Path $ev "jacoco") -ErrorAction SilentlyContinue
Pop-Location

Write-Host "== 2/5 Solo las pruebas de entradas maliciosas ==" -ForegroundColor Cyan
Push-Location (Join-Path $raiz "producto")
mvn test "-Dtest=EntradasMaliciosasIT" 2>&1 | Tee-Object -FilePath (Join-Path $ev "2_entradas_maliciosas.txt")
Pop-Location

Write-Host "== 3/5 JUnit Anexo 1 (Rectangle) ==" -ForegroundColor Cyan
Push-Location "junit_anexo1"
.\ejecutar.ps1
Copy-Item resultado_rectangle.txt $ev -ErrorAction SilentlyContinue
Pop-Location

Write-Host "== 4/5 Ejercicios Selenium con Python (necesita el producto corriendo en http://localhost:8080) ==" -ForegroundColor Cyan
Push-Location "selenium_python"
.\ejecutar_ejercicios.ps1
Copy-Item -Recurse -Force evidencias (Join-Path $ev "selenium_python") -ErrorAction SilentlyContinue
Pop-Location

Write-Host "== 5/5 JMeter: estabilidad de 60 minutos (con el producto corriendo en el perfil de carga) ==" -ForegroundColor Cyan
Write-Host "Levante antes el producto como en G08_Rendimiento\scripts (perfil carga). Esta prueba dura 60 minutos."
$resultados = Join-Path $ev "jmeter_60min"
New-Item -ItemType Directory -Force -Path $resultados | Out-Null
jmeter -n -t "jmeter\estabilidad_60min.jmx" -l (Join-Path $resultados "resultados.jtl") -e -o (Join-Path $resultados "reporte_html") 2>&1 | Tee-Object -FilePath (Join-Path $ev "5_jmeter_60min.txt")

Write-Host "Listo. Comprima la carpeta evidencia_final y envieme el zip." -ForegroundColor Green
