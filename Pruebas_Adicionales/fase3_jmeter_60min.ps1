# Fase 3: JMeter, prueba de estabilidad de 60 minutos (descarga JMeter 5.6.3 si no esta).
$ErrorActionPreference = "Continue"
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $aqui
$ev = Join-Path $aqui "evidencia_final"
$jh = (& java -XshowSettings:properties -version 2>&1 | Select-String "java.home").ToString().Split("=")[1].Trim()
$env:JAVA_HOME = $jh; $env:Path = "$jh\bin;$env:Path"
$tools = Join-Path $aqui "tools"
New-Item -ItemType Directory -Force $tools | Out-Null
$jm = Join-Path $tools "apache-jmeter-5.6.3\bin\jmeter.bat"
if (-not (Test-Path $jm)) {
  Write-Host "Descargando JMeter 5.6.3..."
  $zip = Join-Path $tools "jmeter.zip"
  try { Invoke-WebRequest "https://archive.apache.org/dist/jmeter/binaries/apache-jmeter-5.6.3.zip" -OutFile $zip -UseBasicParsing }
  catch { Invoke-WebRequest "https://dlcdn.apache.org/jmeter/binaries/apache-jmeter-5.6.3.zip" -OutFile $zip -UseBasicParsing }
  Expand-Archive $zip -DestinationPath $tools -Force
}
$salida = Join-Path $ev "jmeter_60min"
if (Test-Path $salida) { Remove-Item $salida -Recurse -Force }
New-Item -ItemType Directory -Force $salida | Out-Null
$jar = Get-ChildItem "$aqui\..\producto\target\*.jar" | Where-Object { $_.Name -notlike "*.original" } | Select-Object -First 1
$db = Join-Path $env:TEMP "sabor-jmeter60"
Get-ChildItem "$db*" -ErrorAction SilentlyContinue | Remove-Item -Force
if (Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) { Write-Host "Puerto 8080 ocupado"; exit 1 }
Write-Host "[$(Get-Date -Format T)] Iniciando aplicacion (perfil carga)"
$app = Start-Process -FilePath "$jh\bin\java.exe" -ArgumentList @("-Xmx512m","-jar",([char]34+$jar.FullName+[char]34),"--spring.profiles.active=carga","--spring.datasource.url=jdbc:h2:file:$db","--server.port=8080") `
  -RedirectStandardOutput "$salida\app.log" -RedirectStandardError "$salida\app.err.log" -PassThru -WindowStyle Hidden
try {
  $ok = $false
  for ($i = 0; $i -lt 90; $i++) {
    try { if ((Invoke-WebRequest "http://localhost:8080/actuator/health" -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200) { $ok = $true; break } } catch { Start-Sleep 1 }
  }
  if (-not $ok) { "NO ARRANCO" | Out-File "$salida\ERROR.txt"; exit 1 }
  $monitor = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList @("-NoProfile","-File","$aqui\..\G08_Rendimiento\scripts\monitor.ps1","-IdProceso",$app.Id,"-Archivo","$salida\monitoreo.csv")
  "INICIO $(Get-Date -Format s)" | Out-File "$salida\progreso.txt"
  Write-Host "[$(Get-Date -Format T)] Ejecutando JMeter 60 min"
  & $jm -n -t "$aqui\jmeter\estabilidad_60min.jmx" -l "$salida\resultados.jtl" -e -o "$salida\reporte-html" -j "$salida\jmeter.log" `
     "-Jjmeter.save.saveservice.timestamp_format=yyyy-MM-dd HH:mm:ss" "-Jjmeter.reportgenerator.overall_granularity=60000" | Out-File "$salida\consola-jmeter.txt"
  "FIN $(Get-Date -Format s)" | Add-Content "$salida\progreso.txt"
} finally {
  if ($app -and -not $app.HasExited) { Stop-Process -Id $app.Id -Force }
  if ($monitor -and -not $monitor.HasExited) { Stop-Process -Id $monitor.Id -Force }
}
"FASE3_TERMINADA" | Out-File "$ev\fase3.ok"
