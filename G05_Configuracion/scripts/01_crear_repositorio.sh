#!/usr/bin/env bash
# G05 - Paso 1: crear el repositorio, usuarios por rol, permisos por ruta y la estructura trunk/branches/tags.
set -u
source "$(dirname "$0")/00_comun.sh"
LOG=01_creacion_repositorio.txt
: > "$EVID/$LOG"

echo "### Crear repositorio con svnadmin" | tee -a "$EVID/$LOG"
mkdir -p "$(dirname "$REPO_DIR")"
registrar $LOG svnadmin create "$REPO_DIR"

# ---- configuracion de acceso: usuarios = ROLES del proyecto (cada integrante rota entre roles)
cat > "$REPO_DIR/conf/svnserve.conf" <<'CFG'
[general]
anon-access = none
auth-access = write
password-db = passwd
authz-db = authz
realm = Restaurante-Calidad-GrupoE
CFG
cat > "$REPO_DIR/conf/passwd" <<'PW'
[users]
analista = clave-analista
desarrollador = clave-desarrollador
configurador = clave-configurador
evaluador = clave-evaluador
PW
cat > "$REPO_DIR/conf/authz" <<'AZ'
# Politica de permisos (G05). Roles = analista, desarrollador, configurador (responsable de configuracion), evaluador (calidad)
[/]
analista = r
desarrollador = r
configurador = rw
evaluador = r

[/trunk]
analista = rw
desarrollador = rw
configurador = rw
evaluador = r

# Carpeta src: el evaluador necesita escribir aqui para crear src/test; src/main queda restringido por la regla siguiente
[/trunk/producto/src]
analista = r
desarrollador = rw
configurador = rw
evaluador = rw

# El codigo fuente solo lo modifican desarrollador y configurador
[/trunk/producto/src/main]
analista = r
desarrollador = rw
configurador = rw
evaluador = r

# Las pruebas las mantienen el evaluador y el desarrollador
[/trunk/producto/src/test]
analista = r
desarrollador = rw
configurador = rw
evaluador = rw

[/branches]
analista = r
desarrollador = rw
configurador = rw
evaluador = r

# Las etiquetas (versiones liberadas) solo las crea el responsable de configuracion
[/tags]
analista = r
desarrollador = r
configurador = rw
evaluador = r
AZ
echo "### Configuracion escrita en $REPO_DIR/conf (svnserve.conf, passwd, authz)" | tee -a "$EVID/$LOG"

echo "### Iniciar svnserve (daemon, puerto 3690)" | tee -a "$EVID/$LOG"
# En Windows svnserve -d no se desacopla: se lanza como proceso independiente desde PowerShell.
powershell.exe -NoProfile -Command "Start-Process -WindowStyle Hidden -FilePath '$(cygpath -w "$SVNBIN/svnserve.exe")' -ArgumentList '-d','--foreground','-r','$(cygpath -w "$(dirname "$REPO_DIR")")','--listen-port','3690'"
echo "svnserve iniciado (svn://localhost:3690)" | tee -a "$EVID/$LOG"
sleep 3

echo "### r1: estructura estandar (la crea el responsable de configuracion)" | tee -a "$EVID/$LOG"
registrar $LOG s configurador mkdir -m "r1: estructura estandar del repositorio (trunk, branches, tags)" "$URL/trunk" "$URL/branches" "$URL/tags"

echo "### Verificacion de permisos por rol" | tee -a "$EVID/$LOG"
echo "-- el evaluador intenta crear una etiqueta (debe ser DENEGADO)" | tee -a "$EVID/$LOG"
registrar $LOG s evaluador mkdir -m "intento no autorizado" "$URL/tags/prueba-denegada"
echo "-- el desarrollador intenta crear una etiqueta (debe ser DENEGADO)" | tee -a "$EVID/$LOG"
registrar $LOG s desarrollador mkdir -m "intento no autorizado" "$URL/tags/prueba-denegada"
echo "-- el evaluador intenta escribir en trunk (debe ser DENEGADO)" | tee -a "$EVID/$LOG"
registrar $LOG s evaluador mkdir -m "intento no autorizado" "$URL/trunk/prueba-denegada"
echo "-- credenciales incorrectas (debe fallar la autenticacion)" | tee -a "$EVID/$LOG"
registrar $LOG svn --username desarrollador --password incorrecta --no-auth-cache --non-interactive ls "$URL"

echo "### Checkout del trunk (copia de trabajo en $WC)" | tee -a "$EVID/$LOG"
registrar $LOG s desarrollador checkout "$URL/trunk" "$WC"
registrar $LOG s desarrollador info "$WC"
