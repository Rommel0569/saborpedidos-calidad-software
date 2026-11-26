"""Genera el libro editable de G04 (NESMA + COSMIC + COCOMO + costos + sensibilidad) con FORMULAS vivas.
Uso: python generar_libro.py   ->  G04_Estimacion_Restaurante.xlsx
Las celdas amarillas son datos de entrada que el equipo puede cambiar; todo lo demas se recalcula.
"""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

SALIDA = Path(__file__).with_name("G04_Estimacion_Restaurante.xlsx")
AZUL = PatternFill("solid", fgColor="1F3864")
GRIS = PatternFill("solid", fgColor="E7ECF5")
AMAR = PatternFill("solid", fgColor="FFF2CC")
VERDE = PatternFill("solid", fgColor="E2F0D9")
fino = Side(style="thin", color="B7C0D0")
BORDE = Border(left=fino, right=fino, top=fino, bottom=fino)

wb = Workbook()


def hoja(nombre, anchos):
    ws = wb.create_sheet(nombre)
    for i, a in enumerate(anchos, 1):
        ws.column_dimensions[get_column_letter(i)].width = a
    return ws


def titulo(ws, texto, sub=None):
    ws["A1"] = texto
    ws["A1"].font = Font(bold=True, size=14, color="1F3864")
    if sub:
        ws["A2"] = sub
        ws["A2"].font = Font(italic=True, color="555555")
        ws["A2"].alignment = Alignment(wrap_text=False)


def cabecera(ws, fila, textos):
    for i, t in enumerate(textos, 1):
        c = ws.cell(row=fila, column=i, value=t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = AZUL
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BORDE


def fila(ws, r, valores, entrada=None, fmt=None):
    for i, v in enumerate(valores, 1):
        c = ws.cell(row=r, column=i, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if entrada and i in entrada:
            c.fill = AMAR
        if fmt and i in fmt:
            c.number_format = fmt[i]


# ---------------------------------------------------------------- Parametros
ws = wb.active
ws.title = "Parametros"
for i, a in enumerate([46, 14, 16, 90], 1):
    ws.column_dimensions[get_column_letter(i)].width = a
titulo(ws, "G04 - Parametros y supuestos", "Celdas amarillas = entrada editable. Toda cifra tiene unidad y fuente.")
cabecera(ws, 4, ["Parametro", "Valor", "Unidad", "Fuente / justificacion"])
P = {}
parametros = [
    ("loc_pf", "Lineas de codigo por punto de funcion (Java)", 53, "LOC/PF",
     "Jones (2007), tablas de conversion (Java ~53 LOC/PF). Valor medio de la industria; NO calibrado con datos propios: se sensibiliza en +/-20 % (hoja Sensibilidad)."),
    ("a", "COCOMO basico organico: coeficiente a", 2.4, "-", "Boehm (1981), Software Engineering Economics. Modo organico: equipo pequeno, entorno conocido, requisitos estables."),
    ("b", "COCOMO basico organico: exponente b", 1.05, "-", "Boehm (1981)."),
    ("c", "COCOMO basico organico: coeficiente c (duracion)", 2.5, "-", "Boehm (1981)."),
    ("d", "COCOMO basico organico: exponente d (duracion)", 0.38, "-", "Boehm (1981)."),
    ("h_pm", "Horas por persona-mes (conversion de esfuerzo)", 152, "h/PM", "Convencion de COCOMO (152 horas productivas por persona-mes)."),
    ("h_mes", "Horas realmente dedicadas por persona al mes", 60, "h/mes",
     "SUPUESTO del equipo: ~15 h/semana (carga academica paralela). Confirmar con el registro de horas reales (hoja Horas_reales)."),
    ("tarifa", "Tarifa horaria referencial", 25, "S/ por hora",
     "SUPUESTO academico (no es cotizacion comercial). Cambiar segun el mercado local."),
    ("k", "Coeficiente de coordinacion por canal de comunicacion", 0.05, "fraccion/canal",
     "SUPUESTO basado en Brooks (1975): canales = n(n-1)/2; cada canal agrega esfuerzo de coordinacion. Con 3 personas: 3 canales -> +15 %."),
    ("var", "Variacion para analisis de sensibilidad", 0.20, "+/- fraccion", "Exigido por la guia: +/-20 % sobre un parametro relevante."),
    ("kloc_real", "KLOC reales del producto (Java main, sin comentarios ni lineas vacias)", 1.184, "KLOC",
     "MEDIDO el 23-11-2026 sobre src/main/java (34 archivos, 1 184 lineas no vacias ni de comentario). Incluye 392 lineas de plantillas HTML y 64 de CSS fuera de este conteo."),
]
for i, (clave, nombre, valor, unidad, fuente) in enumerate(parametros, 5):
    fila(ws, i, [nombre, valor, unidad, fuente], entrada={2})
    P[clave] = f"Parametros!$B${i}"
    ws.row_dimensions[i].height = 48

# ---------------------------------------------------------------- NESMA
ws = hoja("NESMA", [8, 34, 10, 10, 14, 10, 30])
titulo(ws, "NESMA - conteo de puntos de funcion DETALLADO (unidad: PF-NESMA)",
       "Frontera: la aplicacion web SaborPedidos v1.0.0 (sin sistemas externos). Alcance: requisitos RF implementados. Pesos NESMA: ILF 7/10/15, EI 3/4/6, EO 4/5/7, EQ 3/4/6.")
ws["A3"] = ("Reglas: cada tabla es un ILF; las operaciones de usuario que modifican datos son EI; las que presentan datos derivados son EO; "
            "las que solo consultan son EQ. La auditoria se cuenta como FTR cuando la transaccion la escribe. Matrices de complejidad RET/DET segun tabla NESMA/IFPUG (verificar con el manual vigente).")
ws["A3"].alignment = Alignment(wrap_text=True)
ws.merge_cells("A3:G3")
ws.row_dimensions[3].height = 48
cabecera(ws, 5, ["Tipo", "Componente", "RET / FTR", "DET", "Complejidad", "PF", "Requisito"])


def f_ilf(r):
    return (f'=IF(C{r}=1,IF(D{r}<=50,"Baja","Media"),IF(C{r}<=5,IF(D{r}<20,"Baja",IF(D{r}<=50,"Media","Alta")),'
            f'IF(D{r}<20,"Media","Alta")))')


def f_ei(r):
    return (f'=IF(C{r}<=1,IF(D{r}<=15,"Baja","Media"),IF(C{r}=2,IF(D{r}<=4,"Baja",IF(D{r}<=15,"Media","Alta")),'
            f'IF(D{r}<=4,"Media","Alta")))')


def f_eoq(r):
    return (f'=IF(C{r}<=1,IF(D{r}<=19,"Baja","Media"),IF(C{r}<=3,IF(D{r}<=5,"Baja",IF(D{r}<=19,"Media","Alta")),'
            f'IF(D{r}<=5,"Media","Alta")))')


PESOS = {"ILF": (7, 10, 15), "EI": (3, 4, 6), "EO": (4, 5, 7), "EQ": (3, 4, 6)}
FORM = {"ILF": f_ilf, "EI": f_ei, "EO": f_eoq, "EQ": f_eoq}
componentes = [
    ("ILF", "Usuarios", 1, 6, "RF-01, RF-03"),
    ("ILF", "Mesas", 1, 3, "RF-05, RF-06"),
    ("ILF", "Productos", 1, 5, "RF-04, RF-07"),
    ("ILF", "Pedidos (cabecera + detalle)", 2, 12, "RF-08, RF-10"),
    ("ILF", "Pagos", 1, 7, "RF-16"),
    ("ILF", "HistorialEstados", 1, 6, "RF-19"),
    ("ILF", "EventosAuditoria", 1, 7, "RF-24"),
    ("EI", "Iniciar sesion", 1, 3, "RF-01"),
    ("EI", "Cerrar sesion", 0, 1, "RF-20"),
    ("EI", "Registrar pedido", 5, 5, "RF-08, RF-09, RF-21"),
    ("EI", "Cambiar estado del pedido", 3, 2, "RF-12, RF-13, RF-14, RF-15"),
    ("EI", "Registrar cobro y cerrar", 5, 2, "RF-16, RF-17"),
    ("EI", "Crear producto", 2, 3, "RF-04"),
    ("EI", "Activar/desactivar producto", 2, 2, "RF-04"),
    ("EI", "Crear mesa", 2, 1, "RF-05"),
    ("EI", "Crear usuario", 2, 4, "RF-03"),
    ("EI", "Activar/desactivar usuario", 2, 2, "RF-03"),
    ("EO", "Reporte de ventas por fechas", 1, 3, "RF-18"),
    ("EO", "Exportar ventas a CSV", 1, 5, "RF-22"),
    ("EQ", "Consultar menu activo", 1, 5, "RF-07"),
    ("EQ", "Consultar menu completo (admin)", 1, 5, "RF-04"),
    ("EQ", "Consultar mesas", 1, 3, "RF-06"),
    ("EQ", "Buscar pedidos por estado/mesa", 2, 9, "RF-11"),
    ("EQ", "Detalle de pedido", 2, 12, "RF-11"),
    ("EQ", "Bandeja de cocina", 1, 8, "RF-12"),
    ("EQ", "Bandeja de caja", 1, 8, "RF-16"),
    ("EQ", "Bandeja del mesero", 2, 9, "RF-06, RF-14"),
    ("EQ", "Historial de un pedido", 1, 5, "RF-19"),
    ("EQ", "Consultar auditoria", 1, 6, "RF-24"),
    ("EQ", "Listar usuarios", 1, 5, "RF-03"),
]
r0 = 6
for i, (tipo, nombre, ret, det, req) in enumerate(componentes):
    r = r0 + i
    lo, me, hi = PESOS[tipo]
    fila(ws, r, [tipo, nombre, ret, det, FORM[tipo](r), f'=IF(E{r}="Baja",{lo},IF(E{r}="Media",{me},{hi}))', req], entrada={3, 4})
rN = r0 + len(componentes) - 1
rt = rN + 2
ws.cell(row=rt, column=2, value="TOTAL PF-NESMA (conteo detallado)").font = Font(bold=True)
ws.cell(row=rt, column=6, value=f"=SUM(F{r0}:F{rN})").font = Font(bold=True)
ws.cell(row=rt, column=6).fill = VERDE
NESMA_TOTAL = f"NESMA!$F${rt}"
ws.cell(row=rt + 1, column=2, value="Numero de ILF")
ws.cell(row=rt + 1, column=6, value=f'=COUNTIF(A{r0}:A{rN},"ILF")')
ws.cell(row=rt + 2, column=2, value="Numero de EIF")
ws.cell(row=rt + 2, column=6, value=0)
ws.cell(row=rt + 3, column=2, value="PF-NESMA INDICATIVO = 35 x ILF + 15 x EIF")
ws.cell(row=rt + 3, column=6, value=f"=35*F{rt + 1}+15*F{rt + 2}")
ws.cell(row=rt + 4, column=2, value="Diferencia detallado vs indicativo (%)")
ws.cell(row=rt + 4, column=6, value=f"=(F{rt}-F{rt + 3})/F{rt + 3}")
ws.cell(row=rt + 4, column=6).number_format = "0.0%"
NESMA_IND = f"NESMA!$F${rt + 3}"
rh = rt + 6
hipotesis = [
    "Hipotesis del metodo: (1) no hay interfaces con sistemas externos (no hay EIF); (2) la autenticacion se cuenta como EI por escribir/validar contra el ILF Usuarios;",
    "(3) la auditoria y el historial se cuentan como FTR cuando la transaccion los escribe, no como transacciones propias; (4) las pantallas de error no son EO;",
    "(5) la infraestructura (Spring Security, CSRF, estilos) no aporta PF. Unidad: PF-NESMA. NO se mezcla con CFP de COSMIC.",
]
for i, t in enumerate(hipotesis):
    ws.cell(row=rh + i, column=1, value=t).alignment = Alignment(wrap_text=False)

# ---------------------------------------------------------------- COSMIC
ws = hoja("COSMIC", [7, 40, 40, 5, 5, 5, 5, 9, 26])
titulo(ws, "COSMIC - medicion del MISMO alcance (unidad: CFP = puntos de funcion COSMIC)",
       "1 CFP = 1 movimiento de datos (Entrada E, Salida X, Lectura R, Escritura W) de un grupo de datos. Un mensaje de error cuenta como una X por proceso.")
cabecera(ws, 4, ["ID", "Proceso funcional", "Evento disparador", "E", "X", "R", "W", "CFP", "Requisito"])
cosmic = [
    ("FP01", "Iniciar sesion", "Usuario envia credenciales", 1, 1, 1, 0, "RF-01"),
    ("FP02", "Cerrar sesion", "Usuario pulsa cerrar sesion", 1, 1, 0, 0, "RF-20"),
    ("FP03", "Consultar mesas", "Mesero abre tablero", 1, 1, 1, 0, "RF-06"),
    ("FP04", "Consultar menu activo", "Mesero abre nuevo pedido", 1, 1, 1, 0, "RF-07"),
    ("FP05", "Registrar pedido", "Mesero confirma pedido", 1, 1, 3, 4, "RF-08/09/10/21"),
    ("FP06", "Cambiar estado del pedido", "Cocina/mesero pulsa accion", 1, 1, 1, 3, "RF-12..15, RF-19"),
    ("FP07", "Ver bandeja del mesero", "Mesero abre tablero", 1, 1, 1, 0, "RF-06, RF-14"),
    ("FP08", "Ver bandeja de cocina", "Cocina abre bandeja", 1, 1, 1, 0, "RF-12"),
    ("FP09", "Ver bandeja de caja", "Cajero abre caja", 1, 1, 1, 0, "RF-16"),
    ("FP10", "Buscar pedidos (API)", "Cliente API consulta", 1, 1, 1, 0, "RF-11"),
    ("FP11", "Detalle de pedido (API)", "Cliente API consulta", 1, 1, 1, 0, "RF-11"),
    ("FP12", "Registrar cobro y cerrar", "Cajero confirma cobro", 1, 1, 1, 5, "RF-16, RF-17"),
    ("FP13", "Crear producto", "Admin guarda producto", 1, 1, 0, 2, "RF-04"),
    ("FP14", "Activar/desactivar producto", "Admin pulsa accion", 1, 1, 1, 2, "RF-04"),
    ("FP15", "Listar menu completo", "Admin abre menu", 1, 1, 1, 0, "RF-04"),
    ("FP16", "Crear mesa", "Admin guarda mesa", 1, 1, 1, 2, "RF-05"),
    ("FP17", "Crear usuario", "Admin guarda usuario", 1, 1, 1, 2, "RF-03"),
    ("FP18", "Activar/desactivar usuario", "Admin pulsa accion", 1, 1, 1, 2, "RF-03"),
    ("FP19", "Listar usuarios", "Admin abre usuarios", 1, 1, 1, 0, "RF-03"),
    ("FP20", "Reporte de ventas", "Admin consulta fechas", 1, 1, 1, 0, "RF-18"),
    ("FP21", "Exportar ventas a CSV", "Admin pulsa exportar", 1, 1, 1, 0, "RF-22"),
    ("FP22", "Consultar auditoria", "Admin abre reportes", 1, 1, 1, 0, "RF-24"),
    ("FP23", "Historial de un pedido", "Cliente API consulta", 1, 1, 1, 0, "RF-19"),
]
for i, (idp, nom, trig, e, x, rr, w, req) in enumerate(cosmic):
    r = 5 + i
    fila(ws, r, [idp, nom, trig, e, x, rr, w, f"=SUM(D{r}:G{r})", req], entrada={4, 5, 6, 7})
rN = 5 + len(cosmic) - 1
rt = rN + 2
ws.cell(row=rt, column=2, value="TOTAL CFP").font = Font(bold=True)
for col in "DEFG":
    ws[f"{col}{rt}"] = f"=SUM({col}5:{col}{rN})"
ws[f"H{rt}"] = f"=SUM(H5:H{rN})"
ws[f"H{rt}"].font = Font(bold=True)
ws[f"H{rt}"].fill = VERDE
COSMIC_TOTAL = f"COSMIC!$H${rt}"
ws.cell(row=rt + 1, column=2, value="Procesos funcionales medidos")
ws[f"H{rt + 1}"] = f"=COUNTA(A5:A{rN})"
ws.cell(row=rt + 3, column=1,
        value="Reglas: grupos de datos = Usuario, Mesa, Producto, Pedido(+detalle), Pago, Historial, Auditoria. Un proceso termina en una X (respuesta o error). Los W de historial y auditoria se cuentan por separado (grupos distintos).")

# ---------------------------------------------------------------- COCOMO
ws = hoja("COCOMO", [58, 18, 18, 56])
titulo(ws, "COCOMO basico, modo organico (unidades: KLOC, personas-mes PM, meses calendario)",
       "E = a * KLOC^b ;  D = c * E^d ;  personal medio = E / D.  Se calcula con dos tamanos: derivado de PF y medido.")
cabecera(ws, 4, ["Concepto", "A: tamano por conversion PF", "B: tamano real medido", "Nota"])
filas = [
    ("PF-NESMA de entrada", f"={NESMA_TOTAL}", "n/a", "Unidad PF-NESMA (no CFP)."),
    ("Factor LOC/PF", f"={P['loc_pf']}", "n/a", "Parametro sensible (ver hoja Sensibilidad)."),
    ("Tamano KLOC", f"=B5*B6/1000", f"={P['kloc_real']}", "A: PF x LOC/PF / 1000. B: medicion directa del codigo."),
    ("Esfuerzo E (PM)", f"={P['a']}*B7^{P['b']}", f"={P['a']}*C7^{P['b']}", "E = a x KLOC^b"),
    ("Duracion optima D (meses)", f"={P['c']}*B8^{P['d']}", f"={P['c']}*C8^{P['d']}", "D = c x E^d (equipo a dedicacion plena)"),
    ("Personal medio (personas)", "=B8/B9", "=C8/C9", "E / D"),
    ("Esfuerzo en horas", f"=B8*{P['h_pm']}", f"=C8*{P['h_pm']}", "E x horas por persona-mes"),
]
for i, (n, a, b, nota) in enumerate(filas, 5):
    fila(ws, i, [n, a, b, nota], fmt={2: "0.00", 3: "0.00"})
ws["A13"] = "Lectura: B es el tamano que realmente se construyo; A es lo que predice la conversion generica de PF a codigo. La diferencia (hoja Comparacion) es la limitacion de calibracion: Spring Boot/JPA generan mucho comportamiento con pocas lineas."
ws["A13"].alignment = Alignment(wrap_text=True)
ws.merge_cells("A13:D13")
ws.row_dimensions[13].height = 48
COC_E_A, COC_E_B, COC_D_A, COC_D_B = "COCOMO!$B$8", "COCOMO!$C$8", "COCOMO!$B$9", "COCOMO!$C$9"

# ---------------------------------------------------------------- Costos
ws = hoja("Costos", [52, 18, 18, 18, 18])
titulo(ws, "Costo (S/) y plazo - escenarios de UNA y TRES personas",
       "Esfuerzo (h-persona), duracion (meses calendario) y costo (S/) son magnitudes DISTINTAS; el plazo NO se divide automaticamente entre tres.")
cabecera(ws, 4, ["Concepto", "1 persona (tamano A)", "3 personas (tamano A)", "1 persona (tamano B)", "3 personas (tamano B)"])
filas = [
    ("Personas (n)", 1, 3, 1, 3),
    ("Canales de comunicacion n(n-1)/2", "=B5*(B5-1)/2", "=C5*(C5-1)/2", "=D5*(D5-1)/2", "=E5*(E5-1)/2"),
    ("Sobrecarga de coordinacion", f"=B6*{P['k']}", f"=C6*{P['k']}", f"=D6*{P['k']}", f"=E6*{P['k']}"),
    ("Esfuerzo base E (PM)", f"={COC_E_A}", f"={COC_E_A}", f"={COC_E_B}", f"={COC_E_B}"),
    ("Esfuerzo total con coordinacion (PM)", "=B8*(1+B7)", "=C8*(1+C7)", "=D8*(1+D7)", "=E8*(1+E7)"),
    ("Esfuerzo total (horas-persona)", f"=B9*{P['h_pm']}", f"=C9*{P['h_pm']}", f"=D9*{P['h_pm']}", f"=E9*{P['h_pm']}"),
    ("Duracion COCOMO D (meses, dedicacion plena)", f"={P['c']}*B9^{P['d']}", f"={P['c']}*C9^{P['d']}", f"={P['c']}*D9^{P['d']}", f"={P['c']}*E9^{P['d']}"),
    ("Capacidad mensual del equipo (PM por mes calendario)", f"=B5*{P['h_mes']}/{P['h_pm']}", f"=C5*{P['h_mes']}/{P['h_pm']}", f"=D5*{P['h_mes']}/{P['h_pm']}", f"=E5*{P['h_mes']}/{P['h_pm']}"),
    ("Duracion por capacidad = E total / capacidad (meses)", "=B9/B12", "=C9/C12", "=D9/D12", "=E9/E12"),
    ("PLAZO ESTIMADO = max(D COCOMO, duracion por capacidad) (meses)", "=MAX(B11,B13)", "=MAX(C11,C13)", "=MAX(D11,D13)", "=MAX(E11,E13)"),
    ("Plazo en semanas (4.33 sem/mes)", "=B14*4.33", "=C14*4.33", "=D14*4.33", "=E14*4.33"),
    ("COSTO TOTAL (S/) = horas x tarifa", f"=B10*{P['tarifa']}", f"=C10*{P['tarifa']}", f"=D10*{P['tarifa']}", f"=E10*{P['tarifa']}"),
    ("Costo por persona (S/)", "=B16/B5", "=C16/C5", "=D16/D5", "=E16/E5"),
]
for i, vals in enumerate(filas, 5):
    fila(ws, i, list(vals), entrada={2, 3, 4, 5} if i == 5 else None, fmt={2: "#,##0.00", 3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00"})
for col in "BCDE":
    ws[f"{col}14"].fill = VERDE
    ws[f"{col}16"].fill = VERDE
ws["A19"] = "Dedicacion declarada: ver Parametros (h/mes por persona). La tarifa es un supuesto academico, no una cotizacion."
ws["A20"] = "Lectura: con 3 personas el esfuerzo total sube (coordinacion) mientras el plazo baja solo en la medida que la capacidad lo permite; el limite inferior lo fija COCOMO."

# ---------------------------------------------------------------- Sensibilidad
ws = hoja("Sensibilidad", [40, 16, 16, 16, 16, 16])
titulo(ws, "Sensibilidad +/-20 % del factor LOC/PF (escenario A, 1 persona)",
       "Parametro relevante: el factor de conversion PF -> LOC, porque domina el tamano y el esfuerzo crece como KLOC^1.05.")
cabecera(ws, 4, ["Variacion", "LOC/PF", "KLOC", "Esfuerzo E (PM)", "Esfuerzo (horas)", "Costo 1 persona (S/)"])
for i, (nombre, mult) in enumerate([("-20 %", f"(1-{P['var']})"), ("Base", "1"), ("+20 %", f"(1+{P['var']})")], 5):
    fila(ws, i, [nombre, f"={P['loc_pf']}*{mult}", f"={NESMA_TOTAL}*B{i}/1000", f"={P['a']}*C{i}^{P['b']}",
                 f"=D{i}*{P['h_pm']}", f"=E{i}*{P['tarifa']}"],
         fmt={2: "0.0", 3: "0.00", 4: "0.00", 5: "#,##0", 6: "#,##0.00"})
ws["A9"] = "Variacion relativa de E frente a la base"
ws["B9"] = "=D5/D6-1"
ws["C9"] = "=D7/D6-1"
ws["B9"].number_format = ws["C9"].number_format = "0.0%"
ws["A10"] = "Lectura: +/-20 % en LOC/PF produce una variacion de esfuerzo de ~ +/-21 % (exponente b = 1.05): la estimacion es casi lineal en el factor."
ws["A12"] = "Sensibilidad del tamano medido (escenario B): +/-20 % en KLOC reales"
cabecera(ws, 13, ["Variacion", "", "KLOC", "Esfuerzo E (PM)", "Esfuerzo (horas)", "Costo 1 persona (S/)"])
for i, (nombre, mult) in enumerate([("-20 %", f"(1-{P['var']})"), ("Base", "1"), ("+20 %", f"(1+{P['var']})")], 14):
    fila(ws, i, [nombre, "", f"={P['kloc_real']}*{mult}", f"={P['a']}*C{i}^{P['b']}", f"=D{i}*{P['h_pm']}", f"=E{i}*{P['tarifa']}"],
         fmt={3: "0.000", 4: "0.00", 5: "#,##0", 6: "#,##0.00"})

# ---------------------------------------------------------------- Horas reales
ws = hoja("Horas_reales", [26, 20, 14, 14, 14, 14, 14, 14, 14, 14, 14, 12])
titulo(ws, "Registro de horas REALES por integrante y guia (el equipo debe completar las celdas amarillas)",
       "Sin estos datos no se puede confrontar la estimacion. NO se han inventado cifras: las celdas estan vacias a proposito.")
cabecera(ws, 4, ["Integrante", "Rol principal", "G01", "G02", "G03", "G04", "G05", "G06", "G07", "G08", "G09", "TOTAL (h)"])
integrantes = [("Chambi Velasquez Rommel Abraham", ""), ("Chura Monroy Daniel Wilston", ""),
               ("Martell Villanueva Gabriela Vanessa", ""), ("Soncco Mamani Max Junior", "")]
for i, (n, rol) in enumerate(integrantes, 5):
    fila(ws, i, [n, rol] + [None] * 9 + [f"=SUM(C{i}:K{i})"], entrada=set(range(2, 12)))
ws["A9"] = "TOTAL horas reales del equipo"
ws["L9"] = "=SUM(L5:L8)"
ws["L9"].font = Font(bold=True)
ws["A10"] = "Horas estimadas (3 personas, tamano A)"
ws["L10"] = "=Costos!C10"
ws["A11"] = "Horas estimadas (3 personas, tamano B)"
ws["L11"] = "=Costos!E10"
ws["A12"] = "Desviacion real vs estimado A (%)"
ws["L12"] = '=IF(L9=0,"pendiente",(L9-L10)/L10)'
ws["A13"] = "Desviacion real vs estimado B (%)"
ws["L13"] = '=IF(L9=0,"pendiente",(L9-L11)/L11)'
ws["L12"].number_format = ws["L13"].number_format = "0.0%"

# ---------------------------------------------------------------- Comparacion
ws = hoja("Comparacion", [56, 22, 22, 50])
titulo(ws, "Cuadro comparativo de resultados (magnitudes distintas, no intercambiables)")
cabecera(ws, 3, ["Magnitud", "Valor", "Unidad", "Comentario"])
comp = [
    ("Tamano funcional NESMA detallado", f"={NESMA_TOTAL}", "PF-NESMA", "Conteo de funciones de datos y transacciones."),
    ("Tamano funcional NESMA indicativo", f"={NESMA_IND}", "PF-NESMA", "35 x ILF; solo referencia rapida."),
    ("Tamano funcional COSMIC", f"={COSMIC_TOTAL}", "CFP", "Movimientos de datos; escala distinta a PF."),
    ("Razon PF-NESMA / CFP", f"={NESMA_TOTAL}/{COSMIC_TOTAL}", "-", "No hay equivalencia fija entre metodos; aqui es solo observacion."),
    ("Tamano de codigo estimado desde PF", "=COCOMO!B7", "KLOC", "PF x LOC/PF."),
    ("Tamano de codigo MEDIDO", "=COCOMO!C7", "KLOC", "Contado en el repositorio."),
    ("Sobreestimacion del tamano por conversion", "=COCOMO!B7/COCOMO!C7-1", "%", "Limitacion de calibracion del factor LOC/PF para este stack."),
    ("Esfuerzo COCOMO con tamano A", f"={COC_E_A}", "PM", ""),
    ("Esfuerzo COCOMO con tamano B", f"={COC_E_B}", "PM", ""),
    ("Duracion optima COCOMO (A)", f"={COC_D_A}", "meses", "Dedicacion plena."),
    ("Duracion optima COCOMO (B)", f"={COC_D_B}", "meses", "Dedicacion plena."),
    ("Plazo 1 persona (A) con dedicacion declarada", "=Costos!B14", "meses", ""),
    ("Plazo 3 personas (A) con dedicacion declarada", "=Costos!C14", "meses", "No es plazo(1p)/3."),
    ("Costo 1 persona (A)", "=Costos!B16", "S/", "Tarifa supuesta."),
    ("Costo 3 personas (A)", "=Costos!C16", "S/", "Incluye coordinacion."),
    ("Costo 1 persona (B)", "=Costos!D16", "S/", ""),
    ("Costo 3 personas (B)", "=Costos!E16", "S/", ""),
    ("Horas reales registradas", "=Horas_reales!L9", "h", "Completar hoja Horas_reales."),
]
for i, (n, v, u, c) in enumerate(comp, 4):
    fila(ws, i, [n, v, u, c], fmt={2: "#,##0.00"})
ws["B10"].number_format = "0.0%"

try:
    wb.save(SALIDA)
except PermissionError:      # abierto en Excel: se guarda una copia nueva
    SALIDA = SALIDA.with_name(SALIDA.stem + "_NUEVO.xlsx")
    wb.save(SALIDA)
print("generado", SALIDA)
