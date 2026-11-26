#!/usr/bin/env bash
# G07 - Defecto controlado: se introduce TEMPORALMENTE un error en una regla de negocio, se comprueba que JUnit lo detecta
# (la asercion falla y el ejecutor lo registra como fallido) y se restaura el codigo con svn revert.
# La asercion NO se captura ni se imprime: se propaga al ejecutor (a diferencia del ejemplo Rectangle de la guia).
set -u
RAIZ="/c/Users/USER/Documents/CALIDADLAB+"
export PATH="$RAIZ/tools/subversion/bin:$PATH"
MVN="$RAIZ/tools/apache-maven-3.9.9/bin/mvn"
WC="${1:-$RAIZ/wc}"
EVID="$RAIZ/G07_Pruebas_Unitarias/evidencias_defecto"
mkdir -p "$EVID"
cd "$WC/producto" || exit 1
F="src/main/java/pe/edu/unsa/calidad/restaurante/domain/ValidadorPago.java"

echo "== Estado inicial (debe estar sin modificaciones en $F)" | tee "$EVID/00_estado_inicial.txt"
svn status "$F" | tee -a "$EVID/00_estado_inicial.txt"
svn info --show-item revision . | sed 's/^/revision de la copia de trabajo: r/' | tee -a "$EVID/00_estado_inicial.txt"

echo "== 1) Introducir el defecto: 'monto < total' pasa a 'monto <= total' (un monto exactamente igual al total se rechazaria)"
sed -i 's/montoRecibido.compareTo(pedido.getTotal()) < 0/montoRecibido.compareTo(pedido.getTotal()) <= 0/' "$F"
svn diff "$F" > "$EVID/01_diff_defecto.txt"; cat "$EVID/01_diff_defecto.txt"

echo "== 2) Ejecutar la suite afectada CON el defecto (se espera FALLO)"
"$MVN" -B test -Dtest=ValidadoresTest,PagoReporteServiceTest > "$EVID/02_ejecucion_con_defecto.txt" 2>&1
echo "codigo de salida de maven: $?" | tee -a "$EVID/02_ejecucion_con_defecto.txt"
grep -E "Tests run:|FAIL|PU-2[3-6]|PU-3[78]|expected|AssertionFailedError" "$EVID/02_ejecucion_con_defecto.txt" | head -20

echo "== 3) Restaurar el codigo (svn revert)"
svn revert "$F" | tee "$EVID/03_restauracion.txt"
svn status "$F" | tee -a "$EVID/03_restauracion.txt"; echo "(sin salida = archivo igual a la revision)" | tee -a "$EVID/03_restauracion.txt"

echo "== 4) Ejecutar de nuevo la suite (se espera APROBADA)"
"$MVN" -B test -Dtest=ValidadoresTest,PagoReporteServiceTest > "$EVID/04_ejecucion_restaurada.txt" 2>&1
echo "codigo de salida de maven: $?" | tee -a "$EVID/04_ejecucion_restaurada.txt"
grep -E "Tests run:|BUILD" "$EVID/04_ejecucion_restaurada.txt" | tail -4
