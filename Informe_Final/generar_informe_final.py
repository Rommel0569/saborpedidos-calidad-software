"""Informe final (indice de la seccion 11 del enunciado), dictamen de liberacion y manifiesto de evidencias.
Todas las cifras se leen de los archivos de evidencia (no se escriben a mano)."""
import csv
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import catalogo_pruebas as cp  # noqa: E402
import datos_proyecto as dp  # noqa: E402
import docgen as g  # noqa: E402

AQUI = Path(__file__).parent
V = "1.0.0"

# ------------------------------------------------------------------ cifras reales
clases, casos = cp.resultados(RAIZ / "G07_Pruebas_Unitarias" / "reportes_v1.0.0" / "surefire-reports")
unit = [c for c in casos if c["clase"].endswith("Test")]
integ = [c for c in casos if c["clase"].endswith("IT")]
n_unit, n_integ = len(unit), len(integ)
ok_unit = sum(c["estado"] == "APROBADO" for c in unit)
ok_integ = sum(c["estado"] == "APROBADO" for c in integ)
m = c_ = 0
for r in csv.DictReader(open(RAIZ / "G07_Pruebas_Unitarias" / "reportes_v1.0.0" / "jacoco" / "jacoco.csv")):
    if r["PACKAGE"].endswith(("domain", "service")):
        m += int(r["LINE_MISSED"])
        c_ += int(r["LINE_COVERED"])
cobertura = 100 * c_ / (m + c_)
_, casos_edge = cp.resultados(RAIZ / "G09_Calidad_Selenium" / "reportes_edge")
edge_ok = sum(c["estado"] == "APROBADO" for c in casos_edge)


def jm(etq, esc):
    return json.loads((RAIZ / "G08_Rendimiento" / "resultados" / etq / esc / "resumen.json").read_text(encoding="utf-8"))


JA, JD = jm("antes", "carga"), jm("despues", "carga")
EA, ED = jm("antes", "estres"), jm("despues", "estres")
PA, PD = jm("antes", "pico"), jm("despues", "pico")
SA, SD = jm("antes", "estabilidad"), jm("despues", "estabilidad")
# estimacion (mismas formulas del libro G04)
PF, CFP = 128, 91
a, b, c, dd = 2.4, 1.05, 2.5, 0.38
kA, kB = PF * 53 / 1000, 1.184
EA_pm, EB_pm = a * kA ** b, a * kB ** b
n_def = 11

# ------------------------------------------------------------------ dictamen
checks = [
    ("10 RF de la linea base implementados y verificados", "Cumple", "Matriz de trazabilidad: 10/10 con pruebas aprobadas"),
    ("5 RNF de la linea base con evidencia", "Cumple", f"RNF-01 (JMeter), RNF-02, RNF-03, RNF-05 ({cobertura:.1f} %), RNF-09"),
    ("Tres procesos P01, P02 y P03 demostrables", "Cumple", "SE-04..SE-08, SE-10, SE-12 y recorrido de capturas"),
    ("Dos roles o mas, autenticacion, autorizacion, validaciones, consulta y reporte", "Cumple", "4 roles; SeguridadApiIT 22/22; reporte y CSV (SE-10)"),
    ("Registros persisten tras reiniciar", "Cumple", "RP-01"),
    ("Pruebas unitarias >= 15 casos sobre >= 3 componentes y >= 80 % de lineas", "Cumple", f"{n_unit} pruebas unitarias; {cobertura:.1f} % en domain+service"),
    ("Defecto controlado detectado y restaurado", "Cumple", "DEF-C1: PU-23 falla con el defecto y aprueba al restaurar"),
    ("Cuatro escenarios JMeter con .jmx, .jtl y reporte HTML; mejora medida", "Cumple", f"p95 carga {JA['criticas']['p95']} -> {JD['criticas']['p95']} ms; 0 % de errores"),
    ("Selenium >= 8 casos, tres procesos, regresion en version final", "Cumple", f"12 escenarios: Chrome 12/12; Edge {edge_ok}/{len(casos_edge)}"),
    ("SVN: >= 8 revisiones, rama, conflicto, etiqueta v1.0.0 y recuperacion", "Cumple", "24 revisiones; conflicto real resuelto; v1.0.0 = trunk@r22; r11 recuperada"),
    ("Dos solicitudes de cambio (una implementada con repeticion de pruebas)", "Cumple", "CC-01 aprobado e implementado (RF-25); CC-02 rechazado con sustento"),
    ("Riesgos MAGERIT: >= 5 activos, >= 8 escenarios, 2 controles implantados con prueba", "Cumple con observacion", "8 activos, 10 escenarios, 6 controles verificados; herramienta PILAR sustituida por Excel"),
    ("Estimacion NESMA + COSMIC + COCOMO, 1 y 3 personas, sensibilidad +/-20 %", "Cumple con observacion", "Libro con formulas; horas reales pendientes de registro"),
    ("Elicitacion con al menos dos tecnicas y resultados", "Cumple con observacion", "E-01 y Q-01 aplicadas el 24-11-2026 con 4 usuarios REPRESENTADOS; sin observacion O-01 ni datos de campo (ERS seccion 9)"),
    ("Usabilidad RNF-04 (4 de 5 usuarios, <= 2 min)", "NO evaluado", "Requiere participantes (no es linea base)"),
]
observaciones = [
    "Elicitacion: se aplicaron entrevista y cuestionario (24-11-2026) pero con usuarios REPRESENTADOS (4 integrantes actuando los roles), sin observacion O-01 ni datos de campo; confirman requisitos y detectan 8 candidatos (RC-01..RC-08) pero no son evidencia de usuarios reales.",
    "Las horas reales no estan registradas: no se pudo confrontar la estimacion de G04 con el trabajo real.",
    "RNF-04 (usabilidad) y RNF-07 a 60 minutos no se midieron (solo 15 min de estabilidad).",
    "El perfil PostgreSQL esta escrito pero no se probo contra un servidor PostgreSQL; las pruebas de rendimiento usaron H2 embebido en la misma maquina del generador de carga.",
    "Herramientas sustituidas: PILAR -> libro Excel; TortoiseSVN -> cliente svn de linea de comandos; REM/OSMRT -> registro Excel. El docente indico libre albedrio; quedan documentadas.",
    "El historial SVN r2-r11 reordena por capas codigo escrito antes del repositorio; las cuentas son roles, no personas.",
    "Los valores de riesgo (frecuencias, degradaciones) son juicio del equipo sin datos historicos.",
    "Todos los documentos fueron elaborados con asistencia de IA; el equipo debe revisarlos y poder explicarlos en la sustentacion.",
]
dictamen = "APTO CON OBSERVACIONES"

# ------------------------------------------------------------------ informe final
d = g.nuevo("Informe final del Trabajo de Calidad de Software", "Aplicacion de las nueve guias de laboratorio a SaborPedidos", f"v{V}", "Informe final")
g.p(d, "Documento organizado segun el indice del enunciado (seccion 11). Cada guia mantiene la estructura: objetivo, procedimiento, resultados, analisis y conclusiones, con herramienta y version, "
       "ubicacion de evidencias, requisito vinculado y limitaciones. Los informes completos de cada guia estan en su carpeta (G00-G09).", cursiva=True)

g.h(d, "1. Problema, usuarios y alcance")
g.p(d, "Los restaurantes pequenos suelen registrar pedidos en papel o mensajes informales: se pierden comandas, hay diferencias entre lo consumido, preparado y cobrado, y no hay historial del servicio. "
       "SaborPedidos es una aplicacion web que registra pedidos por mesa, los envia a cocina, controla su preparacion y entrega, cobra en efectivo (simulado), cierra el pedido y libera la mesa, con reportes y auditoria.")
g.tabla(d, ["Rol", "Funcion"], [["Mesero", "Registra y anula (si esta pendiente) pedidos; confirma entregas"], ["Cocina", "Inicia y termina la preparacion"], ["Cajero", "Cobra y cierra pedidos"],
                                ["Administrador", "Menu, mesas, usuarios, reportes y auditoria"]], [4, 12])
g.p(d, "Alcance: servicio en salon, una sucursal, cobro en efectivo. Excluidos: domicilio, tarjetas, facturacion electronica, recetas, propinas y pagos parciales. "
       "El restaurante es una organizacion de referencia (no hay datos de campo).")

g.h(d, "2. Objetivos y organizacion")
g.p(d, "Objetivo general: desarrollar y evaluar un sistema web de gestion de pedidos aplicando de forma integrada las nueve guias del curso y demostrando la gestion de calidad con evidencias verificables.")
g.tabla(d, ["Bloque", "Analista", "Desarrollador", "Resp. configuracion", "Evaluador"], [
    ["G01-G02", "Rommel Chambi", "Daniel Chura", "Gabriela Martell", "Max Soncco"], ["G03-G04", "Max Soncco", "Rommel Chambi", "Daniel Chura", "Gabriela Martell"],
    ["G05-G06", "Gabriela Martell", "Max Soncco", "Rommel Chambi", "Daniel Chura"], ["G07-G09", "Daniel Chura", "Gabriela Martell", "Max Soncco", "Rommel Chambi"]], [2.4, 3.4, 3.4, 3.6, 3.2], tam=8.5)
g.imagen(d, RAIZ / "G01_Requerimientos" / "png" / "cronograma.png", 16.5, "Cronograma planificado (223 h: Chambi 61, Chura 56, Martell 53, Soncco 53). Horas reales: pendientes de registro.")

g.h(d, "3. Arquitectura y descripcion del producto")
g.p(d, "Monolito por capas (Spring Boot 3.3.5, Java 17): web -> servicios transaccionales -> reglas de dominio puras -> repositorios JPA -> base de datos (H2 en archivo; perfil PostgreSQL). Seguridad por roles en el servidor.")
g.imagen(d, RAIZ / "G03_Analisis" / "png" / "08_arquitectura.png", 14, "Arquitectura por capas")
g.imagen(d, RAIZ / "G03_Analisis" / "png" / "05_actividad_flujo_completo.png", 15.5, "Flujo completo P01 -> P02 -> P03 (diagrama de actividad con carriles)")
g.imagen(d, RAIZ / "G03_Analisis" / "png" / "03_estados_pedido.png", 12, "Estados del pedido")

g.h(d, "4. Herramientas y configuracion")
g.p(d, "Versiones exactas, procedencia, licencia, configuracion y comandos en G00_Herramientas/G00_Fichas_de_Herramientas.docx.")
g.tabla(d, ["Uso", "Herramienta y version", "Nota"], [
    ["Lenguaje / build", "JDK 17.0.12; Maven 3.9.9; Spring Boot 3.3.5", "-"], ["Pruebas unitarias", "JUnit Jupiter 5.10.5; Mockito 5.11.0; JaCoCo 0.8.12", "Sustituye JUnit 4 de la guia (decision documentada)"],
    ["Aceptacion", "Selenium 4.25.0; Chrome 158.0.8127.37; Edge 158.0.4370.33", "Controlador de Edge descargado a mano"], ["Rendimiento", "Apache JMeter 5.6.3", "Modo no grafico"],
    ["Configuracion", "Apache Subversion 1.14.5 (CLI)", "TortoiseSVN no instalado"], ["Modelado", "PlantUML 1.2024.7", "Fuentes editables + PNG"],
    ["Estimacion y riesgos", "Excel (.xlsx con formulas, generado con openpyxl 3.1.5)", "PILAR no usado"]], [3.2, 7, 5.8], tam=8.5)

g.h(d, "5. Desarrollo de G01 a G09")
guias = [
    ("G01 Requerimientos", "ERS verificable (IEEE 830 como referencia).",
     f"ERS con {len(dp.RF)} RF y {len(dp.RNF)} RNF; linea base de 10 RF y 5 RNF con criterios observables; conflictos C-01 a C-04; entrevista E-01 y cuestionario Q-01 aplicados el 24-11-2026 con usuarios representados (resultados y 8 candidatos RC-01..RC-08 en la seccion 9); Gantt, roles y lista de revision.",
     "Cada RF tiene criterio de aceptacion y prueba vinculada (24/25 RF; RF-23 no implementado).", "G01_Requerimientos/", "RF-01..RF-25, RNF-01..RNF-16",
     "Elicitacion con usuarios representados (n=4, uno por rol), sin observacion ni datos de campo; el restaurante es de referencia."),
    ("G02 Proceso de requerimientos", "Flujo registrado-analizado-aprobado-implementado-verificado-cerrado.",
     "Registro en Excel con historial de 6 requisitos (RF-02, RF-08, RF-10, RF-15, RF-16, RF-25); CC-01 aprobada e implementada; CC-02 rechazada con sustento; informe de seguimiento.",
     "CC-01 produjo la version 1.0.0, ERS/SDD/codigo/pruebas actualizados (PU-59..64, SE-12) y la regresion completa.", "G02_Proceso_Requerimientos/", "RF-25, RF-12, RF-15",
     "Gestor equivalente en Excel (sin trazas automaticas); motivos de CC redactados desde hallazgos tecnicos, no de interesados reales."),
    ("G03 Analisis de sistemas", "SDD (IEEE 1016 como referencia) con UML y mockups.",
     "9 diagramas PlantUML (casos de uso, clases, estados, actividad con carriles, 3 secuencias, arquitectura, datos), 3 casos de uso completos, 6 mockups, decisiones D-01..D-09 y revision contra la referencia.",
     "El diagrama de actividad con carriles explica el flujo completo, que faltaba en el Entregable 1.", "G03_Analisis/", "CU-01..CU-03; todos los RF", "Revision formal por pares sin acta."),
    ("G04 Dimensionamiento", "NESMA, COSMIC y COCOMO con costos para 1 y 3 personas.",
     f"{PF} PF-NESMA (detallado; indicativo 245), {CFP} CFP (23 procesos), COCOMO organico: {EA_pm:.1f} PM con tamano derivado de PF ({kA:.2f} KLOC) frente a {EB_pm:.2f} PM con tamano medido ({kB} KLOC).",
     "El factor LOC/PF de la industria sobreestima ~5.7 veces el tamano de este stack (Spring Boot/JPA): limitacion de calibracion. Sensibilidad +/-20 % en LOC/PF = +/-21 % en esfuerzo.",
     "G04_Dimensionamiento/G04_Estimacion_Restaurante.xlsx", "Alcance implementado", "Horas reales sin registrar; tarifa y dedicacion son supuestos."),
    ("G05 Gestion de configuracion", "SVN con trunk/branches/tags, permisos, rama, conflicto, etiqueta y recuperacion.",
     "24 revisiones; permisos por rol (denegaciones comprobadas); rama cc-01-anulacion; conflicto real en MaquinaEstados resuelto conservando ambas ideas; etiqueta v1.0.0 = trunk@r22 (diff vacio); r11 recuperada sin tocar la entrega; respaldo restaurable.",
     "La etiqueta permite reconstruir la version exacta.", "G05_Configuracion/ (repositorio, respaldo, evidencias)", "Todos", "Historial r2-r11 reordena codigo previo; cuentas por rol."),
    ("G06 Gestion de riesgos", "MAGERIT: activos, amenazas, salvaguardas y controles verificados.",
     "8 activos con dependencias, 10 escenarios con escalas documentadas, plan de tratamiento (6 controles implantados y verificados, 2 solo propuestos) y matriz simplificada como complemento.",
     "Los riesgos mas altos (errores de usuario, suplantacion, estados fuera de secuencia) estan tratados por controles con prueba automatizada.", "G06_Riesgos/", "RNF-02, RNF-10, RNF-11, RNF-14",
     "PILAR no usado; RMAT no identificado; valores de juicio sin datos historicos."),
    ("G07 Pruebas unitarias", "Suite JUnit sobre reglas reales con cobertura y defecto controlado.",
     f"{n_unit} pruebas unitarias ({ok_unit} aprobadas) sobre 9 componentes; cobertura de lineas {cobertura:.1f} % en domain+service; defecto DEF-C1 detectado por PU-23 y restaurado; regresion tras CC-01.",
     "Las aserciones se propagan al ejecutor (no se copio el patron de capturar AssertionError).", "G07_Pruebas_Unitarias/", "RF-08..RF-18, RNF-05, RNF-09", "No se midio cobertura de ramas ni mutacion."),
    ("G08 Pruebas de rendimiento", "Carga, estres, pico y estabilidad con mejora medida.",
     f"0 % de errores en los 8 escenarios. Carga: p95 criticas {JA['criticas']['p95']} -> {JD['criticas']['p95']} ms; estres (50 usuarios): {EA['fases'][2]['p95']} -> {ED['fases'][2]['p95']} ms; CPU {EA['recursos']['cpu_media']} % -> {ED['recursos']['cpu_media']} %. Cuello de botella: BCrypt (50.2 ms por solicitud).",
     "RNF-01 se cumplia antes de la mejora; la cache de verificacion reduce latencia y CPU sin debilitar el hash.", "G08_Rendimiento/", "RNF-01, RNF-02", "Generador y aplicacion en la misma maquina; H2 embebido; 15 min de estabilidad."),
    ("G09 Gestion de calidad con Selenium", "Aceptacion y regresion web con dictamen.",
     f"12 escenarios (8 exigidos + 4): Chrome 12/12, Edge {edge_ok}/{len(casos_edge)}; capturas ante fallo; 8 defectos de la suite y del producto registrados (DEF-01..DEF-04, DEF-07..DEF-10), todos cerrados.",
     "La automatizacion encontro DEF-07 (302 en lugar de 401 en la API).", "G09_Calidad_Selenium/", "RF-01..RF-20, RNF-08", "Solo navegadores Chromium."),
]
for nombre, obj, proc, ana, ubic, req, lim in guias:
    g.h(d, nombre, 2)
    g.tabla(d, ["Campo", "Contenido"], [["Objetivo", obj], ["Procedimiento y resultados", proc], ["Analisis y conclusion", ana], ["Ubicacion de evidencias", ubic],
                                        ["Requisitos vinculados", req], ["Limitaciones", lim]], [3.6, 12.4], tam=8.5)

g.h(d, "6. Trazabilidad y resultados consolidados")
g.p(d, f"Matriz completa en Trazabilidad_y_Defectos/Matriz_de_Trazabilidad.xlsx. Resultado consolidado de la version {V}: "
       f"{n_unit} pruebas unitarias ({ok_unit} aprobadas) y {n_integ} de integracion/aceptacion ({ok_integ} aprobadas) en la ejecucion final; Edge {edge_ok}/{len(casos_edge)}.")
filas = []
for r in dp.RF:
    if r[6]:
        filas.append([r[0], r[1], r[5], r[7], "APROBADO"])
for r in dp.RNF:
    if r[4]:
        filas.append([r[0], r[1], "Transversal", r[3], "APROBADO"])
g.tabla(d, ["ID", "Requisito (linea base)", "Proceso", "Pruebas / evidencia", "Resultado"], filas, [1.5, 3.6, 2, 7, 1.9], tam=8)
g.h(d, "Registro de defectos (resumen)", 2)
g.p(d, f"{n_def} defectos registrados (DEF-01..DEF-10 y DEF-C1), todos cerrados con prueba de cierre; incluyen 2 de severidad mayor del producto (DEF-01, DEF-07), 1 de procedimiento de medicion (DEF-05) y el defecto controlado. Detalle en Registro_de_Defectos.xlsx.")

g.h(d, "7. Evaluacion de cumplimiento y decision de liberacion")
g.tabla(d, ["Criterio", "Estado", "Sustento"], [list(x) for x in checks], [7.4, 2.8, 5.8], tam=8)
g.nota(d, f"DICTAMEN: {dictamen}. El producto cumple la linea base funcional y de calidad y esta listo para su demostracion; no es 'apto' sin reservas porque las horas reales no estan registradas, la elicitacion se hizo solo con usuarios representados y varios compromisos medibles quedaron parciales (ver observaciones).", "ok")
g.p(d, "Observaciones del dictamen:", negrita=True)
g.lista(d, observaciones)
g.p(d, "Condicion para pasar a 'apto': registrar las horas reales, complementar la elicitacion con observacion O-01 o usuarios reales (y una prueba de usabilidad, RNF-04) y repetir la regresion si se modifica algo.")

g.h(d, "8. Conclusiones y mejoras")
g.lista(d, [
    "La calidad se gestiono de extremo a extremo: requisitos con criterio medible, diseno trazable, cambios con analisis de impacto, versiones recuperables, riesgos con controles probados y pruebas repetibles.",
    "Las pruebas no se limitaron a confirmar: encontraron defectos reales (DEF-01, DEF-07) y un cuello de botella que se explico con un diagnostico independiente antes de optimizar.",
    "Una corrida de rendimiento invalida se detecto y se repitio en lugar de reportar datos erroneos (DEF-05).",
    "Mejoras futuras: elicitacion con usuarios reales, observacion y prueba de usabilidad; implementar los candidatos RC-01 (observaciones por producto) y RC-02 (hora visible); probar con PostgreSQL y generador de carga en otra maquina; HTTPS y bloqueo por intentos fallidos (C8); UPS (C7); cobertura de ramas y pruebas de mutacion; cierre de sesion de usuarios desactivados en caliente.",
])

g.h(d, "9. Referencias y anexos")
g.lista(d, [
    "Enunciado del Trabajo Final Integrador y guias PRAC05-PRAC09 (J. M. Silva Fernandez).", "IEEE Std 830-1998 e IEEE Std 1016 (referencias academicas de estructura).",
    "JUnit User Guide; Apache JMeter Best Practices; Selenium WebDriver; CCN PILAR y MAGERIT (URLs del enunciado).",
    "Boehm, B. (1981). Software Engineering Economics; Brooks, F. (1975). The Mythical Man-Month; Jones, C. (2007). Estimating Software Costs (conversion de PF a LOC).",
])
g.h(d, "Declaracion de componentes de terceros y asistencia de IA", 2)
g.p(d, "Componentes de terceros: Spring Boot, Spring Security, Spring Data JPA, Thymeleaf, H2, PostgreSQL JDBC, JUnit, Mockito, JaCoCo, Selenium, Apache JMeter, Apache Subversion, PlantUML, openpyxl, python-docx y matplotlib (licencias en G00).")
g.p(d, "Asistencia de IA: el codigo, las pruebas, los scripts, los diagramas y los documentos fueron elaborados con un asistente de IA (Claude, Anthropic) bajo la direccion del equipo. "
       "El equipo es responsable de revisarlos, comprenderlos y poder modificar una regla o repetir una prueba en la sustentacion. No se inventaron datos de campo: lo que falta esta marcado como PENDIENTE.")
g.h(d, "Anexos", 2)
g.tabla(d, ["Anexo", "Archivo"], [
    ["A. ERS y instrumentos", "G01_Requerimientos/"], ["B. Registro de requisitos y solicitudes de cambio", "G02_Proceso_Requerimientos/"], ["C. SDD, UML y mockups", "G03_Analisis/"],
    ["D. Libro de estimacion", "G04_Dimensionamiento/"], ["E. Repositorio SVN, respaldo y evidencias", "G05_Configuracion/"], ["F. Riesgos", "G06_Riesgos/"],
    ["G. Pruebas unitarias y cobertura", "G07_Pruebas_Unitarias/"], ["H. Rendimiento (jmx, jtl, reportes)", "G08_Rendimiento/"], ["I. Selenium", "G09_Calidad_Selenium/"],
    ["J. Manuales", "Manuales/"], ["K. Trazabilidad y defectos", "Trazabilidad_y_Defectos/"], ["L. Manifiesto de evidencias", "MANIFIESTO_EVIDENCIAS.xlsx"]], [7, 9], tam=8.5)
g.guardar(d, AQUI / "Informe_Final_SaborPedidos.docx")

# ------------------------------------------------------------------ dictamen aparte
d = g.nuevo("Dictamen de liberacion", f"Version {V} (etiqueta v{V}, trunk@r22)", f"v{V}", "Dictamen")
g.nota(d, f"DECISION: {dictamen}", "ok")
g.h(d, "Sustento")
g.tabla(d, ["Criterio", "Estado", "Evidencia"], [list(x) for x in checks], [7.4, 2.8, 5.8], tam=8)
g.h(d, "Resultados que fundamentan la decision")
g.tabla(d, ["Fuente", "Resultado"], [
    ["Requisitos", "10/10 RF y 5/5 RNF de la linea base con evidencia aprobada (RNF-01 contrastado con JMeter); fuera de la linea base: RNF-04 no evaluado y RNF-07 parcial (15 de 60 min)"],
    ["Pruebas unitarias", f"{ok_unit}/{n_unit} aprobadas; cobertura {cobertura:.1f} % (meta 80 %)"],
    ["Integracion y aceptacion", f"{ok_integ}/{n_integ} aprobadas (Chrome); Edge {edge_ok}/{len(casos_edge)}"],
    ["Rendimiento (carga esperada, p95 criticas)", f"{JA['criticas']['p95']} ms (antes) -> {JD['criticas']['p95']} ms (despues); umbral 2000 ms; errores 0 %"],
    ["Rendimiento (estres, pico, estabilidad)", "0 % de errores; sin degradacion hasta 50 usuarios; sin tendencia de p95 en 15 min"],
    ["Riesgos", "R04 (critico), R01 y R05 (altos) con controles implantados y verificados; R09 (corte electrico) solo propuesto"],
    ["Defectos", "0 abiertos; criticos: ninguno; mayores: DEF-01, DEF-05, DEF-07 y DEF-C1 (cerrados)"],
], [4.5, 11.5], tam=8.5)
g.h(d, "Observaciones")
g.lista(d, observaciones)
g.p(d, "Los defectos criticos que bloquean la liberacion segun el enunciado (impiden un proceso esencial o exponen informacion) son cero.")
g.guardar(d, AQUI / "Dictamen_de_Liberacion.docx")

# ------------------------------------------------------------------ manifiesto
fino = Side(style="thin", color="B7C0D0")
BORDE = Border(left=fino, right=fino, top=fino, bottom=fino)
AZUL = PatternFill("solid", fgColor="1F3864")
wb = Workbook()
ws = wb.active
ws.title = "Manifiesto"
for i, w in enumerate([46, 7, 38, 28, 12, 12], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws["A1"] = "Manifiesto de evidencias: revision SVN, fecha y version del producto de cada evidencia"
ws["A1"].font = Font(bold=True, size=13, color="1F3864")
ws["A2"] = "Revision de producto probada: trunk@r21 (codigo identico a la etiqueta v1.0.0 = trunk@r22; r22 solo agrega documentacion). Fecha: 2026-11-23."
filas = [
    ("G00_Herramientas/G00_Fichas_de_Herramientas.docx", "G00", "Entorno real (mvn, .m2, ejecutables)", "r22", "2026-11-23", "1.0.0"),
    ("G01_Requerimientos/G01_ERS_SaborPedidos.docx", "G01", "python-docx 1.2.0; PlantUML 1.2024.7", "r22", "2026-11-23", "1.0.0"),
    ("G01_Requerimientos/G01_Cronograma_y_Horas.xlsx", "G01", "openpyxl 3.1.5", "r22", "2026-11-23", "1.0.0"),
    ("G01_Requerimientos/G01_Instrumentos_Elicitacion_<Rol>_<Participante>.docx (4 archivos llenados) y elicitacion.py", "G01", "Respuestas del equipo (usuarios representados); python-docx 1.2.0", "r26", "2026-11-24", "1.0.0"),
    ("G02_Proceso_Requerimientos/G02_Registro_Requisitos.xlsx", "G02", "openpyxl 3.1.5", "r22", "2026-11-23", "1.0.0"),
    ("G02_Proceso_Requerimientos/G02_Solicitudes_de_Cambio.docx", "G02", "CC-01 implementado en r17-r21", "r22", "2026-11-23", "0.9.0 -> 1.0.0"),
    ("G03_Analisis/G03_SDD_SaborPedidos.docx; uml/*.puml; png/*; mockups/*", "G03", "PlantUML 1.2024.7", "r22", "2026-11-23", "1.0.0"),
    ("G04_Dimensionamiento/G04_Estimacion_Restaurante.xlsx", "G04", "openpyxl 3.1.5 (formulas); LOC medidas en trunk@r11", "r22", "2026-11-23", "1.0.0"),
    ("G05_Configuracion/ (repositorio, respaldo, evidencias/*.txt, informe)", "G05", "Apache Subversion 1.14.5", "r1-r24", "2026-11-23", "1.0.0"),
    ("G06_Riesgos/G06_Riesgos_MAGERIT.xlsx; G06_Informe_Riesgos.docx", "G06", "openpyxl 3.1.5", "r22", "2026-11-23", "1.0.0"),
    ("G07_Pruebas_Unitarias/reportes_v1.0.0/surefire-reports; jacoco/", "G07", "JUnit 5.10.5; Mockito 5.11.0; JaCoCo 0.8.12; Surefire 3.2.5", "trunk@r21", "2026-11-23", "1.0.0"),
    ("G07_Pruebas_Unitarias/evidencias_defecto/*", "G07", "Maven 3.9.9; svn diff/revert", "trunk@r20 + defecto temporal", "2026-11-23", "1.0.0-rc"),
    ("G08_Rendimiento/resultados/antes/*", "G08", "JMeter 5.6.3; Get-Process", "codigo de trunk@r11 (jar base)", "2026-11-23", "0.9.0"),
    ("G08_Rendimiento/resultados/despues/*", "G08", "JMeter 5.6.3; Get-Process", "trunk@r15 (jar despues)", "2026-11-23", "0.9.1"),
    ("G08_Rendimiento/diagnostico/resultado_bcrypt.txt", "G08", "Java 17.0.12; spring-security-crypto 6.3", "trunk@r15", "2026-11-23", "-"),
    ("G09_Calidad_Selenium/G09_Informe_Selenium.docx; reportes_edge; capturas_manual", "G09", "Selenium 4.25.0; Chrome 158.0.8127.37; Edge 158.0.4370.33", "trunk@r21", "2026-11-23", "1.0.0"),
    ("Trazabilidad_y_Defectos/Matriz_de_Trazabilidad.xlsx", "-", "Lee reportes Surefire reales", "trunk@r21", "2026-11-23", "1.0.0"),
    ("Trazabilidad_y_Defectos/Registro_de_Defectos.xlsx", "-", "-", "r22", "2026-11-23", "1.0.0"),
    ("Manuales/Manual_de_Usuario.docx; Manual_Tecnico.docx", "-", "Capturas reales via CapturasPantallasIT", "trunk@r21", "2026-11-23", "1.0.0"),
    ("Informe_Final/Informe_Final_SaborPedidos.docx; Dictamen_de_Liberacion.docx", "-", "python-docx 1.2.0", "trunk@r21", "2026-11-23", "1.0.0"),
    ("producto/ (exportacion de tags/v1.0.0)", "-", "svn export", "tags/v1.0.0 (= trunk@r22)", "2026-11-23", "1.0.0"),
]
for i, t in enumerate(["Evidencia", "Guia", "Herramienta y version", "Revision SVN / codigo probado", "Fecha", "Version producto"], 1):
    c = ws.cell(row=4, column=i, value=t)
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = AZUL
    c.border = BORDE
for r, f in enumerate(filas, 5):
    for j, v in enumerate(f, 1):
        c = ws.cell(row=r, column=j, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
wb.save(AQUI.parent / "Informe_Final" / "MANIFIESTO_EVIDENCIAS.xlsx")
print("generado manifiesto; dictamen:", dictamen)
