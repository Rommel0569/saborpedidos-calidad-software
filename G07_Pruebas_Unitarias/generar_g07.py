"""Informe G07 (pruebas unitarias). Uso: python generar_g07.py <carpeta_producto> <version>
Lee: @DisplayName del codigo, reportes Surefire, jacoco.csv y las evidencias del defecto controlado."""
import csv
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import catalogo_pruebas as cp  # noqa: E402
import docgen as g  # noqa: E402

PROD = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "wc" / "producto"
VERSION = sys.argv[2] if len(sys.argv) > 2 else "1.0.0"
AQUI = Path(__file__).parent
EV = AQUI / "evidencias_defecto"

cat = [c for c in cp.catalogo(PROD / "src" / "test") if c["id"].startswith("PU")]
clases, casos = cp.resultados(PROD / "target" / "surefire-reports")
est = cp.estado_por_id(casos, cp.mapa_metodos(PROD / "src" / "test"))
fecha = next((v["timestamp"][:10] for v in clases.values() if v.get("timestamp")), "?")

PREP = {
    "CalculadoraImportesTest": "Valores BigDecimal literales; sin dobles (funciones puras)",
    "MaquinaEstadosTest": "Enumeraciones de estado y rol; sin dobles (funciones puras)",
    "ValidadoresTest": "Objetos de dominio creados en cada prueba; sin dobles",
    "PedidoServiceTest": "Dobles Mockito de repositorios y auditoria; datos en @BeforeEach",
    "PagoReporteServiceTest": "Dobles Mockito de repositorios y auditoria; datos en @BeforeEach",
    "CatalogoUsuarioServiceTest": "Dobles Mockito de repositorios y PasswordEncoder",
    "ProveedorAutenticacionConCacheTest": "UserDetailsService y PasswordEncoder de prueba (contador de comparaciones)",
}

# --- cobertura
cob = {}
csv_path = PROD / "target" / "site" / "jacoco" / "jacoco.csv"
if csv_path.exists():
    for r in csv.DictReader(open(csv_path)):
        pkg = r["PACKAGE"].split(".")[-1]
        c = cob.setdefault(pkg, [0, 0])
        c[0] += int(r["LINE_MISSED"])
        c[1] += int(r["LINE_COVERED"])


def pc(m, c):
    return f"{100 * c / (m + c):.1f} %" if (m + c) else "-"


dom, srv = cob.get("domain", [0, 0]), cob.get("service", [0, 0])
neg = [dom[0] + srv[0], dom[1] + srv[1]]

d = g.nuevo("Pruebas unitarias del producto", "Guia 7 - Pruebas unitarias (JUnit 5 + Mockito + JaCoCo)", f"v{VERSION}", "G07")
g.h(d, "I. Objetivo")
g.p(d, "Verificar con pruebas automatizadas las reglas de negocio reales de SaborPedidos (calculo de importes, maquina de estados, validaciones, cobro, reportes, catalogo y usuarios), "
       "medir la cobertura de lineas del paquete de logica de negocio y demostrar que una prueba detecta un defecto introducido a proposito.")
g.h(d, "II. Procedimiento realizado")
g.lista(d, [
    "Configuracion: JUnit Jupiter 5.10.5 y Mockito 5.11.0 (via spring-boot-starter-test 3.3.5), Maven Surefire 3.2.5, JaCoCo 0.8.12. Solo API Jupiter; no se mezcla JUnit 4.",
    "Se disenaron casos sobre 9 componentes de negocio (minimo exigido: 3): CalculadoraImportes, MaquinaEstados, ValidadorPedido/ValidadorPago, PedidoService, PagoService/ReporteService, CatalogoService/UsuarioService/AuditoriaService y el proveedor de autenticacion con cache.",
    "Cada caso tiene un identificador PU-nn y el requisito vinculado en el nombre visible ([RF-xx]); el catalogo de este informe se genera leyendo el codigo (no puede divergir).",
    "Las unidades se aislan con dobles (Mockito) cuando dependen de repositorios; los datos se crean en @BeforeEach para que el orden de ejecucion no influya.",
    "Comando documentado: mvn test (pruebas y reporte) y mvn verify (ademas exige >= 80 % de lineas en domain y service).",
    "Defecto controlado: ver seccion III.4.",
])
g.nota(d, "A diferencia del ejemplo Rectangle de la guia, NINGUNA prueba captura AssertionError ni imprime mensajes: las aserciones se propagan a JUnit, que registra el caso como fallido. "
          "Se sustituyo JUnit 4.12 de la guia por JUnit 5 (version vigente de Spring Boot 3.3.5); es una decision justificada y registrada.", "aviso")

g.h(d, "III. Resultados obtenidos")
g.h(d, "III.1 Resultado de la ejecucion", 2)
tot = sum(int(v["tests"]) for k, v in clases.items() if k.endswith("Test"))
fal = sum(int(v["failures"]) + int(v["errors"]) for k, v in clases.items() if k.endswith("Test"))
g.tabla(d, ["Clase de prueba", "Casos", "Fallos/errores", "Omitidos", "Tiempo (s)"],
        [[k, v["tests"], int(v["failures"]) + int(v["errors"]), v["skipped"], v["time"]] for k, v in sorted(clases.items()) if k.endswith("Test")] +
        [["TOTAL (pruebas unitarias)", tot, fal, "-", "-"]], [7, 2.5, 3, 2.5, 2.5], tam=8.5)
g.p(d, f"Fecha de ejecucion: {fecha}. Version probada: {VERSION} (codigo en la etiqueta v{VERSION}). Reportes: target/surefire-reports/*.xml.")

g.h(d, "III.2 Catalogo de casos de prueba", 2)
g.p(d, "Campos de la guia: ID y requisito; unidad y objetivo; datos y preparacion; resultado esperado (incluido en el objetivo); ejecucion (fecha, version, estado, reporte); defecto y cierre.")
filas = []
for c in cat:
    filas.append([c["id"], c["reqs"], c["clase"].replace("Test", ""), c["desc"], PREP.get(c["clase"], "-"), f"{fecha} / v{VERSION} / {est.get(c['id'], 'NO EJECUTADO')}"])
g.tabla(d, ["ID", "Requisito", "Unidad", "Objetivo y resultado esperado", "Datos y preparacion", "Ejecucion"], filas, [1.3, 2, 2.6, 5.6, 3, 2.5], tam=7.5)
g.p(d, "Defecto y cierre: salvo el defecto controlado DEF-C1 (III.4) y los de DEF-01..DEF-06 del registro de defectos, no se registraron incidencias por caso.")

g.h(d, "III.3 Cobertura de lineas (JaCoCo)", 2)
g.tabla(d, ["Paquete", "Lineas perdidas", "Lineas cubiertas", "Cobertura"],
        [["domain", dom[0], dom[1], pc(*dom)], ["service", srv[0], srv[1], pc(*srv)], ["TOTAL logica de negocio (domain + service)", neg[0], neg[1], pc(*neg)]], [7, 3, 3, 3], tam=9)
g.tabla(d, ["Declaracion", "Detalle"], [
    ["Incluido en la meta (>= 80 %)", "pe.edu.unsa.calidad.restaurante.domain y .service (reglas y casos de uso)"],
    ["Excluido de la meta", "model (entidades con solo accesores), repository (interfaces Spring Data), web (controladores; cubiertos por Selenium/API), config (seguridad y datos semilla; cubiertos por SeguridadApiIT) y la clase principal"],
    ["Regla automatica", "jacoco:check en mvn verify: falla si la cobertura de lineas de domain+service baja de 0.80"],
    ["Aviso", "Alcanzar cobertura no sustituye comprobar el comportamiento: se midio ademas con casos validos, invalidos, limites y excepciones, y con el defecto controlado."],
], [4.5, 11.5], tam=8.5)

g.h(d, "III.4 Defecto controlado y regresion", 2)
g.p(d, "Se modifico temporalmente ValidadorPago (rf-16): 'monto < total' paso a 'monto <= total'. Un monto igual al total deberia ser valido (PU-23) pero el defecto lo rechaza.")


def leer(nombre, lineas=14, filtro=None):
    f = EV / nombre
    if not f.exists():
        return "[evidencia no encontrada: ejecutar scripts/defecto_controlado.sh]"
    t = f.read_text(encoding="utf-8", errors="ignore").splitlines()
    if filtro:
        t = [x for x in t if re.search(filtro, x)]
    return "\n".join(t[:lineas])


for titulo, arch, filtro in [("Diferencia introducida (svn diff)", "01_diff_defecto.txt", r"^[-+@]|^Index"),
                             ("Ejecucion CON el defecto (la suite falla)", "02_ejecucion_con_defecto.txt", r"Tests run:|FAIL|ERROR\]\s+\w+Test|expected|codigo de salida"),
                             ("Restauracion (svn revert)", "03_restauracion.txt", None),
                             ("Ejecucion DESPUES de restaurar (la suite aprueba)", "04_ejecucion_restaurada.txt", r"Tests run:.*Fail|BUILD|codigo de salida")]:
    g.p(d, titulo, negrita=True)
    g.nota(d, leer(arch, 12, filtro), "ok" if "restaur" in titulo.lower() or "DESPUES" in titulo else "aviso")

g.p(d, "Regresion tras el cambio CC-01 (G02): se repitieron las pruebas afectadas (MaquinaEstadosTest, PedidoServiceTest) y la suite completa; resultado en III.1 y en el informe de G02.", negrita=False)

g.h(d, "IV. Analisis de resultados")
g.lista(d, [
    f"La cobertura de lineas de la logica de negocio es {pc(*neg)} (meta 80 %), pero la cifra solo cuenta ejecucion de lineas; el valor de la suite esta en sus aserciones y en que detecto el defecto controlado.",
    "Las pruebas de dominio (CalculadoraImportes, MaquinaEstados, Validadores) no usan dobles ni base de datos: son rapidas (< 1 s) y deterministas.",
    "Las pruebas con Mockito verifican tambien la ATOMICIDAD observable: ante entradas invalidas no se invoca save() ni cambia el estado de la mesa (PU-29, PU-30, PU-38).",
    "Limitacion: los dobles no prueban SQL, transacciones reales ni concurrencia; eso se cubre con pruebas de integracion (ConcurrenciaIT, RespaldoPersistenciaIT) y Selenium.",
    "Limitacion: no se midio cobertura de ramas ni mutacion; seria el siguiente paso para medir la calidad de las aserciones.",
])
g.h(d, "V. Conclusiones")
g.lista(d, [
    "Las reglas de negocio criticas (importes exactos, flujo de estados, validaciones y cobro) estan verificadas de forma automatica y repetible.",
    "El defecto controlado fue detectado por JUnit y el resultado volvio a ser correcto al restaurar el codigo: la suite no oculta fallos.",
    "El catalogo se genera desde el codigo, lo que evita desalineacion entre documentacion y pruebas.",
])
g.h(d, "Cuestionario (PRAC07)")
g.tabla(d, ["Pregunta", "Respuesta"], [
    ["a) Que tipo de prueba se realiza con las pruebas unitarias y que aspecto de calidad mide?", "Prueba de caja blanca/estructural de unidades aisladas (clases o funciones). Mide principalmente correccion funcional de la logica y mantenibilidad (capacidad de detectar regresiones al cambiar el codigo)."],
    ["b) Son obligatorias? Por que?", "No lo son por norma, pero son una practica profesional indispensable: detectan defectos cuando son baratos de corregir, documentan el comportamiento esperado y permiten repetir la verificacion tras cada cambio (regresion). En este curso son obligatorias como evidencia del trabajo."],
    ["c) Que modelos de calidad usan sus resultados?", "ISO/IEC 25010 (adecuacion funcional, fiabilidad, mantenibilidad), el modelo de McCall (correccion, facilidad de prueba) y metricas de procesos como cobertura y densidad de defectos en CMMI/ISO 9126."],
], [5.5, 10.5], tam=9)
g.guardar(d, AQUI / "G07_Informe_Pruebas_Unitarias.docx")
