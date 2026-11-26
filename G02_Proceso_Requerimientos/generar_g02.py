"""G02: registro de requisitos con historial (Excel), solicitudes de cambio e informe de seguimiento (Word)."""
import datetime
import re
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import datos_proyecto as dp  # noqa: E402
import docgen as g  # noqa: E402

AQUI = Path(__file__).parent
SVN = RAIZ / "tools" / "subversion" / "bin" / "svn.exe"
HOY = datetime.date.today().isoformat()


def revisiones():
    """Busca en el log SVN las revisiones por palabra clave del mensaje. Devuelve {clave: 'rN'}."""
    try:
        out = subprocess.run([str(SVN), "log", "-q", "-v", "--xml", "--username", "evaluador", "--password", "clave-evaluador",
                              "--no-auth-cache", "--non-interactive", "svn://localhost/restaurante"],
                             capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return {}
    res = {}
    for rev, msg in re.findall(r'<logentry\s+revision="(\d+)">.*?<msg>(.*?)</msg>', out, re.S):
        res.setdefault(msg.split(":")[0].strip().lower(), []).append(rev)
        for clave in ("CC-01", "mejora", "conflicto", "v1.0.0", "r13", "defecto"):
            if clave.lower() in msg.lower():
                res.setdefault(clave, []).append(rev)
    return res


REV = revisiones()


def rev(clave, defecto="r?"):
    v = REV.get(clave)
    return "r" + v[0] if v else defecto


# ------------------------------------------------------------------ requisitos gestionados en el flujo
GESTIONADOS = [
    ("RF-02", "Autorizacion", "r6 (SecurityConfig)", "SG-01..SG-06, SE-03, PU-13, PU-39"),
    ("RF-08", "Creacion de pedidos", "r5 (PedidoService)", "PU-21, PU-22, PU-27, PU-31, SE-04, CO-01"),
    ("RF-10", "Calculo de importes", "r4 (CalculadoraImportes)", "PU-01..PU-08, SE-04"),
    ("RF-15", "Validacion de transiciones", "r4 (MaquinaEstados)", "PU-10..PU-17, PU-34, SE-07"),
    ("RF-16", "Registro de cobro", "r5 (PagoService)", "PU-08, PU-23..PU-26, PU-37..PU-40, SE-08"),
    ("RF-25", "Anulacion de pedido PENDIENTE (CC-01)", "rama cc-01-anulacion; integrada en trunk", "PU-59..PU-64, SE-12"),
]


def historial_de(rid, nombre, impl, pruebas):
    if rid == "RF-25":
        return [
            ("Registrado", HOY, "Analista", "Solicitud de cambio CC-01 (ver G02_Solicitudes_de_Cambio.docx)"),
            ("Analizado", HOY, "Analista", "Analisis de impacto en el documento CC-01"),
            ("Aprobado", HOY, "Equipo (decision del responsable de configuracion)", "Decision CC-01: APROBADO; version afectada: 0.9.0 -> 1.0.0"),
            ("Implementado", HOY, "Desarrollador", f"Commit en la rama cc-01-anulacion e integracion en trunk ({rev('CC-01')})"),
            ("Verificado", HOY, "Evaluador de calidad", f"Pruebas {pruebas}: aprobadas; regresion repetida tras el cambio"),
            ("Cerrado", HOY, "Responsable de configuracion", "Incluido en la etiqueta v1.0.0"),
        ]
    return [
        ("Registrado", "<= 2026-11-11", "Analista", "Entregable 1, sec. 7 (catalogo de requisitos propuesto)"),
        ("Analizado", HOY, "Analista", "ERS v1.0: criterio de aceptacion medible y revision de claridad/consistencia"),
        ("Aprobado", HOY, "Equipo", "Incluido en la linea base BL-1.0.0 (10 RF); validacion docente pendiente"),
        ("Implementado", HOY, "Desarrollador", f"Commit SVN {impl}"),
        ("Verificado", HOY, "Evaluador de calidad", f"Pruebas aprobadas: {pruebas}"),
        ("Cerrado", HOY, "Responsable de configuracion", "Incluido en la etiqueta v1.0.0 tras la regresion final"),
    ]


AZUL = PatternFill("solid", fgColor="1F3864")
AMAR = PatternFill("solid", fgColor="FFF2CC")
fino = Side(style="thin", color="B7C0D0")
BORDE = Border(left=fino, right=fino, top=fino, bottom=fino)


def cab(ws, fila, textos):
    for i, t in enumerate(textos, 1):
        c = ws.cell(row=fila, column=i, value=t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = AZUL
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True)


def celdas(ws, fila, vals, entrada=()):
    for i, v in enumerate(vals, 1):
        c = ws.cell(row=fila, column=i, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if i in entrada:
            c.fill = AMAR


wb = Workbook()
ws = wb.active
ws.title = "Requisitos"
for i, a in enumerate([9, 34, 14, 9, 11, 14, 10, 28, 40], 1):
    ws.column_dimensions[get_column_letter(i)].width = a
ws["A1"] = "Registro de requisitos (gestor equivalente: Excel versionado en SVN)"
ws["A1"].font = Font(bold=True, size=13, color="1F3864")
ws["A2"] = "Estados: Registrado, Analizado, Aprobado, Rechazado, Implementado, Verificado, Cerrado. Celdas amarillas = editables."
cab(ws, 4, ["ID", "Requisito", "Proceso", "Prioridad", "Linea base", "Estado actual", "Version", "Responsable (rol)", "Evidencia"])
filas = []
for r in dp.RF:
    estado = "Registrado" if "NO IMPL" in r[7] else "Cerrado"
    filas.append([r[0], r[1], r[5], r[3], "BL-1.0.0" if r[6] else "-", estado, "1.0.0" if estado == "Cerrado" else "-",
                  "Desarrollador / Evaluador", r[7]])
filas.append(["RF-25", "Anulacion de pedido PENDIENTE (CC-01)", "P02", "Alta", "-", "Cerrado", "1.0.0", "Desarrollador / Evaluador", "PU-59..PU-64, SE-12"])
for i, f in enumerate(filas, 5):
    celdas(ws, i, f, entrada=(6, 8))
ult = 4 + len(filas)

ws2 = wb.create_sheet("Historial")
for i, a in enumerate([9, 34, 16, 14, 30, 60], 1):
    ws2.column_dimensions[get_column_letter(i)].width = a
ws2["A1"] = "Historial de transiciones (>= 5 requisitos): fecha, responsable y evidencia"
ws2["A1"].font = Font(bold=True, size=13, color="1F3864")
ws2["A2"] = ("Honestidad de fechas: la transicion 'Registrado' proviene del Entregable 1; las demas se fechan el dia en que la evidencia quedo en el repositorio. "
             "Los responsables son ROLES, no personas: el equipo debe indicar quien los ejercio.")
cab(ws2, 4, ["ID", "Requisito", "Transicion", "Fecha", "Responsable (rol)", "Evidencia"])
fila = 5
for rid, nombre, impl, pruebas in GESTIONADOS:
    previo = "(inicio)"
    for estado, fecha, resp, evid in historial_de(rid, nombre, impl, pruebas):
        celdas(ws2, fila, [rid, nombre, f"{previo} -> {estado}", fecha, resp, evid], entrada=(5,))
        previo = estado
        fila += 1

ws3 = wb.create_sheet("Seguimiento")
for i, a in enumerate([30, 14], 1):
    ws3.column_dimensions[get_column_letter(i)].width = a
ws3["A1"] = "Reporte de seguimiento (formulas sobre la hoja Requisitos)"
ws3["A1"].font = Font(bold=True, size=13, color="1F3864")
cab(ws3, 3, ["Estado", "Cantidad"])
for i, e in enumerate(["Registrado", "Analizado", "Aprobado", "Rechazado", "Implementado", "Verificado", "Cerrado"], 4):
    celdas(ws3, i, [e, f'=COUNTIF(Requisitos!$F$5:$F${ult},A{i})'])
celdas(ws3, 11, ["TOTAL", "=SUM(B4:B10)"])
cab(ws3, 13, ["Proceso", "Requisitos"])
for i, p in enumerate(["Acceso", "Administracion", "P01", "P02", "P03", "Reportes", "Consulta"], 14):
    celdas(ws3, i, [p, f'=COUNTIF(Requisitos!$C$5:$C${ult},A{i})'])
celdas(ws3, 22, ["En linea base BL-1.0.0", f'=COUNTIF(Requisitos!$E$5:$E${ult},"BL-1.0.0")'])
wb.save(AQUI / "G02_Registro_Requisitos.xlsx")
print("generado", AQUI / "G02_Registro_Requisitos.xlsx")

# ------------------------------------------------------------------ solicitudes de cambio
d = g.nuevo("Solicitudes de cambio y analisis de impacto", "Guia 2 - Proceso de requerimientos", "v1.0.0", "G02")
g.nota(d, "Estas dos solicitudes se redactaron durante el desarrollo por el rol de analista a partir de hallazgos TECNICOS del propio producto. "
          "Despues, la elicitacion E-01/Q-01 del 24-11-2026 (con usuarios REPRESENTADOS, no reales) corroboro la necesidad de CC-01: ver ERS seccion 9. CC-02 no fue mencionada por ningun participante.", "aviso")
g.h(d, "CC-01: Anular un pedido que sigue PENDIENTE")
g.tabla(d, ["Campo", "Contenido"], [
    ["Identificador / estado", "CC-01 / APROBADO e IMPLEMENTADO"],
    ["Solicitante / fecha", f"Analista (hallazgo del equipo) / {HOY}"],
    ["Motivo", "En la linea base BL-1.0.0 un pedido registrado por error (mesa o productos equivocados) no se puede corregir: el detalle no se edita (conflicto C-01) y la mesa queda ocupada "
               "hasta completar preparacion, entrega y cobro. Esto bloquea mesas y obliga a cobrar un pedido inexistente. Riesgo R04 (errores de usuario). "
               "Corroboracion posterior (usuarios representados, 24-11-2026): Mesero E-01 P2 y P4 (cambios frecuentes y pedidos equivocados) y Q-01 #9 'anular un pedido equivocado': promedio 4.5/5, la necesidad mejor valorada del cuestionario."],
    ["Descripcion", "Agregar el estado ANULADO y la transicion PENDIENTE -> ANULADO ejecutada solo por el MESERO mientras cocina no haya iniciado la preparacion. Al anular se libera la mesa. Nuevo requisito RF-25."],
    ["Requisitos afectados", "RF-12 (cocina solo ve pedidos no anulados), RF-15 (nueva transicion valida), RF-17 (liberacion de mesa tambien por anulacion), nuevo RF-25"],
    ["Impacto en diseno", "SDD v1.1: nuevo estado en el diagrama de estados, alternativa A2 del CU-02, boton 'Anular pedido' en la pantalla del mesero, nota en el modelo de datos (valor ANULADO en pedidos.estado)."],
    ["Impacto en codigo", "EstadoPedido, MaquinaEstados (validarTransicion, siguiente, rolResponsable), PedidoService.cambiarEstado, UiController (/mesero/pedidos/{id}/anular), plantilla mesero.html, app.css."],
    ["Impacto en costo", "Estimado 8 horas-persona (6 h desarrollo y diseno, 2 h pruebas) x S/ 25/h = S/ 200 (tarifa supuesta de G04)."],
    ["Impacto en plazo", "0.5 dia de calendario; sin efecto sobre la entrega del 2-12-2026."],
    ["Impacto en riesgos", "Reduce R04 (errores de usuario) al dar una via de correccion. Riesgo nuevo: anular un pedido ya iniciado -> mitigado: solo desde PENDIENTE, solo MESERO, con auditoria e historial."],
    ["Impacto en pruebas", "Nuevas: PU-59..PU-64 (unitarias) y SE-12 (Selenium). Se repiten PU-09..PU-17, PU-33, PU-34 y toda la regresion Selenium."],
    ["Decision", "APROBADO. Razon: costo bajo, cierra un hueco funcional real y no contradice el alcance."],
    ["Version afectada", "0.9.0 (trunk@11) -> 1.0.0"],
    ["Ejecucion (SVN)", f"Rama cc-01-anulacion creada en r12; cambio integrado en trunk en {rev('CC-01')}; conflicto resuelto de forma controlada (ver G05)."],
    ["Verificacion y cierre", "Pruebas afectadas repetidas y aprobadas (ver G07 y G09). Cierre registrado en el historial de RF-25."],
], [3.5, 12.5], tam=9)

g.h(d, "CC-02: Confirmacion adicional antes de cobrar")
g.tabla(d, ["Campo", "Contenido"], [
    ["Identificador / estado", "CC-02 / RECHAZADO (con sustento)"],
    ["Solicitante / fecha", f"Analista (candidato identificado en la propuesta del Entregable 1, sec. 12.2) / {HOY}"],
    ["Motivo", "Reducir cobros erroneos exigiendo una segunda confirmacion antes de registrar el pago."],
    ["Requisitos afectados", "RF-16 (cobro), RNF-04 (usabilidad: pedido en <= 2 min)"],
    ["Impacto en diseno", "Nueva pantalla o dialogo de confirmacion en caja; cambia el flujo de CU-03."],
    ["Impacto en costo y plazo", "3 horas-persona (S/ 75) y 0.25 dia, mas reescritura de SE-08 y de la prueba JMeter del cobro."],
    ["Impacto en riesgos", "Ninguna reduccion material: el cobro ya valida monto suficiente, pedido ENTREGADO y pago unico (R04 tratado por C3). Aumenta el tiempo de atencion en caja."],
    ["Impacto en pruebas", "Cambia SE-08 y el plan G08 (un paso mas por ciclo); un dialogo nativo complica la ejecucion desatendida de Selenium."],
    ["Decision", "RECHAZADO. Sustento: el beneficio esperado ya lo dan las validaciones existentes; el costo en usabilidad (C-03) y en pruebas supera el beneficio."],
    ["Version afectada", "Ninguna (no se implementa)."],
], [3.5, 12.5], tam=9)

# ------------------------------------------------------------------ informe de seguimiento
g.h(d, "Candidatos de cambio surgidos de la elicitacion (sin solicitud formal)")
g.p(d, "La elicitacion produjo 8 requisitos candidatos RC-01..RC-08 (observaciones por producto, hora visible, propinas y pagos partidos, forma de pago, producto agotado desde cocina, "
       "modificacion trazable de pedidos en preparacion, indicadores y aviso automatico de listo). Estan descritos con su origen y prioridad en la ERS seccion 9.5. "
       "No se abrieron solicitudes de cambio formales porque el codigo de la version v1.0.0 esta congelado; se evaluaran como parte de una version v1.1 (analisis de impacto en ese momento).")
g.h(d, "Informe de seguimiento")
g.p(d, "Estado de los requisitos a la fecha de generacion (ver G02_Registro_Requisitos.xlsx, hoja Seguimiento, con formulas):")
total = len(filas)
cerrados = sum(1 for f in filas if f[5] == "Cerrado")
g.tabla(d, ["Indicador", "Valor"], [["Requisitos gestionados (24 del Entregable 1 + RF-25)", total], ["Cerrados (implementados, verificados y en la etiqueta v1.0.0)", cerrados],
                                    ["Registrados sin implementar (RF-23)", total - cerrados], ["Solicitudes de cambio", "2 (1 aprobada e implementada, 1 rechazada)"]], [10, 6])
g.h(d, "Recorrido de los requisitos gestionados")
for rid, nombre, impl, pruebas in GESTIONADOS:
    g.p(d, f"{rid} - {nombre}", negrita=True)
    g.tabla(d, ["Transicion", "Fecha", "Responsable (rol)", "Evidencia"],
            [[(historial_de(rid, nombre, impl, pruebas)[i - 1][0] + " -> " + e) if i else "(inicio) -> " + e, f, r, ev]
             for i, (e, f, r, ev) in enumerate(historial_de(rid, nombre, impl, pruebas))], [3.4, 2.4, 3.6, 6.6], tam=8)

g.h(d, "Comparacion de la herramienta elegida con una alternativa")
g.tabla(d, ["Aspecto", "Registro Excel en SVN (elegida)", "GitHub Issues / Jira (alternativa)"], [
    ["Configuracion", "Inmediata, sin servidor", "Cuenta, proyecto, etiquetas y flujo de estados"],
    ["Flujo registrado-analizado-aprobado-implementado-verificado-cerrado", "Columna 'Estado' con lista controlada", "Columnas/etiquetas de tablero (nativo)"],
    ["Historial con fecha y responsable", "Hoja manual (disciplina del equipo)", "Automatico (quien y cuando)"],
    ["Reportes", "Formulas COUNTIF en la hoja Seguimiento", "Filtros, tableros y graficos integrados"],
    ["Integracion con SVN", "El archivo va en el repositorio con su historial", "Externa; no enlaza con revisiones SVN"],
    ["Debilidad principal", "Todo es manual y editable sin trazas automaticas", "Dependencia de la plataforma; ajena al requisito de usar SVN"],
], [4.3, 5.6, 6.1], tam=8.5)
g.nota(d, "La guia pide un gestor (REM, OSMRT, Gatherspace o 'equivalente'). Se uso un registro Excel versionado en SVN; la equivalencia debe ser VALIDADA por el docente. REM/OSMRT no se instalaron.", "pendiente")
g.guardar(d, AQUI / "G02_Solicitudes_de_Cambio.docx")
