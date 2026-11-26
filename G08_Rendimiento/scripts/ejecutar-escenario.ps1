<#
  Ejecuta UN escenario de carga de extremo a extremo (G08):
   1) arranca la app (jar) con una base H2 nueva,
   2) monitorea CPU y memoria del proceso de la app cada 5 s (Get-Process; archivo monitoreo.csv),
   3) ejecuta JMeter en modo no grafico (.jtl + reporte HTML),
   4) detiene la app.
  Uso:  powershell -File ejecutar-escenario.ps1 -Escenario carga -Etiqueta antes -Jar <ruta.jar>
#>
param(
  [Parameter(Mandatory)][string]$Escenario,
  [Parameter(Mandatory)][string]$Etiqueta,
  [Parameter(Mandatory)][string]$Jar,
  [string]$JMeterBin = "C:\Users\USER\Documents\CALIDADLAB+\tools\apache-jmeter-5.6.3\bin\jmeter.bat"
)
$ErrorActionPreference = "Stop"
$raiz = "C:\Users\USER\Documents\CALIDADLAB+\G08_Rendimiento"
$salida = Join-Path $raiz "resultados\$Etiqueta\$Escenario"
if (Test-Path $salida) { Remove-Item $salida -Recurse -Force }
New-Item -ItemType Directory -Force $salida | Out-Null
$dbBase = Join-Path $env:TEMP "perf-$Etiqueta-$Escenario"
Get-ChildItem "$dbBase*" -ErrorAction SilentlyContinue | Remove-Item -Force

# Precondicion: el puerto 8080 debe estar libre; si no, se mediria otro proceso (error detectado en una corrida previa).
if (Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) {
  throw "El puerto 8080 esta ocupado por otro proceso; detengalo antes de ejecutar la prueba."
}
Write-Host "[$(Get-Date -Format T)] Iniciando aplicacion ($Etiqueta/$Escenario)"
# Se usa la ruta real de java.exe (no el lanzador de Oracle) para monitorear el proceso correcto.
$javaExe = if ($env:JAVA_HOME) { Join-Path $env:JAVA_HOME "bin\java.exe" } else { "C:\Program Files\Java\jdk-17\bin\java.exe" }
$app = Start-Process -FilePath $javaExe -ArgumentList @(
  "-Xmx512m", "-jar", $Jar, "--spring.profiles.active=carga",
  "--spring.datasource.url=jdbc:h2:file:$dbBase", "--server.port=8080") `
  -RedirectStandardOutput (Join-Path $salida "app.log") -RedirectStandardError (Join-Path $salida "app.err.log") `
  -PassThru -WindowStyle Hidden
try {
  $ok = $false
  for ($i = 0; $i -lt 90; $i++) {
    try { if ((Invoke-WebRequest "http://localhost:8080/actuator/health" -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200) { $ok = $true; break } } catch { Start-Sleep 1 }
  }
  if (-not $ok) { throw "La aplicacion no arranco" }

  # Monitor de recursos (herramienta: PowerShell Get-Process, intervalo 5 s)
  $monitor = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList @(
    "-NoProfile", "-File", (Join-Path $PSScriptRoot "monitor.ps1"), "-IdProceso", $app.Id,
    "-Archivo", (Join-Path $salida "monitoreo.csv"))

  Write-Host "[$(Get-Date -Format T)] Ejecutando JMeter"
  $jmx = Join-Path $raiz "plan\$Escenario.jmx"
  & $JMeterBin -n -t $jmx -l (Join-Path $salida "resultados.jtl") -e -o (Join-Path $salida "reporte-html") `
      -j (Join-Path $salida "jmeter.log") -Jjmeter.save.saveservice.timestamp_format="yyyy-MM-dd HH:mm:ss" `
      -Jjmeter.reportgenerator.overall_granularity=5000 | Out-File (Join-Path $salida "consola-jmeter.txt")
  Write-Host "[$(Get-Date -Format T)] Fin del escenario"
}
finally {
  if ($app -and -not $app.HasExited) { Stop-Process -Id $app.Id -Force }
  if ($monitor -and -not $monitor.HasExited) { Stop-Process -Id $monitor.Id -Force }
}
