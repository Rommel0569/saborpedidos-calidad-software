# Ejecuta en orden los 4 escenarios de G08: carga, estres, pico y estabilidad.
# Uso: powershell -File ejecutar-todos.ps1 -Etiqueta antes -Jar <jar> [-Escenarios carga,estres,pico,estabilidad]
param(
  [Parameter(Mandatory)][string]$Etiqueta,
  [Parameter(Mandatory)][string]$Jar,
  [string[]]$Escenarios = @("carga", "estres", "pico", "estabilidad")
)
foreach ($e in $Escenarios) {
  Write-Host "=== $Etiqueta / $e : $(Get-Date -Format s)"
  & powershell -NoProfile -File (Join-Path $PSScriptRoot "ejecutar-escenario.ps1") -Escenario $e -Etiqueta $Etiqueta -Jar $Jar
  Start-Sleep 10
}
Write-Host "=== TODOS LOS ESCENARIOS TERMINADOS: $(Get-Date -Format s)"
