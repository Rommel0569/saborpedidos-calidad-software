# Ejecuta SaborPedidos en esta PC usando la base de datos de Supabase.
# Uso:  powershell -ExecutionPolicy Bypass -File conectar-supabase.ps1
$ErrorActionPreference = 'Stop'
$archivo = Join-Path $PSScriptRoot '.env'

if (-not (Test-Path -LiteralPath $archivo)) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot '.env.example') -Destination $archivo
    Write-Host "Se creo el archivo $archivo"
    Write-Host "Completelo con los datos de Supabase y vuelva a ejecutar este script."
    exit 1
}

foreach ($linea in Get-Content -LiteralPath $archivo -Encoding UTF8) {
    if ($linea -match '^\s*([A-Z_]+)\s*=(.*)$') {
        Set-Item -Path ("env:" + $Matches[1]) -Value $Matches[2].Trim()
    }
}

# Se revisa antes de arrancar, sin mostrar ningun valor
$problemas = @()
foreach ($nombre in 'DB_URL', 'DB_USER', 'DB_PASSWORD', 'ADMIN_PASSWORD', 'MESERO_PASSWORD', 'COCINA_PASSWORD', 'CAJERO_PASSWORD') {
    $valor = [Environment]::GetEnvironmentVariable($nombre)
    if ([string]::IsNullOrWhiteSpace($valor)) { $problemas += "Falta $nombre" }
    elseif ($valor -match 'SERVIDOR_DEL_POOLER|IDENTIFICADOR_DEL_PROYECTO') { $problemas += "$nombre todavia tiene el texto de ejemplo" }
    elseif ($nombre -like '*_PASSWORD' -and $nombre -ne 'DB_PASSWORD' -and $valor.Length -lt 10) { $problemas += "$nombre debe tener 10 caracteres o mas" }
}
if ($env:DB_URL -and $env:DB_URL -notlike 'jdbc:postgresql://*') { $problemas += 'DB_URL debe empezar con jdbc:postgresql://' }
if ($problemas) {
    $problemas | ForEach-Object { Write-Host "  - $_" }
    Write-Host "Corrija el archivo .env y vuelva a ejecutar."
    exit 1
}

$env:SPRING_PROFILES_ACTIVE = 'nube'
$env:SERVER_SERVLET_SESSION_COOKIE_SECURE = 'false'   # en esta PC se entra por http://localhost

$comando = Get-Command mvn -ErrorAction SilentlyContinue
if ($comando) { $mvn = $comando.Source }
else { $mvn = Join-Path $PSScriptRoot '..\..\tools\apache-maven-3.9.9\bin\mvn.cmd' }
if (-not (Test-Path -LiteralPath $mvn)) { Write-Host 'No se encontro Maven. Instale Maven 3.9 o abra el proyecto en IntelliJ.'; exit 1 }

Write-Host "Conectando con Supabase. Cuando aparezca 'Started', abra http://localhost:8080  (Ctrl+C para detener)"
Set-Location -LiteralPath $PSScriptRoot
& $mvn spring-boot:run
