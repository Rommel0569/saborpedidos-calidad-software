#!/usr/bin/env bash
# G05 - Paso 2: importar el producto ya construido al repositorio, en revisiones por capas (r2..r11).
# AVISO DE HONESTIDAD: el codigo se escribio antes de contar con el repositorio; estas revisiones lo ORDENAN por capas
# para que el historial sea auditable. Las revisiones posteriores (mejora de rendimiento, rama CC-01, conflicto,
# etiqueta v1.0.0) corresponden a cambios reales hechos sobre el repositorio.
set -u
source "$(dirname "$0")/00_comun.sh"
LOG=02_importacion_por_capas.txt
: > "$EVID/$LOG"
APP="$RAIZ/app"
P="$WC/producto"
J="src/main/java/pe/edu/unsa/calidad/restaurante"

copiar() { # copiar <origen relativo a app> (crea carpetas destino)
  mkdir -p "$P/$(dirname "$1")"
  cp -r "$APP/$1" "$P/$1"
}
confirmar() { # confirmar <usuario> <mensaje> <rutas...>
  local u="$1" m="$2"; shift 2
  registrar $LOG s "$u" add --force --parents --quiet "$@"
  registrar $LOG s "$u" commit -m "$m" "$@"
}

cd "$WC"
# ---- r2: proyecto Maven
copiar pom.xml; copiar README.md
mkdir -p "$P"
registrar $LOG s configurador add --quiet "$P"
registrar $LOG s configurador propset svn:ignore $'target\ndata\n*.iml' "$P"
confirmar configurador "r2: proyecto Maven (pom.xml con Spring Boot 3.3.5, JaCoCo, Selenium) y README de instalacion y ejecucion" "$P"

# ---- r3: modelo de datos
copiar "$J/RestauranteApplication.java"; copiar "$J/model"
confirmar desarrollador "r3: clase principal y entidades JPA (Usuario, Mesa, Producto, Pedido, DetallePedido, Pago, HistorialEstado, EventoAuditoria)" "$P"

# ---- r4: reglas de negocio y persistencia
copiar "$J/domain"; copiar "$J/repository"
confirmar desarrollador "r4: reglas de negocio puras (CalculadoraImportes, MaquinaEstados, Validadores) y repositorios JPA con bloqueo pesimista de mesa" "$P"

# ---- r5: servicios
copiar "$J/service"
confirmar desarrollador "r5: servicios transaccionales P01/P02/P03 (pedidos, pagos, catalogo, usuarios, reportes, auditoria)" "$P"

# ---- r6: seguridad, web y recursos
copiar "$J/config"; copiar "$J/web"; copiar src/main/resources
confirmar desarrollador "r6: seguridad por roles (Spring Security), API REST, controlador de pantallas, plantillas Thymeleaf y configuracion" "$P"

# ---- r7: pruebas unitarias
copiar src/test/java/pe/edu/unsa/calidad/restaurante/domain
copiar src/test/java/pe/edu/unsa/calidad/restaurante/service
confirmar evaluador "r7: pruebas unitarias G07 (52 casos PU-01..PU-52) sobre dominio y servicios con dobles Mockito" "$P"

# ---- r8: pruebas Selenium
copiar src/test/java/pe/edu/unsa/calidad/restaurante/web
copiar src/test/resources
confirmar evaluador "r8: suite de aceptacion Selenium G09 (SE-01..SE-11) con capturas de fallo y perfil de prueba H2 en memoria" "$P"

# ---- r9: diseno (G03)
mkdir -p "$WC/G03_Analisis"
cp -r "$RAIZ/G03_Analisis/uml" "$WC/G03_Analisis/uml"; cp -r "$RAIZ/G03_Analisis/png" "$WC/G03_Analisis/png"
confirmar analista "r9: G03 diagramas UML (casos de uso, clases, estados, secuencias, actividad del flujo completo, arquitectura, datos) en PlantUML y PNG" "$WC/G03_Analisis"

# ---- r10: dimensionamiento (G04)
mkdir -p "$WC/G04_Dimensionamiento"
cp "$RAIZ/G04_Dimensionamiento/generar_libro.py" "$RAIZ/G04_Dimensionamiento/G04_Estimacion_Restaurante.xlsx" "$WC/G04_Dimensionamiento/"
confirmar analista "r10: G04 libro de estimacion con formulas (NESMA, COSMIC, COCOMO, costos 1 y 3 personas, sensibilidad)" "$WC/G04_Dimensionamiento"

# ---- r11: rendimiento (G08)
mkdir -p "$WC/G08_Rendimiento"
cp -r "$RAIZ/G08_Rendimiento/plan" "$RAIZ/G08_Rendimiento/scripts" "$WC/G08_Rendimiento/"
confirmar desarrollador "r11: G08 plan JMeter (carga, estres, pico, estabilidad) y scripts de ejecucion y monitoreo" "$WC/G08_Rendimiento" 2>&1 || true

registrar $LOG s desarrollador update "$WC"
registrar $LOG s desarrollador log -q "$URL/trunk"
