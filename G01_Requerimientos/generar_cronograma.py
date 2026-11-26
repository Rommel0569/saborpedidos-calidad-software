"""G01: cronograma (Gantt en PlantUML + PNG) y plan de horas por integrante (Excel con formulas).
Las horas son PLANIFICADAS (distribucion del plan de trabajo). Las horas REALES las registra el equipo (columnas amarillas)."""
import subprocess
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

AQUI = Path(__file__).parent
RAIZ = AQUI.parent
PERS = ["Rommel Chambi", "Daniel Chura", "Gabriela Martell", "Max Soncco"]

# (id, tarea, inicio, fin, lider, horas por persona [Chambi, Chura, Martell, Soncco], guia/categoria, estado a 23-11-2026)
T = [
    ("T01", "Propuesta y alcance (Entregable 1)", "2026-11-02", "2026-11-11", "Todos", [5, 5, 5, 5], "Hito 1", "Entregado"),
    ("T02", "G01 Requisitos: ERS, elicitacion y revision", "2026-11-12", "2026-11-17", "R. Chambi", [8, 3, 2, 3], "G01", "ERS hecha; elicitacion pendiente"),
    ("T03", "G02 Gestion de requisitos y cambios (CC-01, CC-02)", "2026-11-16", "2026-11-23", "R. Chambi", [5, 3, 3, 2], "G02", "En curso"),
    ("T04", "G03 Analisis: SDD, UML y mockups", "2026-11-13", "2026-11-20", "M. Soncco", [2, 3, 2, 8], "G03", "Hecha"),
    ("T05", "G04 Dimensionamiento (NESMA, COSMIC, COCOMO)", "2026-11-18", "2026-11-22", "M. Soncco", [2, 2, 3, 6], "G04", "Hecha (horas reales pendientes)"),
    ("T06", "Producto: incrementos 1-2 (auth, menu, mesas, pedidos, calculo)", "2026-11-13", "2026-11-19", "D. Chura", [4, 8, 2, 3], "Producto", "Hecho"),
    ("T07", "Producto: incrementos 3-4 (cocina, estados, cobro, reportes)", "2026-11-18", "2026-11-21", "D. Chura", [3, 8, 3, 2], "Producto", "Hecho"),
    ("T08", "G05 Configuracion: SVN, rama, conflicto, etiqueta, recuperacion", "2026-11-17", "2026-11-30", "R. Chambi", [7, 2, 2, 3], "G05", "En curso"),
    ("T09", "G06 Riesgos MAGERIT y controles implantados", "2026-11-19", "2026-11-26", "G. Martell", [2, 3, 7, 2], "G06", "Hecha; validacion de valores pendiente"),
    ("T10", "G07 Pruebas unitarias, cobertura y defecto controlado", "2026-11-18", "2026-11-25", "R. Chambi", [6, 4, 3, 2], "G07", "En curso"),
    ("T11", "G08 Rendimiento JMeter: plan, ejecucion, mejora y analisis", "2026-11-22", "2026-11-29", "G. Martell", [5, 2, 4, 3], "G08", "En curso"),
    ("T12", "G09 Selenium: suite, regresion y dictamen", "2026-11-20", "2026-11-28", "R. Chambi", [3, 3, 5, 3], "G09", "Suite hecha; regresion final pendiente"),
    ("T13", "Integracion, correccion de defectos y regresion final", "2026-11-26", "2026-12-01", "Todos", [4, 4, 4, 4], "Integracion", "Pendiente"),
    ("T14", "Informe final, manuales y dictamen de liberacion", "2026-11-26", "2026-12-01", "D. Chura", [3, 5, 6, 5], "Entrega", "En curso"),
    ("T15", "Etiqueta v1.0.0, respaldo portable y paquete de entrega", "2026-12-01", "2026-12-02", "R. Chambi", [2, 1, 2, 2], "Entrega", "Pendiente"),
]
HITOS = [("Entregable 1 (sustentacion)", "2026-11-11"), ("Segundo entregable", "2026-11-25"), ("Entrega final y sustentacion", "2026-12-02")]

# ---------------------------------------------------------------- PlantUML Gantt
lineas = ["@startgantt cronograma", "title Cronograma del proyecto SaborPedidos (planificado) - Grupo E", "Project starts 2026-11-02",
          "printscale daily zoom 2", "saturday are closed", "sunday are closed", "language es", ""]
colores = {"Hito 1": "#9DC3E6", "G01": "#F4B183", "G02": "#F4B183", "G03": "#A9D18E", "G04": "#A9D18E", "Producto": "#FFD966",
           "G05": "#C9B2E8", "G06": "#C9B2E8", "G07": "#8FD3D3", "G08": "#8FD3D3", "G09": "#8FD3D3", "Integracion": "#F8A5A5", "Entrega": "#F8A5A5"}
for tid, nombre, ini, fin, lider, h, cat, est in T:
    et = f"[{tid} {nombre} ({lider}, {sum(h)} h)]"
    lineas.append(f"{et} starts {ini} and ends {fin}")
    lineas.append(f"{et} is colored in {colores[cat]}")
lineas.append("")
for nombre, fecha in HITOS:
    lineas.append(f"[{nombre}] happens on {fecha}")
lineas.append("@endgantt")
(AQUI / "cronograma_gantt.puml").write_text("\n".join(lineas), encoding="utf-8")
subprocess.run(["java", "-jar", str(RAIZ / "tools" / "plantuml.jar"), "-tpng", "-o", "png", str(AQUI / "cronograma_gantt.puml")], check=False)

# ---------------------------------------------------------------- Excel
AZUL = PatternFill("solid", fgColor="1F3864")
AMAR = PatternFill("solid", fgColor="FFF2CC")
VERDE = PatternFill("solid", fgColor="E2F0D9")
fino = Side(style="thin", color="B7C0D0")
BORDE = Border(left=fino, right=fino, top=fino, bottom=fino)
wb = Workbook()
ws = wb.active
ws.title = "Plan_de_horas"
anchos = [6, 52, 11, 11, 13] + [11] * 4 + [11, 30]
for i, a in enumerate(anchos, 1):
    ws.column_dimensions[get_column_letter(i)].width = a
ws["A1"] = "Cronograma y plan de horas PLANIFICADAS por integrante"
ws["A1"].font = Font(bold=True, size=13, color="1F3864")
ws["A2"] = "Las horas son el PLAN de distribucion (no son horas trabajadas). Las horas reales se registran en la hoja Horas_reales_registro."
cab = ["ID", "Tarea", "Inicio", "Fin", "Lider"] + PERS + ["Total (h)", "Estado a 23-11-2026"]
for i, t in enumerate(cab, 1):
    c = ws.cell(row=4, column=i, value=t)
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = AZUL
    c.border = BORDE
    c.alignment = Alignment(wrap_text=True)
for r, (tid, nombre, ini, fin, lider, h, cat, est) in enumerate(T, 5):
    vals = [tid, nombre, ini, fin, lider] + h + [f"=SUM(F{r}:I{r})", est]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if 6 <= j <= 9:
            c.fill = AMAR
ult = 4 + len(T)
ws.cell(row=ult + 1, column=2, value="TOTAL horas planificadas").font = Font(bold=True)
for j in range(6, 11):
    col = get_column_letter(j)
    c = ws.cell(row=ult + 1, column=j, value=f"=SUM({col}5:{col}{ult})")
    c.font = Font(bold=True)
    c.fill = VERDE
ws.cell(row=ult + 2, column=2, value="Porcentaje del total por persona")
for j in range(6, 10):
    col = get_column_letter(j)
    c = ws.cell(row=ult + 2, column=j, value=f"={col}{ult + 1}/$J${ult + 1}")
    c.number_format = "0.0%"
ws.cell(row=ult + 3, column=2, value="Promedio por persona (h)")
ws.cell(row=ult + 3, column=10, value=f"=J{ult + 1}/4")
ws.cell(row=ult + 5, column=2, value="Contraste con G04: el esfuerzo COCOMO (tamano medido, 3 personas) es ~500 h; el plan de 223 h corresponde al alcance realmente construido con asistencia de IA y no es comparable sin analizar esa diferencia (ver informe).")
ws.cell(row=ult + 5, column=2).alignment = Alignment(wrap_text=True)
ws.merge_cells(start_row=ult + 5, start_column=2, end_row=ult + 5, end_column=10)
ws.row_dimensions[ult + 5].height = 45

ws2 = wb.create_sheet("Horas_reales_registro")
for i, a in enumerate([12, 22, 10, 40, 10, 40], 1):
    ws2.column_dimensions[get_column_letter(i)].width = a
ws2["A1"] = "Registro de horas REALES (completar; una fila por sesion de trabajo)"
ws2["A1"].font = Font(bold=True, size=13, color="1F3864")
for i, t in enumerate(["Fecha", "Integrante", "Guia/Tarea", "Actividad realizada", "Horas", "Evidencia (revision SVN / archivo)"], 1):
    c = ws2.cell(row=3, column=i, value=t)
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = AZUL
    c.border = BORDE
for r in range(4, 44):
    for j in range(1, 7):
        c = ws2.cell(row=r, column=j)
        c.border = BORDE
        c.fill = AMAR
ws2["H3"] = "Integrante"
ws2["I3"] = "Horas reales"
ws2["H3"].font = ws2["I3"].font = Font(bold=True)
for k, p in enumerate(PERS, 4):
    ws2.cell(row=k, column=8, value=p)
    ws2.cell(row=k, column=9, value=f'=SUMIF($B$4:$B$43,H{k},$E$4:$E$43)')
ws2.cell(row=8, column=8, value="TOTAL")
ws2.cell(row=8, column=9, value="=SUM(I4:I7)")
ws2.cell(row=9, column=8, value="Desviacion vs plan")
ws2.cell(row=9, column=9, value=f'=IF(I8=0,"pendiente",(I8-Plan_de_horas!J{ult + 1})/Plan_de_horas!J{ult + 1})')
ws2.cell(row=9, column=9).number_format = "0.0%"
# ---------------------------------------------------------------- plan de lo que queda (24-11 a 02-12)
ws3 = wb.create_sheet("Plan_restante_24nov_02dic")
for i, a in enumerate([12, 20, 62, 12, 14, 36], 1):
    ws3.column_dimensions[get_column_letter(i)].width = a
ws3["A1"] = "Plan diario de lo que queda por hacer (PLAN: horas planificadas, NO trabajadas)"
ws3["A1"].font = Font(bold=True, size=13, color="1F3864")
ws3["A2"] = "Cada integrante anota sus horas REALES en la columna amarilla (o en Horas_reales_registro). Lider de cada bloque segun la rotacion de roles."
R = [
    # fecha, integrante, tarea, horas plan
    ("2026-11-24", "Rommel Chambi", "Aplicar entrevista E-01 y cuestionario Q-01 (>= 2 personas por rol o roles representados) y llenar G01_Respuestas_Elicitacion.xlsx", 2),
    ("2026-11-24", "Daniel Chura", "Aplicar Q-01 a 2 companeros (cocina y caja) y registrar respuestas", 1.5),
    ("2026-11-24", "Gabriela Martell", "Aplicar E-01 a mesero y administrador (o representados) y registrar respuestas", 1.5),
    ("2026-11-24", "Max Soncco", "Probar el producto completo siguiendo el manual de usuario (3 procesos) y anotar dudas", 2),
    ("2026-11-25", "Rommel Chambi", "Revisar G01, G02 y G05 (informes) y preparar preguntas para el docente; entregar avance del segundo entregable", 3),
    ("2026-11-25", "Daniel Chura", "Revisar G07, G08 y G09 (informes) y ejecutar mvn verify para ver el resultado en vivo", 3),
    ("2026-11-25", "Gabriela Martell", "Revisar G05, G06 e informe de riesgos; practicar demo de rama/conflicto/etiqueta/recuperacion en SVN", 3),
    ("2026-11-25", "Max Soncco", "Revisar G03 y G04; practicar explicar NESMA/COSMIC/COCOMO y el diagrama de flujo", 3),
    ("2026-11-26", "Rommel Chambi", "Cargar resultados reales de entrevista en la ERS y requisitos (con apoyo de la IA) y revisar el cambio en la ERS", 2),
    ("2026-11-26", "Daniel Chura", "Practicar modificar una regla (p. ej. CANTIDAD_MAXIMA) y repetir la prueba afectada", 2),
    ("2026-11-26", "Gabriela Martell", "Practicar la demo de los 3 procesos con los usuarios del README", 2),
    ("2026-11-26", "Max Soncco", "Practicar explicacion de JMeter: antes/despues, BCrypt, graficos y reporte HTML", 2),
    ("2026-11-27", "Rommel Chambi", "Verificar G05: logs, etiqueta v1.0.0 y respaldo; registrar horas reales", 2),
    ("2026-11-27", "Daniel Chura", "Lectura cruzada del informe final (secciones 1-4) y correcciones de redaccion", 2.5),
    ("2026-11-27", "Gabriela Martell", "Lectura cruzada del informe final (secciones 5-6) y correcciones", 2.5),
    ("2026-11-27", "Max Soncco", "Lectura cruzada del informe final (secciones 7-9), dictamen y manifiesto", 2.5),
    ("2026-11-30", "Rommel Chambi", "Ensayo completo de sustentacion (20 min: 3 + 6 + 6 + 5)", 2),
    ("2026-11-30", "Daniel Chura", "Ensayo completo de sustentacion", 2),
    ("2026-11-30", "Gabriela Martell", "Ensayo completo de sustentacion", 2),
    ("2026-11-30", "Max Soncco", "Ensayo completo de sustentacion", 2),
    ("2026-12-01", "Rommel Chambi", "Regresion final (mvn verify + Selenium) y confirmar paquete ENTREGA y etiqueta v1.0.0", 2),
    ("2026-12-01", "Daniel Chura", "Cargar horas reales en G01 y G04 y regenerar estimacion con horas reales", 1.5),
    ("2026-12-01", "Gabriela Martell", "Verificar PDFs y documentos editables del paquete; revisar README", 1.5),
    ("2026-12-01", "Max Soncco", "Preparar la maquina de la sustentacion (app corriendo, Chrome, repositorio abierto)", 1.5),
    ("2026-12-02", "Rommel Chambi", "SUSTENTACION: problema y alcance (3 min) + coordinacion", 1),
    ("2026-12-02", "Daniel Chura", "SUSTENTACION: demostracion de los tres procesos (6 min)", 1),
    ("2026-12-02", "Gabriela Martell", "SUSTENTACION: cambio CC-01, recuperacion SVN y ejecucion de pruebas (6 min)", 1),
    ("2026-12-02", "Max Soncco", "SUSTENTACION: resultados de calidad y preguntas (5 min)", 1),
]
for i, t in enumerate(["Fecha", "Integrante", "Tarea", "Horas PLAN", "Horas REALES", "Evidencia / comentario"], 1):
    c = ws3.cell(row=4, column=i, value=t)
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = AZUL
    c.border = BORDE
for r, (f, p, t, h) in enumerate(R, 5):
    for j, v in enumerate([f, p, t, h, None, None], 1):
        c = ws3.cell(row=r, column=j, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if j in (5, 6):
            c.fill = AMAR
fin3 = 4 + len(R)
ws3.cell(row=fin3 + 2, column=3, value="Horas PLAN restantes por integrante").font = Font(bold=True)
for k, p in enumerate(PERS):
    ws3.cell(row=fin3 + 3 + k, column=3, value=p)
    ws3.cell(row=fin3 + 3 + k, column=4, value=f'=SUMIF($B$5:$B${fin3},C{fin3 + 3 + k},$D$5:$D${fin3})')
    ws3.cell(row=fin3 + 3 + k, column=5, value=f'=SUMIF($B$5:$B${fin3},C{fin3 + 3 + k},$E$5:$E${fin3})')
ws3.cell(row=fin3 + 7, column=3, value="TOTAL")
ws3.cell(row=fin3 + 7, column=4, value=f"=SUM(D{fin3 + 3}:D{fin3 + 6})")
ws3.cell(row=fin3 + 7, column=5, value=f"=SUM(E{fin3 + 3}:E{fin3 + 6})")

destino = AQUI / "G01_Cronograma_y_Horas.xlsx"
try:
    wb.save(destino)
except PermissionError:      # el archivo esta abierto en Excel: se guarda una copia nueva junto a el
    destino = AQUI / "G01_Cronograma_y_Horas_NUEVO.xlsx"
    wb.save(destino)
print("generado", destino, "horas por persona:", [sum(t[5][i] for t in T) for i in range(4)], "total", sum(sum(t[5]) for t in T))
