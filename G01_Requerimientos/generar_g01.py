"""Genera los entregables de G01: ERS (estructura IEEE 830) e instrumentos de elicitacion."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402
import datos_proyecto as dp  # noqa: E402

SALIDA = Path(__file__).parent

# =====================================================================  ERS
d = g.nuevo("Especificacion de Requisitos del Software (ERS)", "Guia 1 - Requerimientos | Estructura de referencia: IEEE 830", "v1.0.0", "G01")
g.tabla(d, ["Control de version del documento", ""], [
    ["Version del documento", "1.1 (linea base BL-1.0.0 congelada)"],
    ["Historial", "0.1 Entregable 1 (propuesta, 24 RF + 16 RNF) -> 1.0 linea base de 10 RF + 5 RNF con criterios medibles -> 1.1 actualizada con CC-01 (RF-25)"],
    ["Repositorio", "SVN trunk/G01_Requerimientos (ver manifiesto de evidencias)"],
    ["Declaracion", "Referencia academica de estructura IEEE 830; no se declara conformidad normativa completa."],
], [5, 11])

g.h(d, "1. Introduccion")
g.h(d, "1.1 Proposito", 2)
g.p(d, "Especificar de forma verificable los requisitos de SaborPedidos, un sistema web para registrar, preparar, entregar y cobrar pedidos de un restaurante. "
       "El documento esta dirigido al equipo de desarrollo y evaluacion, al docente (validador del alcance) y al cliente de referencia (propietario del restaurante).")
g.h(d, "1.2 Alcance", 2)
g.p(d, "SaborPedidos atiende pedidos de consumo en salon asociados a mesas registradas. Permite autenticarse por rol, consultar mesas y menu, registrar pedidos con varios items, "
       "controlar su preparacion, confirmar entregas, cobrar en efectivo (cobro simulado, sin pasarela externa), cerrar el pedido, liberar la mesa y obtener reportes de ventas y auditoria.")
g.p(d, "Fuera de alcance (decision de alcance, no defecto): reparto a domicilio, geolocalizacion, pagos con tarjeta o billeteras, facturacion electronica, control de recetas e insumos, "
       "impresion fisica, multiples sucursales, aplicacion movil nativa, propinas, descuentos, pagos parciales y division de cuentas.")
g.h(d, "1.3 Definiciones", 2)
g.tabla(d, ["Termino", "Definicion"], [
    ["Pedido", "Orden de consumo asociada a una mesa, con detalles, total y estado."],
    ["Estados", "PENDIENTE -> EN_PREPARACION -> LISTO -> ENTREGADO -> CERRADO (orden estricto)."],
    ["Mesa libre / ocupada", "Una mesa tiene como maximo un pedido abierto (no CERRADO)."],
    ["Linea base (BL)", "Conjunto de requisitos congelado como contrato: 10 RF y 5 RNF."],
    ["RF / RNF", "Requisito funcional / no funcional."],
    ["P01, P02, P03", "Procesos de negocio: registro; preparacion y entrega; cobro y cierre."],
], [4, 12])
g.h(d, "1.4 Referencias", 2)
g.lista(d, [
    "Enunciado del Trabajo Final Integrador, Calidad de Software (UNSA, 2026).",
    "Guias de laboratorio PRAC01-PRAC09, Jesus Martin Silva Fernandez.",
    "IEEE Std 830-1998 (referencia academica de estructura).",
    "Entregable 1 del Grupo E: Propuesta del producto (catalogo de 24 RF y 16 RNF).",
])

g.h(d, "2. Descripcion general")
g.h(d, "2.1 Cliente, usuarios e interesados", 2)
g.tabla(d, ["Interesado", "Tipo", "Necesidad principal", "Interaccion con el sistema"], [
    ["Propietario / responsable del restaurante", "Cliente", "Visibilidad de la operacion y de las ventas", "Indirecta (reportes via administrador)"],
    ["Administrador", "Usuario (rol ADMIN)", "Configurar menu, mesas, usuarios y consultar reportes y auditoria", "Alta"],
    ["Mesero", "Usuario (rol MESERO)", "Registrar pedidos rapido y confirmar entregas", "Alta"],
    ["Cocina", "Usuario (rol COCINA)", "Lista clara de pedidos por preparar y marcar avance", "Alta"],
    ["Cajero", "Usuario (rol CAJERO)", "Cobrar pedidos entregados con importes correctos", "Alta"],
    ["Clientes del restaurante", "Beneficiario indirecto", "Atencion consistente", "Ninguna (no usan la interfaz)"],
    ["Docente", "Validador academico", "Alcance y evidencias verificables", "Revision"],
    ["Equipo de desarrollo (4 integrantes)", "Constructor", "Producto funcional dentro del calendario", "Todas"],
], [4.2, 3, 5.3, 3.5])
g.nota(d, "Declaracion sobre usuarios: el restaurante es una organizacion de REFERENCIA (hipotetica). Las tecnicas E-01 (entrevista) y Q-01 (cuestionario) se aplicaron el 24-11-2026 "
          "con los integrantes del equipo ACTUANDO los roles (usuarios REPRESENTADOS), no con usuarios reales del establecimiento; sus resultados no son datos de campo (ver seccion 9).", "aviso")

g.h(d, "2.2 Perspectiva y funciones del producto", 2)
g.p(d, "Aplicacion web monolitica por capas (Spring Boot, JPA, H2/PostgreSQL) con interfaz Thymeleaf y API REST. Funciones principales: autenticacion y autorizacion por rol; "
       "gestion de menu, mesas y usuarios; registro de pedidos (P01); preparacion y entrega (P02); cobro y cierre (P03); reportes, exportacion CSV y auditoria.")
g.h(d, "2.3 Contexto e interfaces", 2)
g.tabla(d, ["Interfaz", "Descripcion"], [
    ["Usuario", "Navegador moderno (Chrome 158 probado); pantallas por rol con identificadores estables para automatizacion."],
    ["Software", "JVM 17; base de datos H2 en archivo (demo/pruebas) o PostgreSQL (perfil 'postgres')."],
    ["Comunicacion", "HTTP/HTML y HTTP/JSON (API REST, HTTP Basic o sesion). Sin cifrado en el laboratorio local."],
    ["Servicios externos", "Ninguno. El cobro con dinero real esta SIMULADO: registro interno de efectivo."],
    ["Hardware", "Un equipo con navegador y red local hacia el servidor."],
], [3.5, 12.5])
g.h(d, "2.4 Supuestos y restricciones", 2)
g.lista(d, [
    "Supuesto: existe una lista inicial de productos, mesas y usuarios (datos de demostracion).",
    "Supuesto: cada mesa tiene como maximo un pedido abierto; un solo pago por pedido.",
    "Restriccion: Java + Maven; SVN obligatorio para configuracion; JUnit, JMeter y Selenium para pruebas.",
    "Restriccion: calendario academico (entrega final 2-12-2026); la linea base se congela tras la revision.",
    "Restriccion: contrasenas con hash; validaciones criticas siempre en el servidor.",
])

g.h(d, "3. Requisitos especificos")
g.h(d, "3.1 Linea base BL-1.0.0: 10 requisitos funcionales", 2)
g.p(d, f"Fuente de todos los RF: {dp.FUENTE}. Responsable de revision: analista (por rotacion). Estado: implementado y verificado (ver matriz de trazabilidad).")
base = [r for r in dp.RF if r[6]]
g.tabla(d, ["ID", "Requisito", "Descripcion", "Prior.", "Criterio de aceptacion (observable)", "Proceso", "Pruebas vinculadas"],
        [[r[0], r[1], r[2], r[3], r[4], r[5], r[7]] for r in base], [1.3, 2.3, 3.6, 1.0, 3.9, 1.3, 2.6], tam=8)
g.h(d, "3.2 Requisitos funcionales adicionales implementados (fuera de la linea base)", 2)
g.p(d, "Se implementan y prueban, pero no forman parte del contrato de 10 RF. RF-23 (categorias como entidad) NO se implementa: la categoria es un atributo de texto. "
       "RF-17 se verifica junto con RF-16 (mismo caso de uso y misma transaccion).")
extra = [r for r in dp.RF if not r[6]]
g.tabla(d, ["ID", "Requisito", "Prior.", "Criterio de aceptacion", "Estado", "Pruebas"],
        [[r[0], r[1], r[3], r[4], "No implementado" if "NO IMPL" in r[7] else "Implementado", r[7]] for r in extra],
        [1.3, 3.0, 1.0, 5.2, 2.0, 3.5], tam=8)

g.h(d, "3.3 Requisitos no funcionales con indicadores medibles", 2)
g.p(d, "Linea base: RNF-01, RNF-02, RNF-03, RNF-05 y RNF-09. Los demas se documentan con su indicador y se verifican segun disponibilidad de evidencia (columna Estado).")
g.tabla(d, ["ID", "Atributo", "Indicador medible / umbral", "Evidencia prevista", "Linea base"],
        [[r[0], r[1], r[2], r[3], "SI" if r[4] else "no"] for r in dp.RNF], [1.4, 2.5, 6.2, 4.7, 1.2], tam=8)
g.nota(d, "Los umbrales son metas academicas propuestas (enunciado y Entregable 1); no son resultados. El p95 se interpreta como: al menos el 95 % de las observaciones esta en o por debajo del limite. "
          "Un rechazo correcto por datos invalidos (4xx esperado) no se cuenta como error de infraestructura en G08.", "aviso")

g.h(d, "4. Conflictos de requisitos y su resolucion")
g.tabla(d, ["ID", "Conflicto", "Requisitos", "Resolucion (decision de negocio)", "Impacto en criterios"], [
    ["C-01", "El mesero podria editar un pedido ya iniciado, pero cocina necesita estabilidad del detalle.", "RF-08 vs RF-12",
     "El detalle NO se edita despues de crear el pedido. Un error del mesero se corrige anulando un pedido aun PENDIENTE (solicitud de cambio CC-01).",
     "RF-12 solo actua sobre PENDIENTE; ver RF-25 (anulacion)."],
    ["C-02", "Seguridad (hash BCrypt por cada solicitud autenticada) vs rendimiento (p95 <= 2 s).", "RNF-14 vs RNF-01",
     "Se mantiene BCrypt (no se reduce el factor de costo); se mide en G08 y se trata el cuello de botella sin debilitar la seguridad.",
     "RNF-01 se evalua con la autenticacion activa."],
    ["C-03", "Confirmacion extra antes de cobrar (menos errores) vs rapidez de caja (usabilidad).", "RF-16 vs RNF-04",
     "Se rechaza la confirmacion extra (CC-02): el monto insuficiente y el pago unico ya previenen el error.", "Ninguno (cambio rechazado)."],
    ["C-04", "Un solo pago por pedido y sin propinas vs necesidades reales de un restaurante.", "RF-16 vs alcance",
     "Se mantiene el alcance acotado del Entregable 1; propinas y pagos parciales quedan como evolucion futura.", "Ninguno."],
    ["C-05", "Propinas, pagos partidos y descuentos son frecuentes para el cajero (Q-01 #10: 5/5) pero poco relevantes para cocina y mesero (1 y 3); el alcance los excluye.", "RF-16 vs alcance (elicitacion)",
     "Se mantiene la exclusion en v1.0.0 (riesgo de alcance y de plazo); se registra como evolucion prioritaria v1.1 (RC-03). La necesidad es de UN rol y se contradice entre roles.", "Ninguno en v1.0.0."],
    ["C-06", "El administrador espera registrar un pedido en <= 1 minuto (E-01 P4) y RNF-04 admite 2 minutos para tres productos.", "RNF-04 vs elicitacion",
     "Se propone endurecer RNF-04 a <= 1 minuto para tres productos; NO se midio con usuarios (queda pendiente la prueba de usabilidad).", "RNF-04 (no linea base)."],
    ["C-07", "Los cambios a pedidos ya enviados son frecuentes (mesero P4) y C-01 impide editar el detalle; CC-01 solo anula pedidos PENDIENTES.", "RF-08/RF-25 vs elicitacion",
     "Se mantiene C-01: la correccion de un pedido pendiente es anular y registrar otro; la modificacion trazable de pedidos en preparacion se registra como candidato RC-06.", "Ninguno en v1.0.0."],
], [1.1, 4.4, 2.1, 5.4, 3.0], tam=8)

g.h(d, "5. Cronograma y plan de horas")
import generar_cronograma as cr  # noqa: E402  (regenera el Gantt y el libro de horas)
g.imagen(d, SALIDA / "png" / "cronograma.png", 16.5, "Figura 1. Diagrama de Gantt planificado (fuente editable: cronograma_gantt.puml). Hitos: 11-11, 25-11 y 02-12-2026.")
g.p(d, "Distribucion de horas PLANIFICADAS por integrante (lider de cada tarea segun la rotacion de roles de la seccion 6):")
filas_h = [[t[0], t[1], f"{t[2][5:]} a {t[3][5:]}", t[4]] + t[5] + [sum(t[5]), t[7]] for t in cr.T]
tot = [sum(t[5][i] for t in cr.T) for i in range(4)]
filas_h.append(["", "TOTAL", "", ""] + tot + [sum(tot), ""])
g.tabla(d, ["ID", "Tarea", "Periodo", "Lider", "R. Chambi", "D. Chura", "G. Martell", "M. Soncco", "Total", "Estado 23-11"], filas_h,
        [0.9, 5.3, 1.7, 1.6, 1, 1, 1, 1, 0.9, 2.3], tam=7)
g.nota(d, "Las horas son el PLAN, no horas trabajadas; las horas reales se registran en G01_Cronograma_y_Horas.xlsx (hoja Horas_reales_registro) y se confrontan con la estimacion de G04. "
          "Las fechas de los hitos provienen del enunciado; confirmar con el docente si fueron reprogramadas.", "aviso")

g.h(d, "6. Organigrama y roles")
g.p(d, "Cada integrante asume y documenta los cuatro roles (analista, desarrollador, responsable de configuracion y evaluador de calidad). Se propone la siguiente rotacion por bloque de guias.")
rot = [
    ["G01-G02 (requisitos y cambios)", "Rommel Chambi", "Daniel Chura", "Gabriela Martell", "Max Soncco"],
    ["G03-G04 (diseno y estimacion)", "Max Soncco", "Rommel Chambi", "Daniel Chura", "Gabriela Martell"],
    ["G05-G06 (configuracion y riesgos)", "Gabriela Martell", "Max Soncco", "Rommel Chambi", "Daniel Chura"],
    ["G07-G09 (pruebas y calidad)", "Daniel Chura", "Gabriela Martell", "Max Soncco", "Rommel Chambi"],
]
g.tabla(d, ["Bloque", "Analista", "Desarrollador", "Resp. configuracion", "Evaluador de calidad"], rot, [4.6, 2.8, 2.8, 2.9, 2.9])
g.nota(d, "PROPUESTA de asignacion: el equipo debe confirmarla o corregirla en un acta. Las cuentas del repositorio SVN usan los NOMBRES DE ROL (analista, desarrollador, configurador, evaluador), "
          "no personas, para no atribuir autoria individual que el equipo no haya confirmado.", "pendiente")

g.h(d, "7. Comparacion de herramientas de requisitos (>= 2 opciones)")
g.tabla(d, ["Criterio", "Registro en Excel/CSV versionado (elegida)", "OSMRT / REM (alternativa de la guia)", "Gestor de incidencias (GitHub Issues / Jira)"], [
    ["Instalacion", "Ninguna", "Aplicacion de escritorio; REM requiere instalacion/licencia", "Cuenta en la plataforma"],
    ["Trazabilidad ID-estado-responsable", "Columnas propias; formulas de reporte", "Nativa", "Etiquetas y estados"],
    ["Historial de transiciones", "Hoja de historial con fecha, responsable y evidencia", "Nativo", "Nativo"],
    ["Exportacion", "XLSX/CSV directa", "Formatos propios", "CSV/API"],
    ["Versionado en SVN", "Si (archivo)", "Parcial", "No (externo a SVN)"],
    ["Riesgo", "Disciplina manual", "Disponibilidad/compatibilidad de la herramienta", "Dependencia de plataforma"],
], [3.4, 4.2, 4.2, 4.2], tam=8.5)
g.nota(d, "La guia admite 'un gestor de incidencias equivalente'. Se eligio un registro en Excel versionado en SVN; la equivalencia debe ser VALIDADA por el docente. "
          "OSMRT/REM no se instalaron (alternativa solo comparada).", "pendiente")

g.h(d, "8. Revision de la ERS: claridad, consistencia, completitud y verificabilidad")
n_rf = len(dp.RF)
con_criterio = sum(1 for r in dp.RF if r[4])
con_prueba = sum(1 for r in dp.RF if r[7] and "NO IMPL" not in r[7])
g.tabla(d, ["Criterio", "Verificacion realizada", "Resultado"], [
    ["Claridad", "Cada RF tiene una sola accion principal y un verbo observable; sin terminos ambiguos ('rapido', 'facil') sin umbral.", "Cumple"],
    ["Consistencia", "Estados y roles se usan igual en ERS, SDD, codigo y pruebas (MaquinaEstados es la fuente unica).", "Cumple"],
    ["Completitud", f"{n_rf} RF y {len(dp.RNF)} RNF identificados; linea base de {len(dp.BASELINE_RF)} RF y {len(dp.BASELINE_RNF)} RNF; {con_criterio}/{n_rf} RF con criterio de aceptacion.", "Cumple"],
    ["Verificabilidad", f"{con_prueba}/{n_rf} RF vinculados a al menos una prueba automatizada (RF-23 no implementado). Todos los RNF base tienen indicador numerico.", "Cumple (RF-23 excluido)"],
    ["Elicitacion (dos tecnicas)", "E-01 y Q-01 aplicadas el 24-11-2026 con 4 usuarios REPRESENTADOS; la observacion O-01 no se realizo; sin datos de campo reales.", "Cumple con observacion"],
    ["Fuente por requisito", "Los RF citan el Entregable 1 y, cuando existe, la respuesta de elicitacion que los respalda (seccion 9.4); RF-03, RF-05, RF-09, RF-20, RF-21, RF-22 y RF-23 no tienen respaldo directo.", "Parcial"],
], [3.3, 9.7, 3.0], tam=8.5)

import elicitacion as el  # noqa: E402
ED = el.cargar()
PR = el.promedios(ED)
g.h(d, "9. Resultado de las tecnicas de elicitacion")
g.p(d, "Tecnicas aplicadas el 24-11-2026: entrevista semiestructurada (E-01) y cuestionario de necesidades (Q-01), es decir, dos tecnicas como exige la guia. La observacion guiada (O-01) NO se realizo "
       "(no hubo servicio real ni simulado). Instrumentos originales llenados: G01_Instrumentos_Elicitacion_<Rol>_<Participante>.docx.")
g.nota(d, "DECLARACION: los cuatro participantes son USUARIOS REPRESENTADOS (companeros del equipo que actuan el rol y responden con sus propias palabras). No son usuarios reales del establecimiento; "
          "los resultados orientan y confirman requisitos, pero no constituyen datos de campo ni estadistica. El tamano (n=4, uno por rol) solo permite conclusiones exploratorias.", "aviso")
g.h(d, "9.1 Participantes", 2)
g.tabla(d, ["Rol representado", "Participante", "Entrevistador", "Fecha", "Tipo"],
        [[x["rol"], x["participante"], x["entrevistador"], x["fecha"], x["tipo"]] for x in ED], [3.2, 4.6, 4.6, 1.8, 1.8], tam=8.5)
g.p(d, "Escenario representado: " + ED[0]["establecimiento"] + ".")
g.h(d, "9.2 Entrevista E-01: respuestas registradas", 2)
for x in ED:
    g.p(d, f"{x['rol']} ({x['participante']})", negrita=True)
    g.tabla(d, ["#", "Pregunta", "Respuesta", "Requisito relacionado"], [[r[0], r[1], r[2], r[3]] for r in x["entrevista"]], [0.7, 4.2, 7.6, 3.5], tam=7.5)
g.h(d, "9.3 Cuestionario Q-01: importancia de cada necesidad (1 a 5)", 2)
filas = []
for k in range(1, 11):
    prom, notas, nec = PR[k]
    filas.append([k, nec] + [n if n else "-" for n in notas] + [prom])
g.tabla(d, ["#", "Necesidad"] + [x["rol"] for x in ED] + ["Promedio"], filas, [0.7, 6.2, 2.1, 1.7, 1.7, 1.7, 1.8], tam=8)
top = sorted(PR.items(), key=lambda kv: -kv[1][0])
g.p(d, f"Lectura: la necesidad mas importante en promedio es '{top[0][1][2]}' ({top[0][1][0]}/5), respaldo independiente de la solicitud de cambio CC-01, "
       f"seguida de '{top[1][1][2]}' ({top[1][1][0]}/5). La menos importante es '{top[-1][1][2]}' ({top[-1][1][0]}/5). Hay dispersion fuerte en propinas/pagos parciales (de 1 a 5) y en reportes: la importancia depende del rol.")
g.h(d, "9.4 Hallazgos y efecto sobre los requisitos", 2)
filas = []
for x in ED:
    for h in x["hallazgos"]:
        filas.append([x["rol"], h[0], h[1], h[2], h[3]])
g.tabla(d, ["Rol", "Hallazgo", "Fuente", "Requisito afectado", "Accion"], filas, [1.9, 5.6, 2.6, 3.6, 1.6], tam=7.5)
g.p(d, "Respaldo de elicitacion de los requisitos de la linea base y adicionales", negrita=True)
g.tabla(d, ["Requisito", "Respaldo en la elicitacion"], [
    ["RF-02 Autorizacion", "Cajero Q-01 #4 (5/5): el cajero no debe alterar el detalle; Administrador E-01 P1: solo el administrador cambia precios y productos."],
    ["RF-04 Menu / RF-07", "Administrador E-01 P1."], ["RF-06 Disponibilidad de mesas", "Mesero E-01 P3 y Q-01 #1 (5/5): dos meseros atienden la misma mesa por no ver su estado."],
    ["RF-08 Creacion de pedidos", "Mesero E-01 P1 y P2 (errores al anotar a mano)."], ["RF-10 Calculo de importes", "Cajero E-01 P1, P2 y Q-01 #2 (5/5): el calculo manual genera descuadres."],
    ["RF-12 / RF-13 Cocina", "Cocina E-01 P1 y P4; Q-01 #3 (5/5): cola de pendientes por orden de llegada y aviso de listo."], ["RF-14 Entrega", "Mesero E-01 P5: ver cuando esta listo sin ir a cocina."],
    ["RF-16 / RF-17 Cobro", "Cajero E-01 P1-P4."], ["RF-18 Reporte de ventas", "Administrador E-01 P2 y Q-01 #6 (5/5); Cajero E-01 P4."],
    ["RF-19 / RF-24 Historial y auditoria", "Administrador E-01 P3 y Q-01 #8 (5/5): auditar anulaciones, descuentos y quien cambio cada estado."],
    ["RF-25 Anulacion (CC-01)", "Mesero E-01 P2 y P4; Q-01 #9: promedio 4.5/5, la necesidad mas valorada del cuestionario."],
    ["RF-22 Exportar CSV", "Q-01 #7: promedio 2.25/5, baja prioridad (Administrador: 'util, pero no urgente')."],
], [5, 11], tam=8)
g.h(d, "9.5 Requisitos candidatos surgidos de la elicitacion (NO implementados en v1.0.0)", 2)
g.p(d, "Se registran para el analisis de cambios; no entran en la linea base ni en la version v1.0.0 (codigo congelado). Prioridad segun lo dicho y el promedio del cuestionario.")
g.tabla(d, ["ID", "Candidato", "Origen", "Prioridad propuesta", "Situacion respecto de v1.0.0"], [
    ["RC-01", "Campo de observaciones por producto del pedido (sin aji, punto de coccion)", "Cocina P2; Mesero P2", "Alta", "No existe; candidato a v1.1"],
    ["RC-02", "Mostrar la hora de ingreso del pedido en cocina y sala", "Cocina P2; Mesero P5", "Alta", "El orden es cronologico pero la hora no se muestra en pantalla"],
    ["RC-03", "Propinas, pagos partidos y descuentos autorizados", "Cajero P3, Q-01 #10; Admin Q-01 #10", "Media (depende del rol)", "Excluido del alcance (C-05)"],
    ["RC-04", "Forma de pago por cuenta (efectivo, Yape/Plin, tarjeta) y reporte de cierre de turno por forma de pago", "Cajero P4", "Media", "Excluido: no hay pagos con tarjeta ni billeteras"],
    ["RC-05", "Marcar producto agotado desde cocina para que no se pida mas", "Cocina P3", "Media", "Parcial: el administrador puede desactivar productos (RF-04), cocina no"],
    ["RC-06", "Modificacion trazable de pedidos ya en preparacion", "Mesero P4", "Media", "No existe (decision C-01/C-07); solo se anulan pedidos PENDIENTES (CC-01)"],
    ["RC-07", "Indicadores: platos mas vendidos y ventas por mesero", "Administrador P2", "Baja", "El reporte actual es total por fechas"],
    ["RC-08", "Aviso automatico de pedido listo a sala", "Cocina P4; Mesero P5", "Media", "El estado se ve al refrescar la pantalla"],
], [1.2, 6, 3.2, 2.2, 3.4], tam=7.5)
g.h(d, "9.6 Limitaciones de la elicitacion", 2)
g.lista(d, ["Usuarios representados, no reales; un participante por rol; entrevistador y entrevistado pertenecen al mismo equipo (sesgo de confirmacion).",
            "Sin observacion O-01: no se midieron tiempos ni errores reales de un servicio.",
            "Ninguna de estas respuestas se uso para disenar la linea base (ya estaba definida por el Entregable 1); sirven para confirmar, priorizar y detectar evolucion."])

g.guardar(d, SALIDA / "G01_ERS_SaborPedidos.docx")

# =====================================================================  Instrumentos
d = g.nuevo("Instrumentos de elicitacion de requisitos", "G01 - Entrevista (E-01) y cuestionario (Q-01)", "v1.0.0", "G01")
g.nota(d, "Plantilla lista para aplicar. Las casillas de resultados estan VACIAS a proposito. Indicar si cada participante es usuario real o representado.", "pendiente")
g.h(d, "Instrumento E-01: entrevista semiestructurada (30 min)")
g.tabla(d, ["Dato", "Valor"], [["Fecha", ""], ["Entrevistador", ""], ["Participante / cargo", ""], ["Tipo de participante", "[ ] usuario real   [ ] usuario representado"], ["Establecimiento", ""]], [4, 12])
preg = [
    ("Mesero", ["Cuenta como toma hoy un pedido, paso a paso.", "Que errores ocurren al anotar o al llevar la comanda a cocina?", "Cuando una mesa esta 'ocupada' y como se entera?",
                "Cada cuanto cambia un pedido ya enviado a cocina? Que hace en ese caso?", "Que informacion necesita ver para saber si un pedido esta listo?"]),
    ("Cocina", ["Como recibe hoy los pedidos y en que orden los prepara?", "Que datos del pedido necesita ver (mesa, productos, hora)?", "Que pasa si un producto se acabo?",
                "Como avisa que un pedido esta listo?"]),
    ("Cajero", ["Como calcula hoy el total de una cuenta?", "Que diferencias ha visto entre lo consumido y lo cobrado?", "Acepta pagos parciales, propinas o descuentos con frecuencia?",
                "Que reporte necesita al cerrar el turno?"]),
    ("Administrador / propietario", ["Quien cambia precios y productos y con que frecuencia?", "Que ventas o indicadores revisa y cada cuanto?", "Que acciones del personal desea poder auditar?",
                                      "Que tiempo es aceptable para registrar un pedido?"]),
]
for rol, qs in preg:
    g.h(d, f"Guia para: {rol}", 2)
    g.tabla(d, ["#", "Pregunta", "Respuesta (registrar)", "Requisito relacionado"], [[i + 1, q, "", ""] for i, q in enumerate(qs)], [0.8, 7.2, 5.5, 2.5])
g.h(d, "Instrumento Q-01: cuestionario de observacion y necesidades (5 min)")
g.p(d, "Escala: 1 = nada importante ... 5 = indispensable.")
items = ["Ver que mesas estan libres", "Que el sistema calcule el total", "Que cocina vea solo los pedidos pendientes", "Que el cajero no pueda cambiar el detalle del pedido",
         "Impedir dos pedidos abiertos en la misma mesa", "Reporte de ventas por fecha", "Exportar ventas a CSV", "Historial de quien cambio cada estado",
         "Anular un pedido equivocado antes de que cocina lo empiece", "Registrar propinas y pagos parciales"]
g.tabla(d, ["#", "Necesidad", "1", "2", "3", "4", "5", "Comentario"], [[i + 1, t, "", "", "", "", "", ""] for i, t in enumerate(items)], [0.8, 7, 0.8, 0.8, 0.8, 0.8, 0.8, 3.7])
g.h(d, "Observacion guiada (O-01)")
g.tabla(d, ["Aspecto observado", "Anotacion"], [["Tiempo desde que el cliente pide hasta que la comanda llega a cocina", ""], ["Errores o rehacer pedidos", ""],
                                              ["Como se comunican cocina y sala", ""], ["Como se calcula y cobra la cuenta", ""]], [8, 8])
g.h(d, "Matriz de resultados (completar)")
g.tabla(d, ["Hallazgo", "Instrumento", "Requisito afectado", "Accion (nuevo/cambia/confirma)"], [["", "", "", ""]] * 4, [6, 3, 3, 4])
g.guardar(d, SALIDA / "G01_Instrumentos_Elicitacion.docx")
