"""G06: analisis de riesgos MAGERIT (libro Excel con formulas) e informe Word.
Herramienta: PILAR es la ruta de referencia pero NO se pudo usar (licencia/instalacion restringida: requiere solicitud al CCN);
se usa un libro Excel que replica el calculo MAGERIT (valor x degradacion x frecuencia) como ALTERNATIVA que el docente debe validar.
"""
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402

AQUI = Path(__file__).parent
AZUL = PatternFill("solid", fgColor="1F3864")
AMAR = PatternFill("solid", fgColor="FFF2CC")
VERDE = PatternFill("solid", fgColor="E2F0D9")
RJ = PatternFill("solid", fgColor="F8CBAD")
fino = Side(style="thin", color="B7C0D0")
BORDE = Border(left=fino, right=fino, top=fino, bottom=fino)

# ------------------------------------------------------------------ datos
# id, activo, tipo MAGERIT, descripcion, depende de, D, I, C, A, T (valor 0-10)
ACTIVOS = [
    ("A1", "Base de datos (H2 / PostgreSQL)", "[D] Datos / [SW] aplicacion", "Almacena usuarios, menu, mesas, pedidos y pagos", "A7", 8, 9, 6, 5, 6),
    ("A2", "Servidor de aplicacion (JVM Spring Boot)", "[S] Servicio / [SW]", "Ejecuta la logica de negocio y la seguridad", "A7", 8, 8, 5, 7, 6),
    ("A3", "Credenciales y cuentas de usuario", "[D] Datos de credenciales", "Usuarios, roles y hashes BCrypt", "A1", 6, 9, 8, 9, 7),
    ("A4", "Registros de pedidos", "[D] Datos", "Cabecera, detalles, historial de estados", "A1", 7, 8, 4, 5, 8),
    ("A5", "Registros de pagos", "[D] Datos", "Pagos, cierres y reportes de ventas", "A1", 7, 10, 7, 7, 9),
    ("A6", "Copias de seguridad (archivos de BD)", "[D] Copias de respaldo", "Respaldo del archivo de base de datos", "A1", 7, 8, 7, 4, 4),
    ("A7", "Equipo y red local del restaurante", "[HW] / [COM]", "PC servidor, puestos y red local", "-", 8, 5, 4, 3, 3),
    ("A8", "Codigo fuente y repositorio SVN", "[SW] Desarrollo", "Fuente, pruebas y documentacion versionados", "-", 5, 9, 5, 7, 8),
]
# id, activo, amenaza (codigo MAGERIT), dimension, frecuencia anual, degradacion %, descripcion del escenario
ESCENARIOS = [
    ("R01", "A3", "[A.5] Suplantacion de la identidad del usuario", "A", 10, 0.6, "Alguien usa credenciales de otro (claves debiles de demostracion) y opera como mesero, cajero o administrador."),
    ("R02", "A5", "[A.15] Modificacion deliberada de la informacion", "I", 1, 0.7, "Un usuario sin permiso altera montos, precios o cierra pedidos sin cobrar."),
    ("R03", "A5", "[A.11] Acceso no autorizado", "C", 1, 0.5, "Un rol no administrador consulta reportes de ventas y auditoria."),
    ("R04", "A4", "[E.1] Errores de los usuarios", "I", 100, 0.2, "Doble clic o reenvio por red duplica pedidos; datos invalidos dejan pedidos parciales."),
    ("R05", "A4", "[E.15] Alteracion accidental de la informacion", "I", 10, 0.5, "Dos pedidos abiertos en la misma mesa por concurrencia; estados fuera de secuencia."),
    ("R06", "A1", "[I.5] Averia / perdida de datos (corrupcion del archivo)", "D", 1, 0.8, "Falla de disco o corrupcion del archivo de BD: se pierden pedidos y pagos."),
    ("R07", "A6", "[E.15] Corrupcion o perdida de las copias de seguridad", "D", 1, 0.6, "El respaldo existe pero no se puede restaurar o esta desactualizado."),
    ("R08", "A2", "[A.24] Denegacion de servicio / agotamiento de recursos", "D", 1, 0.7, "Carga superior a la esperada degrada o tumba el servidor durante el servicio."),
    ("R09", "A7", "[N.*/I.6] Corte electrico o falla de red/equipo", "D", 1, 0.8, "El local pierde acceso al sistema durante el servicio."),
    ("R10", "A8", "[A.22] Manipulacion de programas / perdida de version", "I", 0.1, 0.8, "Se entrega codigo distinto del probado o se pierde una version estable."),
]
# id, riesgos, salvaguarda, tipo, responsable, fecha, esfuerzo_h, indicador, estado, eficacia, evidencia
TRATAMIENTOS = [
    ("C1", "R01, R02, R03", "Autorizacion por roles en el servidor + hash BCrypt + usuarios desactivables", "Preventivo", "Desarrollador", "2026-11-23", 6,
     "100 % de accesos sin permiso rechazados (RNF-02); 0 contrasenas en texto plano", "IMPLANTADO Y VERIFICADO", 0.8,
     "SeguridadApiIT SG-01..SG-06 (17+ casos de acceso), SE-03, PU-13, PU-39"),
    ("C2", "R06, R07", "Respaldo y restauracion de la base de datos con verificacion", "Correctivo", "Responsable de configuracion", "2026-11-23", 4,
     "100 % de registros del respaldo recuperados (RNF-11)", "IMPLANTADO Y VERIFICADO", 0.7, "RespaldoPersistenciaIT RP-02 (+ RP-01 persistencia)"),
    ("C3", "R04", "Validacion de entradas en servidor + clave de operacion idempotente + transaccion atomica", "Preventivo", "Desarrollador", "2026-11-23", 5,
     "0 pedidos parciales o duplicados en el catalogo de pruebas", "IMPLANTADO Y VERIFICADO", 0.8, "PU-18..PU-22, PU-28..PU-32, SE-05, SG-05"),
    ("C4", "R05", "Bloqueo pesimista de la mesa + prueba concurrente", "Preventivo", "Desarrollador", "2026-11-23", 3,
     "20 intentos simultaneos -> 1 pedido abierto (RNF-10)", "IMPLANTADO Y VERIFICADO", 0.9, "ConcurrenciaIT CO-01"),
    ("C5", "R08", "Cache de verificacion BCrypt (reduce CPU por solicitud) + pruebas de carga", "Preventivo", "Evaluador de calidad", "2026-11-23", 5,
     "p95 <= 2 s y errores <= 1 % con la carga esperada (RNF-01)", "IMPLANTADO (ver resultados G08)", 0.3, "G08 antes/despues; PU-53..PU-58"),
    ("C6", "R10", "Control de versiones SVN con etiqueta v1.0.0 y respaldo portable del repositorio", "Preventivo", "Responsable de configuracion", "2026-11-23", 4,
     "El codigo entregado coincide con la etiqueta (diff vacio)", "IMPLANTADO (ver G05)", 0.8, "G05 evidencias"),
    ("C7", "R09", "UPS y servidor de contingencia en el local", "Preventivo", "Propietario (fuera del alcance del producto)", "2027-01-31", 40,
     "Tiempo de recuperacion tras corte < 15 min", "PROPUESTO (no implantado)", 0.6, "Ninguna: no hay evidencia, no se declara reduccion"),
    ("C8", "R01", "Politica de claves fuertes, bloqueo tras intentos fallidos y TLS en red no confiable", "Preventivo", "Desarrollador", "2027-01-31", 12,
     "Bloqueo tras 5 intentos fallidos; HTTPS activo", "PROPUESTO (no implantado)", 0.5, "Ninguna: no hay evidencia, no se declara reduccion"),
]


def estilo(c, cab=False, entrada=False):
    c.border = BORDE
    c.alignment = Alignment(wrap_text=True, vertical="top")
    if cab:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = AZUL
    elif entrada:
        c.fill = AMAR


def hoja(wb, nombre, anchos, titulo, sub=None):
    ws = wb.create_sheet(nombre)
    for i, a in enumerate(anchos, 1):
        ws.column_dimensions[get_column_letter(i)].width = a
    ws["A1"] = titulo
    ws["A1"].font = Font(bold=True, size=13, color="1F3864")
    if sub:
        ws["A2"] = sub
        ws["A2"].font = Font(italic=True, color="555555")
    return ws


def cabecera(ws, fila, textos):
    for i, t in enumerate(textos, 1):
        estilo(ws.cell(row=fila, column=i, value=t), cab=True)


wb = Workbook()
ws = wb.active
ws.title = "Escalas"
for i, a in enumerate([34, 16, 70], 1):
    ws.column_dimensions[get_column_letter(i)].width = a
ws["A1"] = "Escalas documentadas (adaptadas de MAGERIT v3, libro I)"
ws["A1"].font = Font(bold=True, size=13, color="1F3864")
cabecera(ws, 3, ["Magnitud", "Valor", "Significado"])
escalas = [
    ("Valor del activo (por dimension)", "0 - 10", "0 = irrelevante, 3 = bajo, 5 = medio, 7 = alto, 10 = critico. Dimensiones: D disponibilidad, I integridad, C confidencialidad, A autenticidad, T trazabilidad."),
    ("Frecuencia (eventos por ano)", "100", "Muy frecuente: a diario"),
    ("", "10", "Frecuente: mensualmente"),
    ("", "1", "Normal: una vez al ano"),
    ("", "0.1", "Poco frecuente: cada varios anos"),
    ("Degradacion", "0 - 1", "Fraccion del valor que se pierde si la amenaza se materializa (1 = perdida total)."),
    ("Impacto", "valor x degradacion", "Escala 0-10. Se toma el valor del activo en la dimension afectada por la amenaza."),
    ("Riesgo", "impacto x frecuencia", "Riesgo anualizado (0-1000)."),
    ("Nivel de riesgo", "< 1", "Despreciable"),
    ("", "1 a < 10", "Bajo"),
    ("", "10 a < 40", "Medio"),
    ("", "40 a < 100", "Alto"),
    ("", ">= 100", "Critico"),
]
for i, f in enumerate(escalas, 4):
    for j, v in enumerate(f, 1):
        estilo(ws.cell(row=i, column=j, value=v))
ws["A19"] = ("Informacion usada: NO se dispone de estadisticas reales de incidentes del restaurante. Los valores y frecuencias son JUICIO DEL EQUIPO "
             "basado en el Entregable 1 (riesgos iniciales), el escenario de referencia y la experiencia con el producto. Deben contrastarse con el propietario.")
ws["A19"].alignment = Alignment(wrap_text=True)
ws.merge_cells("A19:C19")
ws.row_dimensions[19].height = 45

# ---- Activos
ws = hoja(wb, "Activos", [6, 36, 24, 40, 12, 6, 6, 6, 6, 6], "Inventario de activos y valoracion por dimension (0-10)", "Celdas amarillas editables. Dependencia: el activo depende de otro (si el otro falla, este se ve afectado).")
cabecera(ws, 4, ["ID", "Activo", "Tipo (MAGERIT)", "Descripcion", "Depende de", "D", "I", "C", "A", "T"])
for i, a in enumerate(ACTIVOS, 5):
    for j, v in enumerate(a, 1):
        estilo(ws.cell(row=i, column=j, value=v), entrada=(j >= 6))
ws["A15"] = "Cadena de dependencias: A3, A4, A5, A6 -> A1 (base de datos) -> A7 (equipo y red); A2 -> A7. Un fallo de A7 afecta en cascada a A1, A2 y todos los datos."

# ---- Escenarios
ws = hoja(wb, "Escenarios", [6, 8, 34, 40, 6, 10, 10, 10, 10, 12, 60], "Escenarios activo-amenaza y calculo del riesgo (MAGERIT)", "Impacto = valor del activo en la dimension x degradacion; Riesgo = impacto x frecuencia.")
cabecera(ws, 4, ["ID", "Activo", "Nombre del activo", "Amenaza (catalogo MAGERIT)", "Dim.", "Valor (0-10)", "Frecuencia/ano", "Degradacion", "Impacto", "RIESGO", "Escenario"])
col_dim = {"D": "F", "I": "G", "C": "H", "A": "I", "T": "J"}
for i, e in enumerate(ESCENARIOS, 5):
    rid, act, amen, dim, frec, deg, desc = e
    fila_act = 5 + [a[0] for a in ACTIVOS].index(act)
    vals = [rid, act, f"=VLOOKUP(B{i},Activos!$A$5:$B$12,2,FALSE)", amen, dim,
            f"=INDEX(Activos!$F${fila_act}:$J${fila_act},MATCH(E{i},{{\"D\",\"I\",\"C\",\"A\",\"T\"}},0))", frec, deg, f"=F{i}*H{i}", f"=I{i}*G{i}", desc]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=i, column=j, value=v)
        estilo(c, entrada=(j in (7, 8)))
    ws.cell(row=i, column=9).number_format = "0.0"
    ws.cell(row=i, column=10).number_format = "0.0"
ult = 4 + len(ESCENARIOS)
ws.cell(row=ult + 2, column=3, value="Nivel segun escala:").font = Font(bold=True)
ws.cell(row=ult + 3, column=3, value="Escenarios CRITICOS (>=100)")
ws.cell(row=ult + 3, column=10, value=f'=COUNTIF(J5:J{ult},">=100")')
ws.cell(row=ult + 4, column=3, value="Escenarios ALTOS (40 a <100)")
ws.cell(row=ult + 4, column=10, value=f'=COUNTIFS(J5:J{ult},">=40",J5:J{ult},"<100")')
ws.cell(row=ult + 5, column=3, value="Escenarios MEDIOS (10 a <40)")
ws.cell(row=ult + 5, column=10, value=f'=COUNTIFS(J5:J{ult},">=10",J5:J{ult},"<40")')
ws.cell(row=ult + 6, column=3, value="Escenarios BAJOS o despreciables (<10)")
ws.cell(row=ult + 6, column=10, value=f'=COUNTIF(J5:J{ult},"<10")')

# ---- Priorizacion y tratamiento
ws = hoja(wb, "Tratamiento", [6, 12, 46, 12, 22, 12, 9, 40, 26, 10, 12, 12, 46], "Priorizacion de riesgos y plan de tratamiento",
          "Distingue controles IMPLANTADOS (con evidencia de prueba) de PROPUESTOS. El riesgo residual de un control PROPUESTO es solo una expectativa: no se declara reduccion.")
cabecera(ws, 4, ["Ctrl", "Riesgos", "Salvaguarda", "Tipo", "Responsable (rol)", "Fecha", "Esfuerzo (h)", "Indicador", "Estado", "Eficacia esperada", "Riesgo max. tratado", "Riesgo residual previsto", "Evidencia"])
for i, t in enumerate(TRATAMIENTOS, 5):
    ids = [x.strip() for x in t[1].split(",")]
    max_formula = "=MAX(" + ",".join(f"INDEX(Escenarios!$J$5:$J${ult},MATCH(\"{r}\",Escenarios!$A$5:$A${ult},0))" for r in ids) + ")"
    vals = [t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[9], max_formula, f"=K{i}*(1-J{i})", t[10]]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=i, column=j, value=v)
        estilo(c, entrada=(j in (6, 7, 10)))
    ws.cell(row=i, column=10).number_format = "0%"
    ws.cell(row=i, column=11).number_format = "0.0"
    ws.cell(row=i, column=12).number_format = "0.0"
    ws.cell(row=i, column=9).fill = VERDE if t[8].startswith("IMPLANTADO Y") else (AMAR if t[8].startswith("IMPLANTADO") else RJ)
fin = 4 + len(TRATAMIENTOS)
ws.cell(row=fin + 2, column=3, value="Esfuerzo total de controles implantados (h)")
ws.cell(row=fin + 2, column=7, value=f'=SUMIF(I5:I{fin},"IMPLANTADO*",G5:G{fin})')
ws.cell(row=fin + 3, column=3, value="Esfuerzo total de controles propuestos (h)")
ws.cell(row=fin + 3, column=7, value=f'=SUMIF(I5:I{fin},"PROPUESTO*",G5:G{fin})')

# ---- Matriz simplificada (complemento)
ws = hoja(wb, "Matriz_simplificada", [30, 14, 14, 14, 14], "COMPLEMENTO: matriz simplificada de probabilidad e impacto (NO es una implementacion completa de MAGERIT)",
          "Se obtiene reclasificando los escenarios de la hoja Escenarios: probabilidad = frecuencia anual; impacto = escala 0-10.")
cabecera(ws, 4, ["Escenario", "Probabilidad", "Impacto", "Celda", "Riesgo (hoja Escenarios)"])
for i, e in enumerate(ESCENARIOS, 5):
    r = i
    ws.cell(row=i, column=1, value=f'=Escenarios!A{r}&" - "&Escenarios!C{r}')
    ws.cell(row=i, column=2, value=f'=IF(Escenarios!G{r}>=100,"Muy alta",IF(Escenarios!G{r}>=10,"Alta",IF(Escenarios!G{r}>=1,"Media","Baja")))')
    ws.cell(row=i, column=3, value=f'=IF(Escenarios!I{r}>=7,"Alto",IF(Escenarios!I{r}>=4,"Medio","Bajo"))')
    ws.cell(row=i, column=4, value=f'=B{i}&" / "&C{i}')
    ws.cell(row=i, column=5, value=f"=Escenarios!J{r}")
    for j in range(1, 6):
        estilo(ws.cell(row=i, column=j))
    ws.cell(row=i, column=5).number_format = "0.0"
wb.save(AQUI / "G06_Riesgos_MAGERIT.xlsx")
print("generado", AQUI / "G06_Riesgos_MAGERIT.xlsx")


# ------------------------------------------------------------------ calculos en Python (para el informe y verificacion)
def nivel(r):
    return "Critico" if r >= 100 else "Alto" if r >= 40 else "Medio" if r >= 10 else "Bajo" if r >= 1 else "Despreciable"


calc = []
for rid, act, amen, dim, frec, deg, desc in ESCENARIOS:
    a = next(x for x in ACTIVOS if x[0] == act)
    valor = a[{"D": 5, "I": 6, "C": 7, "A": 8, "T": 9}[dim]]
    imp = valor * deg
    calc.append((rid, act, a[1], amen, dim, valor, frec, deg, imp, imp * frec, nivel(imp * frec), desc))
calc.sort(key=lambda x: -x[9])

# ------------------------------------------------------------------ informe
d = g.nuevo("Gestion de riesgos con MAGERIT", "Guia 6 - Analisis de activos, amenazas y salvaguardas", "v1.0.0", "G06")
g.h(d, "I. Objetivo")
g.p(d, "Aplicar MAGERIT al sistema de informacion que soporta SaborPedidos: identificar activos y dependencias, evaluar escenarios activo-amenaza con escalas documentadas, "
       "priorizar riesgos, definir salvaguardas y verificar con pruebas los controles que se implantaron en el producto.")
g.h(d, "II. Procedimiento realizado")
g.lista(d, [
    "Se identificaron 8 activos y sus dependencias (hoja Activos) y se valoro cada dimension D/I/C/A/T de 0 a 10.",
    "Se definieron 10 escenarios activo-amenaza con amenazas del catalogo MAGERIT (hoja Escenarios) y se calculo: impacto = valor x degradacion; riesgo = impacto x frecuencia anual.",
    "Se priorizaron los riesgos y se definio un plan de tratamiento (hoja Tratamiento) distinguiendo controles implantados de propuestos.",
    "Se implantaron y verificaron con pruebas automatizadas los controles C1 a C6 (ver evidencias).",
    "Se elaboro la matriz simplificada de probabilidad e impacto como COMPLEMENTO.",
])
g.nota(d, "Herramienta: PILAR (CCN) es la ruta de referencia para MAGERIT, pero NO se utilizo: su descarga y licencia requieren solicitud al CCN y no se obtuvo a tiempo. "
          "Se uso un libro Excel que reproduce el calculo MAGERIT (valor x degradacion x frecuencia) como alternativa. LA EQUIVALENCIA DEBE SER VALIDADA POR EL DOCENTE. "
          "Esta hoja de calculo NO es PILAR ni una implementacion completa de MAGERIT (no incluye, por ejemplo, el arbol de dependencias propagado ni la evaluacion de madurez de salvaguardas).", "pendiente")
g.h(d, "III. Resultados obtenidos")
g.h(d, "3.1 Inventario de activos", 2)
g.tabla(d, ["ID", "Activo", "Depende de", "D", "I", "C", "A", "T"], [[a[0], a[1], a[4], a[5], a[6], a[7], a[8], a[9]] for a in ACTIVOS], [1, 6.5, 2, 1, 1, 1, 1, 1], tam=8.5)
g.h(d, "3.2 Matriz de riesgos (ordenada de mayor a menor)", 2)
g.tabla(d, ["ID", "Activo", "Amenaza", "Dim.", "Valor", "Frec./ano", "Degr.", "Impacto", "Riesgo", "Nivel"],
        [[c[0], c[2], c[3], c[4], c[5], c[6], c[7], f"{c[8]:.1f}", f"{c[9]:.1f}", c[10]] for c in calc], [1, 3.2, 4.4, 0.9, 1, 1.2, 1, 1.2, 1.2, 1.5], tam=8)
g.h(d, "3.3 Plan de tratamiento", 2)
g.tabla(d, ["Ctrl", "Riesgos", "Salvaguarda", "Responsable", "Fecha", "Esf. (h)", "Indicador", "Estado"],
        [[t[0], t[1], t[2], t[4], t[5], t[6], t[7], t[8]] for t in TRATAMIENTOS], [1, 1.8, 4.6, 2.4, 1.6, 1, 3.6, 2.4], tam=8)
g.h(d, "3.4 Controles implantados y su verificacion", 2)
g.tabla(d, ["Control", "Prueba de funcionamiento", "Resultado"], [
    ["C1 Autorizacion por roles y hash", "SeguridadApiIT SG-01..SG-06: 17 casos de acceso sin permiso rechazados por HTTP directo; acceso rechazado no modifica datos; usuario desactivado no entra; BCrypt", "Ver informe de pruebas (G07/G09): aprobado"],
    ["C2 Respaldo y restauracion", "RespaldoPersistenciaIT RP-02: respaldo, cambios posteriores, restauracion; queda exactamente el estado del respaldo", "Aprobado"],
    ["C3 Validacion y atomicidad", "PU-18..PU-22, PU-28..PU-32 y SE-05: entradas invalidas no dejan pedidos parciales; clave repetida no duplica", "Aprobado"],
    ["C4 Concurrencia", "ConcurrenciaIT CO-01: 20 intentos simultaneos -> exactamente 1 pedido abierto", "Aprobado"],
    ["C5 Rendimiento", "G08: escenarios de carga, estres, pico y estabilidad antes/despues", "Ver informe G08"],
    ["C6 Configuracion", "G05: etiqueta v1.0.0, respaldo portable y recuperacion de revision anterior", "Ver informe G05"],
], [3.5, 9.5, 3], tam=8.5)
g.nota(d, "Una prueba exitosa demuestra que el control FUNCIONA; no demuestra por si sola cuanto baja el riesgo real. El riesgo residual de la hoja Tratamiento es una expectativa (eficacia supuesta). "
          "Los controles C7 y C8 estan solo PROPUESTOS: no se declara ninguna reduccion de riesgo por ellos.", "aviso")
g.h(d, "IV. Comparacion RMAT y PILAR (actividades de gestion de riesgos)")
g.nota(d, "LIMITACION: 'RMAT' no se identifica de manera inequivoca en la guia PRAC06 ni en la documentacion consultada para este trabajo (puede referirse a una hoja o herramienta no incluida en los archivos recibidos). "
          "No se invento su funcionamiento. La comparacion siguiente contrasta las actividades del proceso MAGERIT con PILAR segun su documentacion general (pilar.ccn-cert.cni.es) y con el libro Excel usado. Se solicita al docente indicar que es RMAT.", "pendiente")
g.tabla(d, ["Actividad MAGERIT", "PILAR (segun documentacion del CCN)", "Libro Excel usado en este trabajo", "RMAT"], [
    ["Identificar y valorar activos", "Si: activos, dependencias y valoracion por dimension", "Si (manual): hoja Activos", "No identificado"],
    ["Catalogo de amenazas", "Si: catalogo integrado de MAGERIT", "Parcial: se citan codigos del catalogo MAGERIT a mano", "No identificado"],
    ["Calcular impacto y riesgo", "Si: automatico, con propagacion por dependencias", "Si (formulas): sin propagacion por dependencias", "No identificado"],
    ["Salvaguardas y madurez", "Si: catalogo de salvaguardas y nivel de madurez", "Parcial: salvaguardas del producto con estado y evidencia", "No identificado"],
    ["Riesgo residual", "Si: acumulado y residual calculados", "Si (formula con eficacia supuesta)", "No identificado"],
    ["Informes", "Si: informes y graficas", "Parcial: tablas del libro y este documento", "No identificado"],
], [3.8, 4.6, 4.6, 3], tam=8.5)
g.h(d, "V. Analisis y conclusiones")
top = calc[:3]
g.lista(d, [
    f"Los escenarios de mayor riesgo calculado son {', '.join(c[0] + ' (' + format(c[9], '.1f') + ', ' + c[10] + ')' for c in top)}: dominan por la frecuencia supuesta (errores de usuario, estados fuera de secuencia) y por el alto valor de las credenciales; los riesgos de integridad de los pagos (R02) puntuan bajo solo porque se supone una frecuencia anual baja, supuesto a validar.",
    "Los controles que mas riesgo tratan (C1, C3, C4) estan dentro del producto y tienen pruebas automatizadas; por eso su estado es IMPLANTADO Y VERIFICADO.",
    "Los riesgos fisicos (corte electrico, falla del equipo) no se resuelven con software: C7 queda propuesto con responsable fuera del producto.",
    "Limitacion principal: valores y frecuencias son juicio del equipo, sin datos historicos; deben validarse con el propietario del restaurante.",
    "Limitacion de herramienta: no se uso PILAR; se requiere validacion docente de la alternativa.",
])
g.h(d, "Cuestionario (PRAC06)")
g.tabla(d, ["Pregunta", "Respuesta"], [
    ["a) Que atributos de riesgo se debe conocer?", "Activo afectado, amenaza, dimension de seguridad, valor del activo, frecuencia (probabilidad), degradacion, impacto, riesgo, salvaguardas existentes, riesgo residual, responsable y fecha."],
    ["b) Cual seria el protocolo para mitigar riesgos?", "Identificar y valorar activos -> identificar amenazas -> calcular impacto y riesgo -> priorizar -> elegir tratamiento (evitar, reducir, transferir, aceptar) -> implantar salvaguardas con responsable y plazo -> verificar con pruebas y indicadores -> medir el riesgo residual -> revisar periodicamente."],
    ["c) Para que sirve MAGERIT y cuales son sus limitaciones?", "Sirve para analizar y gestionar riesgos de los sistemas de informacion de forma sistematica y comparable. Limitaciones: depende de valoraciones subjetivas sin datos historicos, exige esfuerzo de inventario, el calculo cuantitativo requiere datos validados, y su herramienta de referencia (PILAR) requiere licencia/solicitud."],
], [5, 11], tam=9)
g.guardar(d, AQUI / "G06_Informe_Riesgos.docx")

print("\nTop riesgos:")
for c in calc:
    print(c[0], c[3][:40], f"{c[9]:.1f}", c[10])
