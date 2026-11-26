"""Informe G09 (Selenium). Uso: python generar_g09.py <carpeta_producto> <version> [carpeta_reportes_edge]"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import catalogo_pruebas as cp  # noqa: E402
import docgen as g  # noqa: E402

PROD = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "wc" / "producto"
VERSION = sys.argv[2] if len(sys.argv) > 2 else "1.0.0"
EDGE = Path(sys.argv[3]) if len(sys.argv) > 3 else None
AQUI = Path(__file__).parent

cat = [c for c in cp.catalogo(PROD / "src" / "test") if c["id"].startswith("SE")]
clases, casos = cp.resultados(PROD / "target" / "surefire-reports")
MAPA = cp.mapa_metodos(PROD / "src" / "test")
est = cp.estado_por_id([c for c in casos if c["clase"] == "AceptacionWebIT"], MAPA)
est_edge = {}
if EDGE and EDGE.exists():
    _, casos_e = cp.resultados(EDGE)
    est_edge = cp.estado_por_id([c for c in casos_e if c["clase"] == "AceptacionWebIT"], MAPA)
fecha = ((clases.get("AceptacionWebIT") or {}).get("timestamp") or "2026-11-23")[:10]

PROC = {"SE-01": "Acceso", "SE-02": "Acceso", "SE-03": "Acceso / seguridad", "SE-04": "P01", "SE-05": "P01", "SE-06": "P01 (consulta)", "SE-07": "P02",
        "SE-08": "P03", "SE-09": "Acceso", "SE-10": "P03 / reportes", "SE-11": "Administracion", "SE-12": "P02 (CC-01)"}
EXIGIDO = {"SE-01": "acceso correcto", "SE-02": "credenciales invalidas", "SE-03": "restriccion por rol", "SE-04": "registro valido", "SE-05": "datos invalidos",
           "SE-06": "consulta", "SE-07": "cambio de estado", "SE-09": "cierre de sesion"}

d = g.nuevo("Gestion de calidad con Selenium: aceptacion y regresion web", "Guia 9 - Selenium WebDriver", f"v{VERSION}", "G09")
g.h(d, "I. Objetivo")
g.p(d, "Automatizar con Selenium WebDriver la aceptacion y la regresion de la interfaz web de SaborPedidos, cubriendo los tres procesos, y emitir un dictamen de liberacion fundamentado.")
g.h(d, "II. Procedimiento realizado")
g.lista(d, [
    "Configuracion: selenium-java 4.25.0; Google Chrome 158.0.8127.37; ChromeDriver 158.0.8127.88 gestionado por Selenium Manager (descarga y cache automaticas). Segundo navegador: Microsoft Edge (RNF-08).",
    "Dependencias en el pom.xml (alcance test). Modo de ejecucion: Chrome sin cabeza (--headless=new); visible con -Dnavegador.visible=true; Edge con -Dnavegador=edge.",
    "Diseno: aserciones sobre resultados observables (texto, estado de mesa, existencia/ausencia de elementos); selectores estables por id (btn-confirmar, estado-N...); esperas explicitas (WebDriverWait) y espera de navegacion en cada clic; "
    "datos aislados (cada escenario usa su propia mesa); capturas de pantalla y HTML ante cada fallo en target/capturas-selenium.",
    "Se cubren los ocho casos exigidos por la guia y los tres procesos (ver tabla).",
    'Comando: mvn test -Dtest="AceptacionWebIT" (arranca la aplicacion en un puerto aleatorio con base H2 en memoria).',
])
g.p(d, "Escenarios y trazabilidad", negrita=True)
g.tabla(d, ["ID", "Caso exigido por la guia", "Proceso", "Escenario (objetivo y resultado esperado)", "Resultado Chrome", "Resultado Edge"],
        [[c["id"], EXIGIDO.get(c["id"], "adicional"), PROC.get(c["id"], "-"), f'{c["reqs"]}: {c["desc"]}', est.get(c["id"], "NO EJECUTADO"), est_edge.get(c["id"], "no ejecutado")] for c in cat],
        [1.2, 2.4, 2.3, 6.4, 2, 1.7], tam=7.5)

g.h(d, "III. Resultados obtenidos")
tot = len([c for c in casos if c["clase"] == "AceptacionWebIT"])
ok = len([c for c in casos if c["clase"] == "AceptacionWebIT" and c["estado"] == "APROBADO"])
g.tabla(d, ["Indicador", "Valor"], [
    ["Version probada", f"{VERSION} (etiqueta v{VERSION})"], ["Fecha de la regresion final", fecha], ["Escenarios Chrome (aprobados / total)", f"{ok} / {tot}"],
    ["Escenarios Edge (aprobados / total)", (f"{sum(1 for v in est_edge.values() if v == 'APROBADO')} / {len(est_edge)}" if est_edge else "no ejecutado")],
    ["Procesos cubiertos", "P01 (SE-04,05,06), P02 (SE-07,12), P03 (SE-08,10)"],
    ["Reporte", "target/surefire-reports/TEST-...AceptacionWebIT.xml"],
], [6, 10], tam=9)
g.h(d, "Defectos encontrados durante la automatizacion", 2)
g.tabla(d, ["ID", "Descripcion", "Severidad", "Estado"], [
    ["DEF-01", "El rechazo por rol de un POST devolvia HTTP 405 en lugar de 403", "Mayor", "Cerrado (SG-01)"],
    ["DEF-02", "Pruebas intermitentes por actuar antes de terminar la navegacion", "Menor", "Cerrado (2 ejecuciones consecutivas 11/11)"],
    ["DEF-03", "El aviso de contrasenas filtradas de Chrome interceptaba clics", "Menor", "Cerrado"],
    ["DEF-04", "Selenium Manager resolvio un ChromeDriver de otra version", "Menor", "Cerrado (reintento)"],
], [1.8, 9, 2, 3.2], tam=8.5)
g.h(d, "IV. Analisis de resultados")
g.lista(d, [
    "Los escenarios verifican resultados del producto (totales, estados, mesas, mensajes) y no solo que la pagina cargue; SE-05 comprueba ademas que no queda un pedido parcial tras entradas invalidas.",
    "El hallazgo DEF-01 (405 en vez de 403) lo detecto la combinacion de prueba manual por HTTP y la automatizacion de seguridad: la interfaz sola no lo habria mostrado.",
    "La regresion se repitio tras el cambio CC-01 (se agrego SE-12) y sobre la version final etiquetada.",
    "Limitaciones: pruebas de usabilidad (RNF-04) no automatizables con Selenium; cobertura de navegadores = Chrome y Edge (ambos Chromium); no se probo Firefox/Safari.",
])
g.h(d, "V. Conclusiones")
g.lista(d, ["La interfaz cumple los flujos criticos definidos; las pruebas son repetibles (mismo resultado en ejecuciones sucesivas).",
            "La suite se ejecuta con un unico comando y deja evidencias (reportes y capturas) para el docente."])
g.h(d, "Cuestionario (PRAC09)")
g.tabla(d, ["Pregunta", "Respuesta"], [
    ["a) Cual es la tecnica de diseno de prueba mas utilizada y por que?", "La particion de equivalencia con analisis de valores limite (caja negra): reduce el numero de casos a un representante por clase de entrada y concentra las pruebas en los bordes, donde suelen estar los defectos. Aqui: cantidades 1, 50, 51, 0, -1; monto igual / menor al total."],
    ["b) Variables de configuracion de Selenium para una aplicacion simple", "Navegador y su controlador (version compatible), modo (con/sin cabeza), tamano de ventana, URL base, tiempos de espera (implicitos/explicitos), localizadores (id, css, xpath), perfil/preferencias del navegador, carpeta de capturas y datos de prueba."],
    ["c) Inconveniente de Selenium y su solucion", "Fragilidad por sincronizacion (elementos obsoletos, esperas fijas) y desajuste de versiones navegador-controlador. Solucion aplicada: esperas explicitas y espera de navegacion, selectores por id estables y Selenium Manager con reintento."],
], [5, 11], tam=9)
g.guardar(d, AQUI / "G09_Informe_Selenium.docx")
