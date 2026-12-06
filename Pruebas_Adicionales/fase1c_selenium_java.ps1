# Descarga msedgedriver (misma version que Edge) y re-ejecuta AceptacionWebIT + CapturasPantallasIT con Edge.
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$ev = Join-Path $aqui "evidencia_final"
$jh = (& java -XshowSettings:properties -version 2>&1 | Select-String "java.home").ToString().Split("=")[1].Trim()
$env:JAVA_HOME = $jh; $env:Path = "$jh\bin;$env:Path"
$edge = (Get-Item "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe").VersionInfo.ProductVersion
"Edge $edge" | Out-File "$ev\0_edge_version.txt"
$dir = Join-Path $aqui "tools\edgedriver"
New-Item -ItemType Directory -Force $dir | Out-Null
if (-not (Test-Path "$dir\msedgedriver.exe")) {
  Invoke-WebRequest "https://msedgedriver.microsoft.com/$edge/edgedriver_win64.zip" -OutFile "$dir\d.zip" -UseBasicParsing
  Expand-Archive "$dir\d.zip" -DestinationPath $dir -Force
}
Set-Location (Join-Path $aqui "..\producto")
mvn -B test "-Dtest=AceptacionWebIT,CapturasPantallasIT" -Dnavegador=edge "-Dwebdriver.edge.driver=$dir\msedgedriver.exe" 2>&1 | Out-File "$ev\2c_selenium_java_edge.txt" -Encoding utf8
Copy-Item -Recurse -Force target\surefire-reports "$ev\surefire-reports-selenium" -ErrorAction SilentlyContinue
Copy-Item -Recurse -Force target\capturas-selenium "$ev\capturas-java" -ErrorAction SilentlyContinue
"FASE1C_TERMINADA" | Out-File "$ev\fase1c.ok"
