"""Informe G08. Lee resultados/<antes|despues>/<escenario>/resumen.json (generados por scripts/analizar.py)."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402

AQUI = Path(__file__).parent
RES = AQUI / "resultados"
ESC = [("carga", "Carga esperada"), ("estres", "Estres escalonado"), ("pico", "Pico"), ("estabilidad", "Estabilidad")]


def cargar(etq, esc):
    f = RES / etq / esc / "resumen.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


A = {e: cargar("antes", e) for e, _ in ESC}
D = {e: cargar("despues", e) for e, _ in ESC}
entorno = (AQUI / "entorno.txt").read_text(encoding="utf-8-sig").splitlines() if (AQUI / "entorno.txt").exists() else []
bc = (AQUI / "diagnostico" / "resultado_bcrypt.txt").read_text(encoding="utf-8").strip() if (AQUI / "diagnostico" / "resultado_bcrypt.txt").exists() else "n/d"


def cpu_por_solicitud(r):
    if not r or "recursos" not in r:
        return None
    seg = r["duracion_s"]
    return r["recursos"]["cpu_media"] / 100 * r["recursos"]["nucleos_logicos"] * seg / r["global"]["muestras"] * 1000


d = g.nuevo("Pruebas de rendimiento con Apache JMeter", "Guia 8 - Carga, estres, pico y estabilidad", "v1.0.0", "G08")
g.h(d, "I. Objetivo")
g.p(d, "Medir el tiempo de respuesta, el throughput y los errores de SaborPedidos bajo los cuatro escenarios del perfil academico, contrastar los umbrales con datos, "
       "localizar un cuello de botella, aplicar una mejora pertinente y repetir la prueba en condiciones equivalentes.")

g.h(d, "II. Procedimiento realizado")
g.h(d, "II.1 Metodologia (Anexo 1 de la guia)", 2)
g.lista(d, ["Identificar el entorno de pruebas (tabla II.2).", "Criterios de aceptacion: carga esperada p95 <= 2 s y tasa de error <= 1 % (RNF-01), medidos por transaccion.",
            "Plan y diseno: ciclo de usuario virtual, datos, autenticacion y validaciones (II.3).", "Configurar el entorno: base nueva en cada escenario, puerto 8080 libre y monitoreo de recursos.",
            "Ejecutar en modo no grafico (jmeter -n) conservando .jmx, .jtl y reporte HTML.", "Analizar resultados (scripts/analizar.py), localizar el cuello de botella, mejorar y repetir."], numerada=True)
g.h(d, "II.2 Entorno y configuracion", 2)
g.tabla(d, ["Elemento", "Valor"], [[x.split(":")[0], ":".join(x.split(":")[1:]).strip()] for x in entorno if ":" in x] + [
    ["Generador de carga", "Apache JMeter 5.6.3, modo no grafico, HttpClient4, una sola maquina (generador y aplicacion en el mismo equipo: los resultados incluyen esa competencia de recursos)"],
    ["Red", "localhost (sin latencia de red real)"], ["Tamano del conjunto de datos", "4 usuarios, 9 productos y 400 mesas al inicio de cada escenario; base H2 nueva por escenario"],
    ["Version del producto 'antes'", "jar restaurante-base.jar (codigo de trunk@r11 importado; sin la mejora)"],
    ["Version del producto 'despues'", "jar restaurante-despues-r15.jar (trunk@r15: base + cache de verificacion BCrypt + correccion DEF-07)"],
    ["Herramienta de monitoreo", "PowerShell Get-Process (scripts/monitor.ps1), cada 5 s: CPU del proceso (como % de 20 nucleos logicos) y memoria (working set)"],
], [4.5, 11.5], tam=8)
g.h(d, "II.3 Transacciones, mezcla y validaciones", 2)
g.tabla(d, ["Etiqueta", "Solicitud", "Rol (HTTP Basic)", "Esperado", "Critica"], [
    ["T1 consultar menu", "GET /api/productos", "mesero1", "200", "SI (lectura)"],
    ["T2 consultar disponibilidad", "GET /api/mesas", "mesero1", "200", "SI (lectura)"],
    ["T3 registrar pedido", "POST /api/pedidos (2x Lomo + 1x Gaseosa; mesa = base + numero de hilo)", "mesero1", "201 (extrae id)", "SI (escritura)"],
    ["T4 iniciar preparacion", "PATCH /api/pedidos/{id}/estado EN_PREPARACION", "cocina1", "200", "no"],
    ["T5 marcar listo", "PATCH ... LISTO", "cocina1", "200", "no"],
    ["T6 confirmar entrega", "PATCH ... ENTREGADO", "mesero1", "200", "no"],
    ["T7 cobrar y cerrar", "POST /api/pedidos/{id}/pagos (monto 100)", "cajero1", "201", "no"],
], [3.3, 5.6, 2.3, 2.5, 2.3], tam=8)
g.lista(d, ["Cada iteracion es un ciclo completo de los tres procesos; los 7 pasos van separados por un tiempo de pensar de 500 ms.",
            "Cada hilo usa su propia mesa (mesaBase + numero de hilo) para no competir artificialmente por el mismo registro; cada grupo de hilos usa una base de mesas distinta.",
            "Un resultado se considera ERROR si el codigo HTTP no es el esperado de la tabla (aserciones por transaccion). Las respuestas 4xx esperadas por validacion no se usan en el plan de carga.",
            "Tiempos de espera: conexion 5 s, respuesta 10 s."])
g.h(d, "II.4 Escenarios ejecutados", 2)
g.tabla(d, ["Escenario", "Perfil ejecutado", "Tiempos exactos"], [
    ["Carga esperada", "10 usuarios, rampa 30 s, 300 s", "t = 0-30 s rampa; 30-300 s estable"],
    ["Estres escalonado", "10, 25 y 50 usuarios, 180 s cada nivel, uno tras otro", "N1: 0-180 s; N2: 180-360 s; N3: 360-540 s"],
    ["Pico", "Base 10 usuarios 360 s; 40 usuarios adicionales (total 50) entre 120 y 240 s", "t=0 base; 120 s empieza subida (rampa 10 s hasta 130 s); 130-240 s meseta de 50; 240 s vuelven a 10; fin a 360 s"],
    ["Estabilidad", "10 usuarios, rampa 30 s, 900 s (15 min)", "Ventanas de 5 min para comparar tendencia"],
], [3, 7, 6], tam=8.5)
g.nota(d, "El perfil es el 'academico inicial' del enunciado, sin adaptaciones. Las conclusiones valen solo para estos intervalos (por ejemplo, 15 minutos de estabilidad no demuestran ausencia de fugas a 24 h).", "aviso")

g.h(d, "III. Resultados obtenidos")


def fila_res(nombre, r):
    if not r:
        return [nombre, "-", "-", "-", "-", "-", "-"]
    c, gl = r["criticas"], r["global"]
    return [nombre, gl["muestras"], f'{gl["error_pct"]} %', f'{c["p95"]} / {c["p99"]}', gl["media"], gl["max"], gl["throughput"]]


g.h(d, "III.1 Resumen por escenario: antes y despues de la mejora", 2)
filas = []
for e, nom in ESC:
    filas.append(fila_res(f"{nom} (antes)", A[e]))
    filas.append(fila_res(f"{nom} (despues)", D[e]))
g.tabla(d, ["Escenario", "Muestras", "Errores", "p95 / p99 criticas (ms)", "Media (ms)", "Max (ms)", "Throughput (req/s)"], filas, [3.9, 1.8, 1.6, 3.1, 1.6, 1.6, 2.4], tam=8)

g.h(d, "III.2 Carga esperada: contraste con los umbrales (RNF-01)", 2)
filas = []
for etq, R in (("antes", A["carga"]), ("despues", D["carga"])):
    if R:
        for k, v in R["transacciones"].items():
            filas.append([etq, k, v["muestras"], f'{v["error_pct"]} %', v["p50"], v["p90"], v["p95"], v["p99"], "CUMPLE" if v["p95"] <= 2000 and v["error_pct"] <= 1 else "NO CUMPLE"])
g.tabla(d, ["Version", "Transaccion", "Muestras", "Errores", "p50", "p90", "p95", "p99", "Umbral p95<=2000 ms, err<=1 %"], filas, [1.4, 3.5, 1.5, 1.3, 1, 1, 1, 1, 2.8], tam=7.5)

g.h(d, "III.3 Estres escalonado: por nivel", 2)
filas = []
for etq, R in (("antes", A["estres"]), ("despues", D["estres"])):
    if R:
        for f in R["fases"]:
            filas.append([etq, f["fase"], f["muestras"], f'{f["error_pct"]} %', f["p95"], f["p99"], f["max"], f["throughput"]])
g.tabla(d, ["Version", "Nivel", "Muestras", "Errores", "p95 (ms)", "p99 (ms)", "Max (ms)", "Req/s"], filas, [1.5, 4.3, 1.8, 1.6, 1.7, 1.7, 1.7, 1.7], tam=8)
g.h(d, "III.4 Pico: por fase", 2)
filas = []
for etq, R in (("antes", A["pico"]), ("despues", D["pico"])):
    if R:
        for f in R["fases"]:
            filas.append([etq, f["fase"], f["muestras"], f'{f["error_pct"]} %', f["p95"], f["p99"], f["max"], f["throughput"]])
g.tabla(d, ["Version", "Fase", "Muestras", "Errores", "p95 (ms)", "p99 (ms)", "Max (ms)", "Req/s"], filas, [1.5, 4.8, 1.7, 1.5, 1.6, 1.6, 1.6, 1.7], tam=8)
g.h(d, "III.5 Estabilidad: tendencia en tres ventanas de 5 minutos", 2)
filas = []
for etq, R in (("antes", A["estabilidad"]), ("despues", D["estabilidad"])):
    if R:
        for f in R["fases"]:
            filas.append([etq, f["fase"], f["muestras"], f'{f["error_pct"]} %', f["p95"], f["p99"], f["max"]])
        rc = R.get("recursos", {})
        filas.append([etq, f"Memoria del proceso: {rc.get('mem_inicial')} -> {rc.get('mem_final')} MB (max {rc.get('mem_max')}); CPU media {rc.get('cpu_media')} %", "", "", "", "", ""])
g.tabla(d, ["Version", "Ventana", "Muestras", "Errores", "p95 (ms)", "p99 (ms)", "Max (ms)"], filas, [1.5, 8.2, 1.7, 1.5, 1.5, 1.5, 1.5], tam=8)

g.h(d, "III.6 Recursos (CPU y memoria del proceso de la aplicacion)", 2)
filas = []
for etq, M in (("antes", A), ("despues", D)):
    for e, nom in ESC:
        R = M[e]
        if R and "recursos" in R:
            rc = R["recursos"]
            cps = cpu_por_solicitud(R)
            filas.append([etq, nom, f'{rc["cpu_media"]} % / {rc["cpu_max"]} %', f'{rc["mem_inicial"]} -> {rc["mem_final"]} (max {rc["mem_max"]})', f"{cps:.1f}" if cps else "-"])
g.tabla(d, ["Version", "Escenario", "CPU media / max (% de 20 nucleos)", "Memoria MB", "CPU por solicitud (ms de un nucleo)"], filas, [1.5, 3, 4.2, 4.5, 2.8], tam=8)
g.nota(d, "CPU por solicitud = CPU media x 20 nucleos x duracion / muestras. Incluye arranque y trabajo de fondo de la JVM; es una estimacion para localizar el costo dominante, no una medida de perfilado.", "aviso")

g.h(d, "III.7 Graficos (respuesta y throughput; CPU y memoria)", 2)
for etq in ("antes", "despues"):
    for e, nom in ESC:
        p = RES / etq / e / "graficos" / "respuesta_throughput.png"
        if p.exists():
            g.imagen(d, p, 14.5, f"{nom} - {etq}")
for etq in ("antes", "despues"):
    p = RES / etq / "estabilidad" / "graficos" / "cpu_memoria.png"
    if p.exists():
        g.imagen(d, p, 14, f"Estabilidad - CPU y memoria ({etq})")
g.p(d, "Los reportes HTML de JMeter (con percentiles, throughput y errores por transaccion) estan en resultados/<version>/<escenario>/reporte-html/index.html; los .jtl y .jmx en la misma carpeta y en plan/.")

g.h(d, "III.8 Cuello de botella, mejora y repeticion", 2)
cpa, cpd = cpu_por_solicitud(A["estres"]), cpu_por_solicitud(D["estres"])
ta, td = (A["carga"] or {}).get("criticas"), (D["carga"] or {}).get("criticas")
g.tabla(d, ["Paso", "Evidencia"], [
    ["Sintoma", f'Todas las transacciones, incluso un GET simple, tienen una mediana casi identica: carga esperada p50 {A["carga"]["transacciones"]["T1 consultar menu"]["p50"]} ms (T1 consultar menu) y {A["carga"]["transacciones"]["T3 registrar pedido"]["p50"]} ms (T3 registrar pedido). El costo no depende de la logica ni de la base de datos.'],
    ["Hipotesis", "El costo dominante es la verificacion de contrasena BCrypt que Spring Security repite en CADA solicitud autenticada con HTTP Basic."],
    ["Diagnostico", f"Microbenchmark (diagnostico/BcryptCosto.java): {bc}. Coincide con el piso de ~54-57 ms de las medianas."],
    ["CPU", f'CPU por solicitud en estres: {cpa:.0f} ms antes' + (f" y {cpd:.0f} ms despues." if cpd else ".")],
    ["Mejora aplicada", "ProveedorAutenticacionConCache: guarda un digest SHA-256 de (usuario + clave + hash almacenado) con TTL de 5 min y tope de 1000 entradas; el usuario se recarga SIEMPRE de la base, de modo que desactivarlo o cambiar su hash invalida el atajo; las claves incorrectas nunca entran en la cache. "
                        "Se descarto bajar el factor de BCrypt (debilita la seguridad)."],
    ["Verificacion de la mejora", "PU-53..PU-58 (segunda llamada sin BCrypt, clave incorrecta rechazada, desactivado rechazado, cambio de hash invalida, expiracion, cota) y SeguridadApiIT SG-04 (usuario desactivado -> 401)."],
    ["Repeticion", "Mismos planes .jmx, mismo equipo, base nueva por escenario, jar 'despues' (trunk@r15). Unica diferencia de codigo: cache de autenticacion y DEF-07 (401 en API)."],
    ["Resultado (carga esperada, transacciones criticas)", f'p95 antes {ta["p95"]} ms -> despues {td["p95"]} ms; p99 {ta["p99"]} -> {td["p99"]} ms; throughput {ta["throughput"]} -> {td["throughput"]} req/s.' if ta and td else "pendiente"],
], [3.4, 12.6], tam=8.5)
g.nota(d, "Alcance de la mejora: beneficia a clientes de la API que envian credenciales en cada solicitud (como JMeter o integraciones). Un navegador autentica una vez por sesion, por lo que el costo de BCrypt para la interfaz web ya era pequeno. "
          "El umbral p95 <= 2 s se cumplia ANTES de la mejora con un margen enorme; por tanto la mejora reduce latencia y CPU pero no era necesaria para cumplir RNF-01.", "aviso")

g.h(d, "IV. Analisis de resultados")
g.lista(d, [
    f'Carga esperada: cumple RNF-01 antes (p95 {ta["p95"]} ms, errores {A["carga"]["global"]["error_pct"]} %) y despues (p95 {td["p95"]} ms, errores {D["carga"]["global"]["error_pct"]} %).' if ta and td else "Carga esperada: pendiente.",
    "Estres: el throughput crece de forma casi lineal con los usuarios (10 -> 25 -> 50) sin errores ni degradacion de p95; con 50 usuarios la aplicacion no se rompe. No se encontro el punto de quiebre: harian falta niveles mayores a 50, no pedidos por el perfil.",
    "Pico: el paso de 10 a 50 usuarios y el retorno a 10 no producen errores; los tiempos vuelven a su valor base al bajar la carga.",
    "Estabilidad (15 min): sin errores y sin tendencia significativa de p95; la memoria sube hasta estabilizarse dentro del limite -Xmx512m (comportamiento normal del recolector, no se observa fuga en este intervalo).",
    "Limitaciones: generador y aplicacion comparten maquina y CPU (20 nucleos con baja utilizacion); latencia de red nula; datos sinteticos y una mezcla de operaciones sin lecturas masivas; H2 embebido (no PostgreSQL). Los valores absolutos no se extrapolan a otro entorno.",
    "No se midieron memoria ni CPU del generador JMeter, ni se uso una herramienta de monitoreo a nivel de sistema (se uso Get-Process del proceso de la aplicacion).",
])
g.h(d, "V. Conclusiones")
g.lista(d, ["El producto cumple RNF-01 con amplio margen en el entorno medido y se comporta de forma estable de 10 a 50 usuarios.",
            "El unico costo dominante identificado (BCrypt por solicitud) se redujo con una mejora que preserva el hash y la desactivacion inmediata de usuarios, verificada con pruebas.",
            "Una corrida invalida (puerto ocupado por una instancia previa) se detecto, se registro como DEF-05 y se repitio: el script ahora aborta si el puerto no esta libre."])
g.h(d, "Cuestionario (PRAC08)")
g.tabla(d, ["Pregunta", "Respuesta"], [
    ["a) Que variables se miden en las pruebas de performance?", "Tiempo de respuesta (media, mediana, percentiles p90/p95/p99, maximo), throughput (solicitudes/s), tasa de errores, usuarios concurrentes, y utilizacion de recursos (CPU, memoria, red, disco) del servidor; tambien latencia y bytes transferidos."],
    ["b) Protocolo para revisar y evaluar resultados de JMeter", "1) Verificar que la corrida es valida (entorno correcto, 0 errores de infraestructura, rampa completa). 2) Revisar el resumen: errores por transaccion y codigos. 3) Comparar percentiles con los umbrales. 4) Examinar la evolucion en el tiempo (graficos) y por fase. 5) Correlacionar con CPU/memoria del servidor. 6) Localizar el cuello de botella, mejorar y repetir en condiciones equivalentes. 7) Documentar limites de validez."],
    ["c) Otra herramienta de medicion de performance", "Gatling (escenarios como codigo Scala/Java, reportes HTML), k6 (JavaScript, orientada a CI), Locust (Python), LoadRunner/NeoLoad/WebLOAD (comerciales). Funcionalidad comun: generar carga virtual, medir tiempos, aserciones y reportes."],
    ["Es suficiente JMeter para probar rendimiento?", "Para generar y medir carga a nivel de protocolo, si (plantillas, aserciones, listeners, modo no grafico, reporte HTML). No reemplaza al monitoreo del servidor ni al perfilado del codigo: aqui hizo falta Get-Process y un microbenchmark para explicar la causa."],
], [4.6, 11.4], tam=8.5)
g.guardar(d, AQUI / "G08_Informe_Rendimiento.docx")
