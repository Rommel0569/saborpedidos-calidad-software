#!/usr/bin/env bash
# G05 - Paso final: etiqueta v1.0.0, comprobacion de que el codigo entregado coincide con la etiqueta,
# recuperacion de una revision anterior SIN perder la entrega vigente y respaldo portable del repositorio.
set -u
source "$(dirname "$0")/00_comun.sh"
LOG=06_etiqueta_recuperacion_respaldo.txt
: > "$EVID/$LOG"
ENTREGA="$RAIZ/ENTREGA"

cd "$WC"
registrar $LOG s configurador update .
HEAD_REV=$(s configurador info --show-item revision "$URL")
echo "### 1) Etiqueta v1.0.0 creada desde trunk@r$HEAD_REV (solo el responsable de configuracion puede escribir en /tags)" | tee -a "$EVID/$LOG"
registrar $LOG s configurador copy "$URL/trunk" "$URL/tags/v1.0.0" -m "r$((HEAD_REV+1)): etiqueta v1.0.0 (version final entregada) creada desde trunk@r$HEAD_REV"
registrar $LOG s configurador log -v -l 1 "$URL/tags/v1.0.0"

echo "### 2) El desarrollador NO puede modificar la etiqueta (permisos de solo lectura)" | tee -a "$EVID/$LOG"
registrar $LOG s desarrollador delete -m "intento no autorizado" "$URL/tags/v1.0.0/producto/README.md"

echo "### 3) El codigo entregado coincide con la etiqueta: se exporta la etiqueta y se compara con la copia de trabajo de trunk" | tee -a "$EVID/$LOG"
rm -rf "$RAIZ/_export_v1.0.0"
registrar $LOG s configurador export "$URL/tags/v1.0.0" "$RAIZ/_export_v1.0.0" | tail -3
{ echo "\$ diff -r (excluyendo target/, data/ y .svn) entre trunk y la etiqueta exportada"; diff -r -q -x target -x data -x .svn "$WC" "$RAIZ/_export_v1.0.0" && echo "SIN DIFERENCIAS: la etiqueta v1.0.0 coincide con trunk"; } 2>&1 | tee -a "$EVID/$LOG"
registrar $LOG s configurador diff --summarize "$URL/trunk" "$URL/tags/v1.0.0"
echo "(salida vacia de svn diff --summarize = trunk y etiqueta identicos)" | tee -a "$EVID/$LOG"

echo "### 4) Recuperacion de una revision anterior (r11: sin la mejora de cache ni CC-01) sin perder la entrega vigente" | tee -a "$EVID/$LOG"
rm -rf "$RAIZ/_recuperado_r11"
registrar $LOG s configurador export -r 11 "$URL/trunk/producto" "$RAIZ/_recuperado_r11" | tail -2
{ echo "Contenido recuperado (r11) tiene ANULADO / cache?"; grep -c "ANULADO" "$RAIZ/_recuperado_r11/src/main/java/pe/edu/unsa/calidad/restaurante/model/EstadoPedido.java"; ls "$RAIZ/_recuperado_r11/src/main/java/pe/edu/unsa/calidad/restaurante/config/"; } 2>&1 | tee -a "$EVID/$LOG"
registrar $LOG s configurador copy -r 11 "$URL/trunk" "$URL/branches/recuperacion-r11" -m "recuperacion: copia de trunk@r11 en una rama (no altera trunk ni la etiqueta v1.0.0)"
echo "-- la etiqueta v1.0.0 y trunk siguen intactos:" | tee -a "$EVID/$LOG"
registrar $LOG s configurador diff --summarize "$URL/trunk" "$URL/tags/v1.0.0"
registrar $LOG s configurador log -q -l 5 "$URL"

echo "### 5) Respaldo portable del repositorio (svnadmin verify + dump + copia comprimida)" | tee -a "$EVID/$LOG"
mkdir -p "$RAIZ/G05_Configuracion/respaldo"
registrar $LOG svnadmin verify "$REPO_DIR" | tail -3
svnadmin dump "$REPO_DIR" > "$RAIZ/G05_Configuracion/respaldo/restaurante.svndump" 2>> "$EVID/$LOG"
ls -la "$RAIZ/G05_Configuracion/respaldo/restaurante.svndump" | tee -a "$EVID/$LOG"
echo "### 6) Restauracion de prueba desde el dump en un repositorio nuevo (comprueba que el respaldo es utilizable)" | tee -a "$EVID/$LOG"
rm -rf "$RAIZ/_repo_restaurado"
registrar $LOG svnadmin create "$RAIZ/_repo_restaurado"
svnadmin load "$RAIZ/_repo_restaurado" < "$RAIZ/G05_Configuracion/respaldo/restaurante.svndump" 2>&1 | tail -3 | tee -a "$EVID/$LOG"
registrar $LOG svnlook youngest "$RAIZ/_repo_restaurado"
registrar $LOG svnlook tree "$RAIZ/_repo_restaurado" --full-paths -r "$(svnlook youngest "$RAIZ/_repo_restaurado")" "/tags"
