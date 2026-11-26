# Monitor de recursos (G08). Herramienta: PowerShell Get-Process. Muestrea CPU y memoria del proceso cada 5 s.
# CPU % = tiempo de CPU consumido / (tiempo transcurrido * nucleos logicos). Termina cuando el proceso termina.
param([int]$IdProceso, [string]$Archivo)
"hora,cpu_pct,memoria_mb" | Out-File $Archivo -Encoding ascii
$n = [Environment]::ProcessorCount
$p = Get-Process -Id $IdProceso -ErrorAction SilentlyContinue
if (-not $p) { exit }
$prev = $p.TotalProcessorTime.TotalSeconds; $t0 = Get-Date
while ($true) {
  Start-Sleep 5
  $p = Get-Process -Id $IdProceso -ErrorAction SilentlyContinue
  if (-not $p) { break }
  $now = Get-Date; $cpu = $p.TotalProcessorTime.TotalSeconds
  $pct = [math]::Round((($cpu - $prev) / (($now - $t0).TotalSeconds * $n)) * 100, 1)
  "{0},{1},{2}" -f $now.ToString("HH:mm:ss"), $pct, [math]::Round($p.WorkingSet64 / 1MB, 1) | Out-File $Archivo -Append -Encoding ascii
  $prev = $cpu; $t0 = $now
}
