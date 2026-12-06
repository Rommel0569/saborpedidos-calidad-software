# Fase 2: JUnit Anexo 1 + ejercicios Selenium (Python) contra SaborPedidos levantado localmente.
param([string[]]$Solo)
$ErrorActionPreference = "Continue"
if ($Solo) { $Solo = @($Solo -split ",") }
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $aqui
$ev = Join-Path $aqui "evidencia_final"
New-Item -ItemType Directory -Force $ev | Out-Null
$jh = (& java -XshowSettings:properties -version 2>&1 | Select-String "java.home").ToString().Split("=")[1].Trim()
$env:JAVA_HOME = $jh; $env:Path = "$jh\bin;$env:Path"

if (-not $Solo) {
Write-Host "== JUnit Anexo 1 (Rectangle) =="
Set-Location "$aqui\junit_anexo1"
if (-not (Get-ChildItem "junit-platform-console-standalone*.jar" -ErrorAction SilentlyContinue)) {
  Invoke-WebRequest "https://repo1.maven.org/maven2/org/junit/platform/junit-platform-console-standalone/1.10.3/junit-platform-console-standalone-1.10.3.jar" -OutFile "junit-platform-console-standalone-1.10.3.jar"
}
.\ejecutar.ps1
Copy-Item resultado_rectangle.txt $ev -Force -ErrorAction SilentlyContinue
Set-Location $aqui
}

Write-Host "== Selenium Python =="
python -m pip install -r selenium_python\requirements.txt 2>&1 | Out-File "$ev\3_pip_selenium.txt"
$jar = Get-ChildItem "$aqui\..\producto\target\*.jar" | Where-Object { $_.Name -notlike "*.original" -and $_.Name -notlike "*sources*" } | Select-Object -First 1
Write-Host "Jar: $($jar.FullName)"
$db = Join-Path $env:TEMP "sabor-selenium-py"
Get-ChildItem "$db*" -ErrorAction SilentlyContinue | Remove-Item -Force
$app = Start-Process -FilePath "$jh\bin\java.exe" -ArgumentList @("-Xmx512m","-jar",([char]34+$jar.FullName+[char]34),"--spring.datasource.url=jdbc:h2:file:$db","--server.port=8080") `
  -RedirectStandardOutput "$ev\app_selenium.log" -RedirectStandardError "$ev\app_selenium.err.log" -PassThru -WindowStyle Hidden
try {
  $ok = $false
  for ($i = 0; $i -lt 90; $i++) {
    try { if ((Invoke-WebRequest "http://localhost:8080/actuator/health" -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200) { $ok = $true; break } } catch { Start-Sleep 1 }
  }
  if (-not $ok) { Write-Host "La aplicacion no arranco"; "NO ARRANCO" | Out-File "$ev\4_selenium_python_ERROR.txt" }
  else {
    $env:NAVEGADOR = "edge"; $env:SABOR_URL = "http://localhost:8080"
    Set-Location "$aqui\selenium_python"
    New-Item -ItemType Directory -Force evidencias | Out-Null
    $lista = if ($Solo) { $Solo } else { @("ej01_prueba_funcionamiento","ej03_unittest","ej04_xpath","ej05_toggle","ej06_select","ej07_ventanas","ej08_atras_adelante","ej09_espera_explicita","ej10_espera_implicita","ej27_edge") }
    foreach ($e in $lista) {
      Write-Host "=== $e ==="
      python "$e.py" 2>&1 | Out-File "evidencias\$e.txt" -Encoding utf8
      "exit=$LASTEXITCODE" | Add-Content "evidencias\$e.txt"
    }
    Copy-Item -Recurse -Force evidencias "$ev\selenium_python"
  }
} finally {
  if ($app -and -not $app.HasExited) { Stop-Process -Id $app.Id -Force }
}
"FASE2_TERMINADA" | Out-File "$ev\fase2.ok"
