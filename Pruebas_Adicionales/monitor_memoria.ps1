# Muestrea memoria y CPU del proceso de SaborPedidos cada 30 s mientras dure la prueba de estabilidad.
$ev = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "evidencia_final\jmeter_60min"
$out = Join-Path $ev "monitoreo_memoria.csv"
"hora,memoria_mb,cpu_s" | Out-File $out -Encoding ascii
$n = 0
while ($true) {
  $p = Get-CimInstance Win32_Process -Filter "Name='java.exe'" | Where-Object { $_.CommandLine -like "*restaurante-pedidos*" } | Select-Object -First 1
  if ($p) {
    $g = Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue
    if ($g) { "{0},{1:N1},{2:N1}" -f (Get-Date -Format s), ($g.WorkingSet64/1MB), $g.TotalProcessorTime.TotalSeconds | Add-Content $out -Encoding ascii }
    $n = 0
  } else { $n++ ; if ($n -gt 6) { break } }
  Start-Sleep 30
}
