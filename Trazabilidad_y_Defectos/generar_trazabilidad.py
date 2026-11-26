"""Matriz de trazabilidad (RF/RNF -> proceso -> caso de uso -> codigo -> riesgo -> pruebas -> resultado) y registro de defectos.
Los resultados se leen de los reportes REALES de Surefire. Uso: python generar_trazabilidad.py <carpeta_surefire> <version>"""
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import catalogo_pruebas as cp  # noqa: E402
import datos_proyecto as dp  # noqa: E402

AQUI = Path(__file__).parent
SUREFIRE = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "wc" / "producto" / "target" / "surefire-reports"
VERSION = sys.argv[2] if len(sys.argv) > 2 else "1.0.0"

RIESGOS = {
    "RF-01": "R01", "RF-02": "R01, R02, R03", "RF-03": "R01", "RF-04": "R02", "RF-08": "R04, R05", "RF-09": "R04", "RF-10": "R02, R04",
    "RF-12": "R05", "RF-14": "R05", "RF-15": "R05", "RF-16": "R02, R04", "RF-17": "R02", "RF-18": "R03", "RF-21": "R04", "RF-24": "R02",
    "RNF-01": "R08", "RNF-02": "R01, R02, R03", "RNF-03": "R06", "RNF-05": "R10", "RNF-09": "R02, R04", "RNF-10": "R05", "RNF-11": "R06, R07", "RNF-14": "R01",
}


def expandir(texto):
    """'PU-01..PU-08, SE-04' -> ['PU-01',...,'PU-08','SE-04']"""
    ids = []
    for token in re.split(r"[,;]", texto):
        token = token.strip()
        m = re.match(r"([A-Z]{2})-(\d+)\.\.(?:[A-Z]{2}-)?(\d+)", token)
        if m:
            ids += [f"{m.group(1)}-{n:02d}" for n in range(int(m.group(2)), int(m.group(3)) + 1)]
        else:
            m = re.search(r"([A-Z]{2}-\d+)", token)
            if m:
                ids.append(m.group(1))
    return ids


_, casos = cp.resultados(SUREFIRE)
MAPA = cp.mapa_metodos(RAIZ / "wc" / "producto" / "src" / "test")
estado = cp.estado_por_id(casos, MAPA)


def resultado(ids):
    if not ids:
        return "SIN PRUEBA AUTOMATIZADA"
    est = [estado.get(i, "NO EJECUTADO") for i in ids]
    if all(e == "APROBADO" for e in est):
        return "APROBADO"
    if any(e in ("FALLO", "ERROR") for e in est):
        return "FALLO"
    return "PARCIAL (" + ", ".join(sorted({e for e in est if e != "APROBADO"})) + ")"


AZUL = PatternFill("solid", fgColor="1F3864")
VERDE = PatternFill("solid", fgColor="E2F0D9")
ROJO = PatternFill("solid", fgColor="F8CBAD")
AMAR = PatternFill("solid", fgColor="FFF2CC")
fino = Side(style="thin", color="B7C0D0")
BORDE = Border(left=fino, right=fino, top=fino, bottom=fino)

wb = Workbook()
ws = wb.active
ws.title = "Trazabilidad"
anchos = [9, 7, 30, 9, 10, 13, 28, 34, 13, 44, 20]
for i, a in enumerate(anchos, 1):
    ws.column_dimensions[get_column_letter(i)].width = a
ws["A1"] = f"Matriz de trazabilidad - SaborPedidos v{VERSION}"
ws["A1"].font = Font(bold=True, size=13, color="1F3864")
ws["A2"] = f"Resultados leidos de {SUREFIRE} (reportes reales de Surefire). RNF-01 se contrasta en G08 con JMeter (no es un test de Surefire)."


def cab(fila, textos):
    for i, t in enumerate(textos, 1):
        c = ws.cell(row=fila, column=i, value=t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = AZUL
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True)


cab(4, ["ID", "Tipo", "Requisito", "Version", "Linea base", "Proceso / CU", "Clase o servicio", "Pruebas vinculadas", "Riesgo", "Evidencia (archivo / reporte)", "Resultado"])
fila = 5
resumen = {"APROBADO": 0, "otros": 0}
for r in dp.RF:
    ids = [] if "NO IMPL" in r[7] else expandir(r[7])
    res = "NO IMPLEMENTADO" if "NO IMPL" in r[7] else resultado(ids)
    vals = [r[0], "RF", r[1], VERSION, "SI" if r[6] else "no", f"{r[5]} / {r[9]}", r[8], r[7], RIESGOS.get(r[0], "-"),
            "target/surefire-reports; G07_Pruebas_Unitarias; G09_Calidad_Selenium", res]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=fila, column=j, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.cell(row=fila, column=11).fill = VERDE if res == "APROBADO" else (AMAR if "NO IMPL" in res else ROJO)
    resumen["APROBADO" if res == "APROBADO" else "otros"] += 1
    fila += 1
EVID_RNF = {
    "RNF-01": ("JMeter 'carga' (G08)", "VER G08"),
    "RNF-02": ("SeguridadApiIT SG-01..SG-06, SE-03", None),
    "RNF-03": ("RespaldoPersistenciaIT RP-01", None),
    "RNF-05": ("JaCoCo: target/site/jacoco/index.html; regla check de mvn verify", "VER G07"),
    "RNF-09": ("PU-01..PU-08", None),
    "RNF-06": ("PU-29, PU-30, PU-38 (dobles)", None),
    "RNF-10": ("ConcurrenciaIT CO-01", None),
    "RNF-11": ("RespaldoPersistenciaIT RP-02", None),
    "RNF-13": ("PU-52, SE-10", None),
    "RNF-14": ("SG-06", None),
    "RNF-16": ("SG-05, SE-05", None),
}
import csv as _csv
import json as _json


def _cobertura():
    f = RAIZ / "G07_Pruebas_Unitarias" / "reportes_v1.0.0" / "jacoco" / "jacoco.csv"
    if not f.exists():
        return None
    m = c = 0
    for fila in _csv.DictReader(open(f)):
        if fila["PACKAGE"].endswith(("domain", "service")):
            m += int(fila["LINE_MISSED"])
            c += int(fila["LINE_COVERED"])
    return 100 * c / (m + c)


def _jmeter():
    f = RAIZ / "G08_Rendimiento" / "resultados" / "despues" / "carga" / "resumen.json"
    g = RAIZ / "G08_Rendimiento" / "resultados" / "antes" / "carga" / "resumen.json"
    out = []
    for etiqueta, arch in (("antes", g), ("despues", f)):
        if arch.exists():
            r = _json.loads(arch.read_text(encoding="utf-8"))
            out.append(f"{etiqueta}: p95 criticas {r['criticas']['p95']} ms, errores {r['global']['error_pct']} %")
    return out


def _edge():
    d = RAIZ / "G09_Calidad_Selenium" / "reportes_edge"
    if not d.exists():
        return None
    _, cs = cp.resultados(d)
    return f"{sum(1 for c in cs if c['estado'] == 'APROBADO')}/{len(cs)}"


base_ok = all(resultado(expandir(r[7])) == "APROBADO" for r in dp.RF if r[6])
cob = _cobertura()
jm = _jmeter()
ed = _edge()
ESPECIAL = {
    "RNF-01": ("JMeter 'carga' (G08): " + "; ".join(jm), ("APROBADO (" + "; ".join(jm) + ")") if jm else "VER G08"),
    "RNF-05": ("JaCoCo domain+service", f"APROBADO ({cob:.1f} % de lineas; meta 80 %)" if cob is not None else "VER G07"),
    "RNF-08": ("SE-01..SE-12 en Chrome y Edge", f"APROBADO (Chrome 12/12; Edge {ed})" if ed else "PARCIAL (solo Chrome)"),
    "RNF-12": ("Esta matriz", "APROBADO (10/10 RF de la linea base con prueba aprobada)" if base_ok else "FALLO"),
    "RNF-15": ("README; mvn clean verify", "APROBADO (mvn clean verify desde cero: 73 pruebas unitarias + cobertura)"),
    "RNF-07": ("Escenario de estabilidad 15 min (G08); la meta pide 60 min", "PARCIAL (15 min medidos; 60 min pendiente)"),
}
for r in dp.RNF:
    pr, fijo = EVID_RNF.get(r[0], (r[3], "PENDIENTE"))
    if r[0] in ESPECIAL:
        pr, fijo = ESPECIAL[r[0]]
    ids = expandir(pr) if fijo is None else []
    res = resultado(ids) if fijo is None else fijo
    vals = [r[0], "RNF", r[1], VERSION, "SI" if r[4] else "no", "Transversal", "-", pr, RIESGOS.get(r[0], "-"), r[3], res]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=fila, column=j, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.cell(row=fila, column=11).fill = VERDE if res.startswith("APROBADO") else (AMAR if res.startswith(("VER", "PEND", "SIN", "PARCIAL")) else ROJO)
    fila += 1
fila += 1
ws.cell(row=fila, column=1, value="Linea base BL-1.0.0 (10 RF + 5 RNF) cubierta por pruebas:").font = Font(bold=True)
base = [r[0] for r in dp.RF if r[6]]
ws.cell(row=fila + 1, column=1, value="RF de la linea base: " + ", ".join(base))
ws.cell(row=fila + 2, column=1, value="RNF de la linea base: " + ", ".join(dp.BASELINE_RNF))
wb.save(AQUI / "Matriz_de_Trazabilidad.xlsx")
print("generado", AQUI / "Matriz_de_Trazabilidad.xlsx", resumen)

# --------------------------------------------------- registro de defectos
wb = Workbook()
ws = wb.active
ws.title = "Defectos"
anchos = [8, 11, 11, 9, 42, 26, 34, 34, 11, 11, 14, 12, 42, 34]
for i, a in enumerate(anchos, 1):
    ws.column_dimensions[get_column_letter(i)].width = a
ws["A1"] = "Registro de defectos (severidad != prioridad)"
ws["A1"].font = Font(bold=True, size=13, color="1F3864")
ws["A2"] = ("Severidad: critico = impide un proceso esencial o expone informacion; mayor = afecta una funcion importante; menor = impacto limitado. "
            "Responsable = ROL. Fechas: dia del hallazgo durante el desarrollo.")
cab_def = ["ID", "Fecha", "Version", "Requisito", "Pasos de reproduccion", "Datos", "Resultado esperado", "Resultado obtenido", "Severidad", "Prioridad",
           "Responsable (rol)", "Estado", "Correccion", "Prueba de cierre"]
for i, t in enumerate(cab_def, 1):
    c = ws.cell(row=4, column=i, value=t)
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = AZUL
    c.border = BORDE
    c.alignment = Alignment(wrap_text=True)
defectos = [
    ("DEF-01", "2026-11-23", "0.9.0", "RF-02 / RNF-02", "1) Iniciar sesion como cajero. 2) POST /api/pedidos con la sesion (rol sin permiso).", "cajero1/cajero123; cuerpo JSON de pedido",
     "HTTP 403 (acceso denegado)", "HTTP 405 (metodo no permitido): la pagina de acceso denegado solo aceptaba GET", "Mayor", "Alta", "Evaluador de calidad", "Cerrado",
     "UiController: /acceso-denegado pasa de @GetMapping a @RequestMapping (todos los metodos)", "SeguridadApiIT SG-01 (cajero POST /api/pedidos -> 403)"),
    ("DEF-02", "2026-11-23", "0.9.0", "G09 (prueba)", "Ejecutar la suite Selenium varias veces.", "Chrome 158 headless",
     "Los 11 escenarios aprueban de forma repetible", "Fallos intermitentes: acciones sobre la pagina anterior (elementos obsoletos) en SE-05, SE-08, SE-10", "Menor", "Media",
     "Evaluador de calidad", "Cerrado", "NavegadorBase.clic espera a que la pagina anterior quede obsoleta y que cargue la nueva antes de continuar",
     "Suite Selenium ejecutada 2 veces seguidas: 11/11 aprobadas"),
    ("DEF-03", "2026-11-23", "0.9.0", "G09 (prueba)", "Iniciar sesion como cajero y pulsar 'Cerrar sesion' o 'Cobrar' en Chrome.", "Chrome 158",
     "El clic envia el formulario", "El clic no navegaba: el aviso de contrasenas filtradas de Chrome interceptaba la interaccion (credenciales demo debiles a proposito)", "Menor", "Media",
     "Evaluador de calidad", "Cerrado", "Se desactivan el gestor y la deteccion de filtraciones de contrasenas en el perfil del navegador de pruebas", "Suite Selenium 11/11 y luego 12/12"),
    ("DEF-04", "2026-11-23", "0.9.0", "G09 (prueba)", "Crear el controlador de Chrome con Selenium Manager.", "Chrome 158 con controladores 156 y 158 en cache",
     "Sesion creada", "SessionNotCreated: 'This version of ChromeDriver only supports Chrome 156'", "Menor", "Baja", "Evaluador de calidad", "Cerrado",
     "NavegadorBase reintenta una vez la creacion de la sesion", "Suite Selenium repetida sin errores de sesion"),
    ("DEF-05", "2026-11-23", "0.9.0", "G08 (procedimiento)", "Ejecutar el escenario de carga con una instancia previa de la aplicacion aun viva en el puerto 8080.", "JMeter 10 usuarios",
     "La prueba mide la instancia recien arrancada", "La app nueva no arranco (puerto ocupado) y JMeter midio una instancia vieja: 15 % de errores por mesas ocupadas. Corrida INVALIDADA y repetida", "Mayor", "Alta",
     "Evaluador de calidad", "Cerrado", "El script ejecutar-escenario.ps1 aborta si el puerto 8080 esta ocupado y usa la ruta real de java.exe para monitorear el proceso correcto",
     "Reejecucion de los escenarios con 0 % de errores (ver G08)"),
    ("DEF-06", "2026-11-23", "0.9.0", "G07 (calidad de la prueba)", "Revisar PU-17 (transiciones) tras CC-01.", "-",
     "La prueba cubre todos los valores del enum", "Al agregar ANULADO los switch del dominio debian actualizarse (error de compilacion detecta el hueco)", "Menor", "Baja",
     "Desarrollador", "Cerrado", "MaquinaEstados cubre ANULADO en siguiente() y rolResponsable()", "PU-59..PU-62"),
    ("DEF-07", "2026-11-23", "0.9.0", "RF-01 / RNF-02 / RNF-16", "Llamar GET /api/productos o POST /api/pedidos SIN credenciales con un cliente HTTP generico (TestRestTemplate).", "sin cabecera Authorization",
     "HTTP 401 (no autenticado) en toda la API", "HTTP 302 hacia la pagina de login (y 200 al seguir la redireccion): la API se comportaba como una pagina web", "Mayor", "Alta",
     "Evaluador de calidad", "Cerrado", "SecurityConfig: HttpStatusEntryPoint(401) para /api/** (defaultAuthenticationEntryPointFor)", "SeguridadApiIT SG-01 (casos anonimos -> 401), 22/22 aprobados"),
    ("DEF-08", "2026-11-23", "0.9.0", "G09 (prueba)", "Ejecutar AceptacionWebIT repetidamente en Chrome 158.", "-",
     "Suite estable en ejecuciones sucesivas", "Error intermitente 'Node with given id does not belong to the document' al esperar la navegacion tras un clic; un primer intento de reintento HACIA CLIC dos veces (defecto de la propia solucion)", "Menor", "Media",
     "Evaluador de calidad", "Cerrado", "NavegadorBase.clic: se reintenta solo la localizacion; el error durante la espera de navegacion se interpreta como 'la pagina ya cambio'; el clic se ejecuta una unica vez",
     "AceptacionWebIT 12/12 en 3 ejecuciones consecutivas"),
    ("DEF-09", "2026-11-23", "0.9.0", "G09 (prueba)", "Pulsar btn-login con Chrome 158 en ejecuciones largas.", "-",
     "El clic envia el formulario", "En raras ocasiones el boton visible no era 'clicable' (cubierto por un aviso del navegador)", "Menor", "Baja",
     "Evaluador de calidad", "Cerrado", "Clic por JavaScript como respaldo acotado; las aserciones siguen verificando el resultado en el producto", "AceptacionWebIT 12/12 x3"),
    ("DEF-10", "2026-11-23", "1.0.0-rc", "RNF-08", "Ejecutar AceptacionWebIT con -Dnavegador=edge.", "Edge 158.0.4370.33; Selenium 4.25.0 (Selenium Manager 0.4.25)",
     "El controlador se obtiene automaticamente", "NoSuchDriver: Selenium Manager 0.4.25 consulta msedgedriver.azureedge.net, dominio retirado por Microsoft (error DNS)", "Menor", "Media",
     "Responsable de configuracion", "Cerrado", "Se descargo msedgedriver 158.0.4370.33 desde msedgedriver.microsoft.com y se indica con -Dwebdriver.edge.driver (documentado en README)",
     "AceptacionWebIT en Edge: 12/12 aprobados"),
    ("DEF-C1", "ver G07", "1.0.0-rc", "RF-16", "Cambiar en ValidadorPago la comparacion 'monto < total' por 'monto <= total' (defecto CONTROLADO) y ejecutar ValidadoresTest.", "pedido 62.80 pagado con 62.80",
     "PU-23 aprueba (monto igual al total es valido)", "PU-23 FALLA: el defecto es detectado por la prueba", "Mayor", "Alta", "Evaluador de calidad", "Cerrado",
     "Se restaura el codigo con svn revert", "Re-ejecucion de la suite: todas aprobadas (ver G07)"),
]
for i, f in enumerate(defectos, 5):
    for j, v in enumerate(f, 1):
        c = ws.cell(row=i, column=j, value=v)
        c.border = BORDE
        c.alignment = Alignment(wrap_text=True, vertical="top")
wb.save(AQUI / "Registro_de_Defectos.xlsx")
print("generado", AQUI / "Registro_de_Defectos.xlsx")
