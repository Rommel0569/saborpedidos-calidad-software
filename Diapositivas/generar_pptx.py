"""Diapositivas del SEGUNDO ENTREGABLE (G01 a G09). 16:9, logos UNSA y Sistemas, integrantes y docente."""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

AQUI = Path(__file__).parent
RAIZ = AQUI.parent
IMG = AQUI / "img"
GUINDA, AZUL, GRIS, CLARO, BLANCO = RGBColor(0x7A, 0x14, 0x24), RGBColor(0x1F, 0x38, 0x64), RGBColor(0x55, 0x5F, 0x73), RGBColor(0xF3, 0xF5, 0xF9), RGBColor(0xFF, 0xFF, 0xFF)
VERDE, AMBAR = RGBColor(0x2E, 0x8B, 0x57), RGBColor(0xC9, 0x87, 0x1B)
G03 = RAIZ / "G03_Analisis"
CAP = RAIZ / "G09_Calidad_Selenium" / "capturas_manual"
RES = RAIZ / "G08_Rendimiento" / "resultados"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
VACIA = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height
n_slide = [0]


def texto(sl, x, y, w, h, contenido, tam=18, color=GRIS, negrita=False, alinea=PP_ALIGN.LEFT, ancla=MSO_ANCHOR.TOP):
    tb = sl.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancla
    tf.margin_left = tf.margin_right = Inches(0.08)
    lineas = contenido if isinstance(contenido, list) else [contenido]
    for i, l in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinea
        r = p.add_run()
        r.text = l
        r.font.size = Pt(tam)
        r.font.bold = negrita
        r.font.color.rgb = color
        r.font.name = "Calibri"
    return tb


def vinetas(sl, x, y, w, h, items, tam=17, color=GRIS, espacio=6):
    tb = sl.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(espacio)
        r = p.add_run()
        r.text = "• " + it
        r.font.size = Pt(tam)
        r.font.color.rgb = color
        r.font.name = "Calibri"
    return tb


def imagen(sl, ruta, x, y, w, h, centrar=True):
    """Coloca la imagen dentro del recuadro conservando proporcion."""
    ruta = Path(ruta)
    if not ruta.exists():
        texto(sl, x, y, w, h, f"[falta imagen {ruta.name}]", 12)
        return
    iw, ih = Image.open(ruta).size
    esc = min(w / iw, h / ih)
    pw, ph = int(iw * esc), int(ih * esc)
    px, py = x + (w - pw) // 2 if centrar else x, y + (h - ph) // 2 if centrar else y
    sl.shapes.add_picture(str(ruta), px, py, pw, ph)


def tarjeta(sl, x, y, w, h, titulo, valor, color=GUINDA):
    r = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    r.fill.solid()
    r.fill.fore_color.rgb = CLARO
    r.line.color.rgb = RGBColor(0xD5, 0xDA, 0xE5)
    r.adjustments[0] = 0.12
    texto(sl, x, y + Inches(0.05), w, Inches(0.7), valor, 30, color, True, PP_ALIGN.CENTER)
    texto(sl, x, y + Inches(0.78), w, h - Inches(0.8), titulo, 13, GRIS, False, PP_ALIGN.CENTER)


def diapositiva(titulo, subtitulo=None, notas=""):
    sl = prs.slides.add_slide(VACIA)
    n_slide[0] += 1
    barra = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(1.05))
    barra.fill.solid()
    barra.fill.fore_color.rgb = BLANCO
    barra.line.fill.background()
    linea = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(1.05), W, Inches(0.07))
    linea.fill.solid()
    linea.fill.fore_color.rgb = GUINDA
    linea.line.fill.background()
    imagen(sl, IMG / "logo_unsa.png", Inches(0.25), Inches(0.1), Inches(0.75), Inches(0.88))
    imagen(sl, IMG / "logo_sistemas.png", W - Inches(1.95), Inches(0.12), Inches(1.7), Inches(0.82))
    texto(sl, Inches(1.15), Inches(0.1), W - Inches(3.3), Inches(0.6), titulo, 28, GUINDA, True, ancla=MSO_ANCHOR.MIDDLE)
    if subtitulo:
        texto(sl, Inches(1.15), Inches(0.64), W - Inches(3.3), Inches(0.38), subtitulo, 14, GRIS)
    pie = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, H - Inches(0.36), W, Inches(0.36))
    pie.fill.solid()
    pie.fill.fore_color.rgb = AZUL
    pie.line.fill.background()
    texto(sl, Inches(0.3), H - Inches(0.36), Inches(10), Inches(0.36), "Calidad de Software · Grupo E · Segundo entregable · 25-11-2026", 11, BLANCO, ancla=MSO_ANCHOR.MIDDLE)
    texto(sl, W - Inches(1.2), H - Inches(0.36), Inches(0.9), Inches(0.36), str(n_slide[0]), 11, BLANCO, alinea=PP_ALIGN.RIGHT, ancla=MSO_ANCHOR.MIDDLE)
    if notas:
        sl.notes_slide.notes_text_frame.text = notas
    return sl


Y0 = Inches(1.35)       # inicio del contenido
HC = Inches(5.65)       # alto util
INT = ["Chambi Velasquez Rommel Abraham", "Chura Monroy Daniel Wilston", "Martell Villanueva Gabriela Vanessa", "Soncco Mamani Max Junior"]

# ============================================================ 1. portada
sl = prs.slides.add_slide(VACIA)
n_slide[0] += 1
fondo = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
fondo.fill.solid()
fondo.fill.fore_color.rgb = BLANCO
fondo.line.fill.background()
izq = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(4.4), H)
izq.fill.solid()
izq.fill.fore_color.rgb = GUINDA
izq.line.fill.background()
panel = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.9), Inches(1.0), Inches(2.6), Inches(2.6))
panel.fill.solid()
panel.fill.fore_color.rgb = BLANCO
panel.line.fill.background()
imagen(sl, IMG / "logo_unsa.png", Inches(1.35), Inches(1.3), Inches(1.7), Inches(2.0))
panel2 = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(4.2), Inches(3.3), Inches(1.45))
panel2.fill.solid()
panel2.fill.fore_color.rgb = BLANCO
panel2.line.fill.background()
imagen(sl, IMG / "logo_sistemas.png", Inches(0.7), Inches(4.3), Inches(3.0), Inches(1.25))
texto(sl, Inches(0.3), Inches(5.95), Inches(3.9), Inches(1.2), ["UNIVERSIDAD NACIONAL DE SAN AGUSTÍN", "Facultad de Ingeniería de Producción y Servicios", "Escuela Profesional de Ingeniería de Sistemas"], 12, BLANCO, True, PP_ALIGN.CENTER)
texto(sl, Inches(4.8), Inches(0.9), Inches(8.2), Inches(0.5), "CALIDAD DE SOFTWARE · LABORATORIO · GRUPO E", 16, GRIS, True)
texto(sl, Inches(4.8), Inches(1.5), Inches(8.2), Inches(1.7), ["SaborPedidos", "Sistema web de gestión de pedidos para restaurantes"], 40, GUINDA, True)
sl.shapes[-1].text_frame.paragraphs[1].runs[0].font.size = Pt(24)
sl.shapes[-1].text_frame.paragraphs[1].runs[0].font.color.rgb = AZUL
texto(sl, Inches(4.8), Inches(3.3), Inches(8.2), Inches(0.5), "Segundo entregable: aplicación de las guías G01 a G09 al producto", 20, AZUL, True)
texto(sl, Inches(4.8), Inches(4.0), Inches(8.2), Inches(0.4), "Integrantes", 15, GRIS, True)
texto(sl, Inches(4.8), Inches(4.4), Inches(8.2), Inches(1.5), INT, 17, AZUL)
texto(sl, Inches(4.8), Inches(5.95), Inches(8.2), Inches(0.4), "Docente: Ing. José Rafael Delgado Bastidas", 17, GUINDA, True)
texto(sl, Inches(4.8), Inches(6.45), Inches(8.2), Inches(0.4), "Arequipa – Perú · 25 de noviembre de 2026", 14, GRIS)
sl.notes_slide.notes_text_frame.text = "Presentar al grupo y el alcance: el segundo entregable muestra el trabajo de las nueve guías sobre un mismo producto funcional."

# ============================================================ 2. alcance del entregable
sl = diapositiva("¿Qué contiene este segundo entregable?", "Las nueve guías aplicadas al mismo producto, con evidencia verificable")
filas = [("G01", "Requerimientos", "ERS: 25 RF y 16 RNF; línea base 10 RF + 5 RNF; entrevista y cuestionario"), ("G02", "Proceso de requerimientos", "Flujo, 6 requisitos con historial, CC-01 aprobada y CC-02 rechazada"),
         ("G03", "Análisis de sistemas", "SDD, 9 diagramas UML y 6 mockups"), ("G04", "Dimensionamiento", "128 PF-NESMA, 91 CFP y COCOMO; costos para 1 y 3 personas"),
         ("G05", "Gestión de configuración", "SVN: 25 revisiones, rama, conflicto, etiqueta v1.0.0, recuperación"), ("G06", "Gestión de riesgos", "MAGERIT: 8 activos, 10 escenarios, 6 controles verificados"),
         ("G07", "Pruebas unitarias", "73 pruebas JUnit, cobertura 100 % y defecto controlado"), ("G08", "Pruebas de rendimiento", "JMeter: 4 escenarios, 0 % de errores y mejora medida"),
         ("G09", "Gestión de calidad", "Selenium: 12 escenarios en Chrome y Edge y dictamen")]
y = Y0
for cod, nom, det in filas:
    c = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), y, Inches(0.9), Inches(0.5))
    c.fill.solid()
    c.fill.fore_color.rgb = GUINDA
    c.line.fill.background()
    texto(sl, Inches(0.5), y, Inches(0.9), Inches(0.5), cod, 17, BLANCO, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    texto(sl, Inches(1.55), y, Inches(3.6), Inches(0.5), nom, 18, AZUL, True, ancla=MSO_ANCHOR.MIDDLE)
    texto(sl, Inches(5.1), y, Inches(7.8), Inches(0.5), det, 16, GRIS, ancla=MSO_ANCHOR.MIDDLE)
    y += Inches(0.6)
sl.notes_slide.notes_text_frame.text = "Esta diapositiva es el mapa de la presentación. Cada guía tiene su carpeta con informe, fuentes editables y evidencias."

# ============================================================ 3. producto
sl = diapositiva("El producto: SaborPedidos", "Problema, usuarios y alcance")
vinetas(sl, Inches(0.5), Y0, Inches(5.6), HC, [
    "Problema: pedidos en papel o dictados; comandas perdidas, cobros que no cuadran y sin historial.",
    "Solución: aplicación web que registra el pedido por mesa, lo envía a cocina, controla su preparación, cobra y cierra.",
    "4 roles: mesero, cocina, cajero y administrador.",
    "Spring Boot 3.3.5 · Java 17 · H2/PostgreSQL · Thymeleaf",
    "Fuera de alcance: domicilio, tarjetas, facturación electrónica, propinas y pagos parciales.",
    "Restaurante de referencia (sin datos de campo)."], 17)
imagen(sl, CAP / "02_mesero_tablero.png", Inches(6.3), Y0, Inches(6.6), HC)
sl.notes_slide.notes_text_frame.text = "Pantalla real del mesero: mesas libres/ocupadas y pedidos en curso."

# ============================================================ 4. procesos
sl = diapositiva("Los tres procesos de negocio", "P01 Registro · P02 Preparación y entrega · P03 Cobro y cierre")
imagen(sl, IMG / "g_flujo.png", Inches(0.4), Y0, Inches(12.5), Inches(3.5))
vinetas(sl, Inches(0.5), Inches(5.0), Inches(12.3), Inches(2.0), [
    "P01: el mesero registra; el servidor valida productos, cantidades y mesa, y calcula el total con BigDecimal.",
    "P02: cocina inicia y termina; el mesero entrega. Cada transición se valida por estado y por rol.",
    "P03: el cajero cobra; pago, cierre y liberación de mesa ocurren en una sola transacción.",
    "Si una regla se viola, no se guarda nada y se muestra el motivo."], 16, espacio=4)
sl.notes_slide.notes_text_frame.text = "El diagrama de actividad con carriles completo está en el SDD (G03). Aquí se resume: tres procesos, cuatro roles."

# ============================================================ 5. G01 ERS
sl = diapositiva("G01 · Requerimientos: ERS verificable", "Referencia de estructura: IEEE 830")
tarjeta(sl, Inches(0.5), Y0, Inches(2.9), Inches(1.5), "requisitos funcionales documentados", "25")
tarjeta(sl, Inches(3.6), Y0, Inches(2.9), Inches(1.5), "requisitos no funcionales medibles", "16")
tarjeta(sl, Inches(6.7), Y0, Inches(2.9), Inches(1.5), "RF de la línea base", "10")
tarjeta(sl, Inches(9.8), Y0, Inches(2.9), Inches(1.5), "RNF de la línea base", "5")
vinetas(sl, Inches(0.5), Inches(3.1), Inches(12.3), Inches(3.8), [
    "Cada RF tiene criterio de aceptación observable y una prueba automatizada vinculada (24 de 25; RF-23 no se implementó).",
    "Línea base: RF-01, 02, 08, 09, 10, 12, 14, 15, 16 y 18 · RNF-01 (rendimiento), 02 (seguridad), 03 (persistencia), 05 (cobertura) y 09 (precisión monetaria).",
    "Conflictos resueltos y registrados (C-01 a C-07): por ejemplo, editar un pedido vs estabilidad para cocina → se anula si sigue pendiente (CC-01).",
    "Interesados, supuestos, restricciones, cronograma (Gantt), roles y lista de revisión: claridad, consistencia, completitud y verificabilidad."], 17)
sl.notes_slide.notes_text_frame.text = "Línea base: 10 RF y 5 RNF. Los demás se implementan y prueban pero no forman parte del contrato."

sl = diapositiva("G01 · Cronograma y organización del equipo", "Gantt planificado y rotación de roles")
imagen(sl, RAIZ / "G01_Requerimientos" / "png" / "cronograma.png", Inches(0.3), Y0, Inches(12.7), Inches(3.9))
vinetas(sl, Inches(0.5), Inches(5.35), Inches(12.3), Inches(1.7), [
    "223 h planificadas: Chambi 61 · Chura 56 · Martell 53 · Soncco 53. Hitos: 11-11, 25-11 y 2-12-2026. Las horas reales se registran en el libro de horas.",
    "Cada integrante rota entre analista, desarrollador, responsable de configuración y evaluador de calidad por bloque de guías (G01-02, G03-04, G05-06 y G07-09).",
    "Las cuentas del repositorio SVN usan nombres de rol, no de persona."], 15, espacio=4)
sl.notes_slide.notes_text_frame.text = "El Gantt tiene fuente editable (PlantUML) y un libro Excel con el plan de horas por persona."

# ============================================================ 6. G01 elicitacion
sl = diapositiva("G01 · Elicitación con usuarios representados", "Entrevista E-01 y cuestionario Q-01 del 24-11-2026")
imagen(sl, IMG / "g_q01.png", Inches(0.3), Y0, Inches(7.3), HC)
vinetas(sl, Inches(7.8), Y0, Inches(5.2), HC, [
    "4 participantes que representan los roles (no son usuarios reales): lo declaramos.",
    "La necesidad más valorada: anular un pedido equivocado (4.5/5). Respalda CC-01.",
    "Hallazgos fuera de la v1.0.0: propinas y pagos partidos, observaciones por producto, hora visible, aviso automático.",
    "Se registran como candidatos RC-01 a RC-08 para una v1.1.",
    "No se hizo la observación O-01."], 16)
sl.notes_slide.notes_text_frame.text = "Importante: son usuarios representados. La elicitación confirma y prioriza; no es evidencia de campo."

# ============================================================ 7. G02
sl = diapositiva("G02 · Proceso de requerimientos y cambios", "Flujo registrado → analizado → aprobado → implementado → verificado → cerrado")
imagen(sl, RAIZ / "G02_Proceso_Requerimientos" / "png" / "flujo_requisitos.png", Inches(0.3), Y0, Inches(5.2), HC)
imagen(sl, G03 / "png" / "03_estados_pedido.png", Inches(5.6), Y0, Inches(3.6), HC)
vinetas(sl, Inches(9.3), Y0, Inches(3.8), HC, [
    "6 requisitos con historial (fecha, responsable y evidencia).",
    "CC-01: anular pedidos PENDIENTES → APROBADA e implementada (nuevo RF-25, pruebas PU-59..64 y SE-12).",
    "CC-02: confirmación extra al cobrar → RECHAZADA con sustento.",
    "Repetimos la regresión tras el cambio."], 14)
sl.notes_slide.notes_text_frame.text = "CC-01 se implementó en una rama SVN, se integró con un conflicto real y se verificó con pruebas unitarias y Selenium."

# ============================================================ 8. G03 UML
sl = diapositiva("G03 · Análisis de sistemas: SDD y UML", "Referencia de estructura: IEEE 1016")
imagen(sl, G03 / "png" / "01_casos_de_uso.png", Inches(0.3), Y0, Inches(7.3), HC)
vinetas(sl, Inches(7.8), Y0, Inches(5.3), HC, [
    "9 diagramas con fuente editable (PlantUML): casos de uso, clases, estados, actividad, 3 secuencias, arquitectura y datos.",
    "3 casos de uso completos: registrar pedido, preparar y entregar, cobrar y cerrar (precondiciones, flujo, alternativas, excepciones y poscondiciones).",
    "Decisiones de diseño D-01 a D-09 y trazabilidad requisito → clase → pantalla.",
    "Revisión del SDD contra la referencia: criterios cumplidos, parciales y pendientes."], 16)
sl.notes_slide.notes_text_frame.text = "Casos de uso por rol. El SDD completo incluye el diagrama de actividad con carriles."

sl = diapositiva("G03 · Secuencia del caso de uso CU-01", "Registrar pedido: validación, bloqueo de mesa y transacción atómica")
imagen(sl, G03 / "png" / "04_secuencia_registrar_pedido.png", Inches(0.3), Y0, Inches(12.7), HC)
sl.notes_slide.notes_text_frame.text = "Se bloquea la mesa (SELECT FOR UPDATE), se validan las reglas, se calcula el total y se guarda todo en una transacción. Si algo falla, no queda nada parcial."

# ============================================================ 9. G03 mockups vs pantallas
sl = diapositiva("G03 · De los mockups a las pantallas reales", "Mismos nombres, mismos flujos y controles con identificadores estables")
imagen(sl, G03 / "png_mockups" / "M03_nuevo_pedido.png", Inches(0.3), Y0, Inches(4.6), Inches(2.7))
imagen(sl, G03 / "png_mockups" / "M05_caja.png", Inches(0.3), Inches(4.2), Inches(4.6), Inches(2.0))
imagen(sl, CAP / "03_nuevo_pedido.png", Inches(5.0), Y0, Inches(4.0), Inches(2.9))
imagen(sl, CAP / "06_cocina_en_preparacion.png", Inches(9.1), Y0, Inches(4.0), Inches(2.9))
imagen(sl, CAP / "08_caja_cobro.png", Inches(5.0), Inches(4.3), Inches(4.0), Inches(2.8))
imagen(sl, CAP / "12_admin_reportes_auditoria.png", Inches(9.1), Inches(4.3), Inches(4.0), Inches(2.8))
texto(sl, Inches(0.3), Inches(6.35), Inches(4.6), Inches(0.5), "Mockups editables (PlantUML Salt)", 13, GRIS, True, PP_ALIGN.CENTER)
sl.notes_slide.notes_text_frame.text = "Izquierda: mockups. Derecha: capturas reales tomadas automáticamente por una prueba Selenium."

# ============================================================ 10. G04
sl = diapositiva("G04 · Dimensionamiento y estimación", "NESMA y COSMIC (unidades separadas) y COCOMO básico orgánico")
tarjeta(sl, Inches(0.5), Y0, Inches(2.4), Inches(1.45), "PF-NESMA (conteo detallado)", "128")
tarjeta(sl, Inches(3.05), Y0, Inches(2.4), Inches(1.45), "CFP COSMIC (23 procesos)", "91")
tarjeta(sl, Inches(5.6), Y0, Inches(2.4), Inches(1.45), "KLOC medidos (Java main)", "1.18", AZUL)
imagen(sl, IMG / "g_estimacion.png", Inches(8.1), Y0, Inches(5.0), Inches(3.2))
vinetas(sl, Inches(0.5), Inches(3.0), Inches(7.5), Inches(4.0), [
    "Tamaño, esfuerzo, duración y costo son magnitudes distintas.",
    "Con tamaño medido: 2.87 PM (436 h); con PF×53 LOC/PF: 17.9 PM (2 723 h).",
    "La conversión genérica sobreestima 5.7 veces el código de este stack: limitación de calibración.",
    "Con tamaño medido: 1 persona 7.3 meses y 3 personas 3.9 meses (no es plazo/3). Costos en soles con tarifa supuesta.",
    "Sensibilidad ±20 % del factor LOC/PF → ±21 % de esfuerzo.",
    "Las horas reales aún no están registradas."], 16)
sl.notes_slide.notes_text_frame.text = "Libro Excel con fórmulas vivas. Los cálculos se verificaron con un cálculo independiente en Python."

# ============================================================ 11. G05
sl = diapositiva("G05 · Gestión de configuración con Subversion", "Repositorio con trunk, branches y tags; permisos por rol")
imagen(sl, IMG / "g_svn.png", Inches(0.3), Y0, Inches(8.4), Inches(3.3))
vinetas(sl, Inches(8.9), Y0, Inches(4.2), Inches(3.6), [
    "25 revisiones con mensajes que citan RF, CC y DEF.",
    "Rama cc-01-anulacion: conflicto real en la misma línea de MaquinaEstados, resuelto conservando ambas ideas.",
    "Etiqueta v1.0.0 = trunk (diff vacío).",
    "r11 recuperada sin tocar la entrega vigente."], 15)
vinetas(sl, Inches(0.5), Inches(4.85), Inches(12.3), Inches(2.2), [
    "Permisos por ruta (authz): solo el configurador escribe en /tags; el evaluador no escribe en src/main. Se demostró el acceso denegado.",
    "Respaldo portable: dump restaurable en un repositorio nuevo. TortoiseSVN no se instaló: se usó el cliente de línea de comandos (mismas operaciones).",
    "Comparativo SVN (centralizado, permisos por ruta) vs Git/GitHub (distribuido, pull requests)."], 15)
sl.notes_slide.notes_text_frame.text = "Las cuentas del repositorio son roles (analista, desarrollador, configurador, evaluador). El historial r2-r11 reordena por capas código previo; lo declaramos."

# ============================================================ 12. G06
sl = diapositiva("G06 · Gestión de riesgos (MAGERIT)", "Activos, amenazas, salvaguardas y controles verificados")
imagen(sl, IMG / "g_riesgos.png", Inches(0.3), Y0, Inches(7.2), HC)
vinetas(sl, Inches(7.7), Y0, Inches(5.4), HC, [
    "8 activos con dependencias y 10 escenarios con escalas documentadas.",
    "6 controles implantados y verificados con pruebas: roles + BCrypt, respaldo/restauración, validación y atomicidad, concurrencia, caché de autenticación y SVN.",
    "2 controles solo propuestos (UPS, bloqueo por intentos): no se declara reducción de riesgo.",
    "PILAR no se usó: se sustituyó por un libro Excel con el mismo cálculo (valor × degradación × frecuencia).",
    "Valores de juicio del equipo, sin datos históricos."], 15)
sl.notes_slide.notes_text_frame.text = "El riesgo residual de los controles propuestos es una expectativa, no un resultado."

# ============================================================ 13. G07
sl = diapositiva("G07 · Pruebas unitarias con JUnit 5", "Reglas de negocio reales; sin capturar AssertionError")
tarjeta(sl, Inches(0.5), Y0, Inches(2.5), Inches(1.45), "pruebas unitarias aprobadas", "73")
tarjeta(sl, Inches(3.15), Y0, Inches(2.5), Inches(1.45), "cobertura de líneas en domain + service (meta 80 %)", "100 %", VERDE)
imagen(sl, IMG / "g_pruebas.png", Inches(0.3), Inches(2.95), Inches(6.2), Inches(4.0))
vinetas(sl, Inches(6.8), Y0, Inches(6.3), HC, [
    "Dobles con Mockito; datos reproducibles; casos válidos, inválidos, límite y excepción; cada caso vinculado a un RF.",
    "Defecto controlado: en ValidadorPago se cambió «<» por «<=».",
    "La prueba PU-23 falló y JUnit lo registró; tras svn revert, la suite volvió a aprobar.",
    "Regresión repetida después de CC-01 y de la mejora de rendimiento.",
    "JUnit 5 en lugar de JUnit 4 de la guía: decisión documentada."], 16)
sl.notes_slide.notes_text_frame.text = "El defecto controlado y su evidencia están en G07/evidencias_defecto."

# ============================================================ 14. G08
sl = diapositiva("G08 · Pruebas de rendimiento con JMeter", "Carga, estrés, pico y estabilidad; cuello de botella y mejora")
imagen(sl, IMG / "g_p95.png", Inches(0.3), Y0, Inches(7.4), Inches(3.9))
vinetas(sl, Inches(7.9), Y0, Inches(5.2), Inches(5.6), [
    "Carga 10 usuarios/5 min; estrés 10→25→50; pico 10→50→10; estabilidad 15 min. Modo no gráfico.",
    "0 % de errores en los 8 escenarios; RNF-01 (p95 ≤ 2 s) se cumplía antes de la mejora.",
    "Cuello de botella: BCrypt en cada solicitud HTTP Basic = 50.2 ms (medido).",
    "Mejora: caché de verificación (hash intacto, usuario recargado siempre).",
    "p95 de carga: 120 → 13 ms; CPU en estrés: 13.9 % → 0.9 %."], 15)
imagen(sl, RES / "antes" / "carga" / "graficos" / "respuesta_throughput.png", Inches(0.3), Inches(5.3), Inches(3.8), Inches(1.75))
imagen(sl, RES / "despues" / "carga" / "graficos" / "respuesta_throughput.png", Inches(4.2), Inches(5.3), Inches(3.8), Inches(1.75))
texto(sl, Inches(0.3), Inches(5.0), Inches(7.6), Inches(0.35), "Carga esperada: antes (izq.) y después (der.)", 12, GRIS, True, PP_ALIGN.CENTER)
sl.notes_slide.notes_text_frame.text = "Una corrida inicial fue invalidada porque quedó una instancia vieja en el puerto 8080; se detectó, se registró como DEF-05 y se repitió."

# ============================================================ 15. G09
sl = diapositiva("G09 · Gestión de calidad con Selenium", "Aceptación y regresión web en Chrome y Edge")
imagen(sl, CAP / "05_cocina_pendiente.png", Inches(0.3), Y0, Inches(4.1), Inches(2.9))
imagen(sl, CAP / "09_caja_cobrado.png", Inches(4.5), Y0, Inches(4.1), Inches(2.9))
imagen(sl, CAP / "13_acceso_denegado.png", Inches(8.7), Y0, Inches(4.3), Inches(2.9))
vinetas(sl, Inches(0.5), Inches(4.4), Inches(12.3), Inches(2.7), [
    "12 escenarios: acceso, credenciales inválidas, restricción por rol, registro válido, datos inválidos, consulta, cambio de estado, cierre de sesión, cobro, reporte, administración y anulación.",
    "Resultados: Chrome 12/12 y Edge 12/12; aserciones sobre resultados del producto; esperas explícitas; capturas ante fallos.",
    "Hallazgo real: la API respondía 302 en vez de 401 a clientes anónimos (DEF-07), corregido con prueba de cierre.",
    "También se arreglaron pruebas intermitentes de la propia suite (DEF-02, 03, 04, 08, 09)."], 15)
sl.notes_slide.notes_text_frame.text = "Para Edge hubo que descargar el controlador a mano porque Selenium Manager usaba un dominio retirado (DEF-10)."

# ============================================================ 16. consolidado
sl = diapositiva("Resultados consolidados y trazabilidad", "Versión v1.0.0 (trunk r21 · etiqueta v1.0.0)")
tarjeta(sl, Inches(0.5), Y0, Inches(2.9), Inches(1.5), "RF de la línea base con prueba aprobada", "10 / 10")
tarjeta(sl, Inches(3.6), Y0, Inches(2.9), Inches(1.5), "RNF de la línea base con evidencia", "5 / 5")
tarjeta(sl, Inches(6.7), Y0, Inches(2.9), Inches(1.5), "pruebas: 73 unitarias + 38 de integración", "111")
tarjeta(sl, Inches(9.8), Y0, Inches(2.9), Inches(1.5), "defectos registrados y cerrados", "11", AZUL)
vinetas(sl, Inches(0.5), Inches(3.1), Inches(12.3), Inches(3.9), [
    "Matriz de trazabilidad: requisito → proceso → clase → riesgo → prueba → resultado, leída de los reportes reales de JUnit/Surefire.",
    "Integración: seguridad por rol en la API (22 casos), concurrencia (20 intentos → 1 pedido), persistencia tras reinicio y respaldo/restauración.",
    "Construcción desde cero: mvn clean verify del código exportado de la etiqueta → 73 pruebas y cobertura cumplida.",
    "Manifiesto de evidencias: cada reporte con su revisión SVN, fecha y versión del producto."], 17)
sl.notes_slide.notes_text_frame.text = "Los 5 RNF de la línea base son RNF-01, 02, 03, 05 y 09."

# ============================================================ 17. dictamen
sl = diapositiva("Dictamen de liberación", "Decisión: APTO CON OBSERVACIONES")
ok = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Y0, Inches(12.3), Inches(0.8))
ok.fill.solid()
ok.fill.fore_color.rgb = VERDE
ok.line.fill.background()
texto(sl, Inches(0.5), Y0, Inches(12.3), Inches(0.8), "Cumple la línea base funcional y de calidad · 0 defectos abiertos · 0 críticos", 22, BLANCO, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
texto(sl, Inches(0.5), Inches(2.3), Inches(12.3), Inches(0.4), "Observaciones (por qué no es «apto» sin reservas)", 18, GUINDA, True)
vinetas(sl, Inches(0.5), Inches(2.75), Inches(12.3), Inches(4.3), [
    "Elicitación solo con usuarios representados; sin observación ni datos de campo.",
    "Horas reales aún sin registrar: no se pudo confrontar la estimación de G04.",
    "Usabilidad (RNF-04) sin evaluar y estabilidad medida 15 de los 60 minutos de RNF-07.",
    "Rendimiento medido con H2 y el generador de carga en la misma máquina; el perfil PostgreSQL no se probó con un servidor.",
    "Herramientas sustituidas y declaradas: PILAR → Excel, TortoiseSVN → svn de línea de comandos.",
    "Trabajo realizado con asistencia de IA; el equipo debe poder explicarlo y modificar una regla en vivo."], 17)
sl.notes_slide.notes_text_frame.text = "Ser transparentes con las limitaciones es parte de la gestión de calidad."

# ============================================================ 18. cierre
sl = prs.slides.add_slide(VACIA)
n_slide[0] += 1
fondo = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
fondo.fill.solid()
fondo.fill.fore_color.rgb = GUINDA
fondo.line.fill.background()
panel = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.4), Inches(0.7), Inches(4.5), Inches(1.9))
panel.fill.solid()
panel.fill.fore_color.rgb = BLANCO
panel.line.fill.background()
imagen(sl, IMG / "logo_unsa.png", Inches(4.7), Inches(0.85), Inches(1.4), Inches(1.6))
imagen(sl, IMG / "logo_sistemas.png", Inches(6.3), Inches(0.9), Inches(2.4), Inches(1.5))
texto(sl, Inches(1), Inches(3.0), Inches(11.3), Inches(1.0), "Gracias · ¿Preguntas?", 44, BLANCO, True, PP_ALIGN.CENTER)
texto(sl, Inches(1), Inches(4.3), Inches(11.3), Inches(1.2), INT, 18, BLANCO, False, PP_ALIGN.CENTER)
texto(sl, Inches(1), Inches(5.9), Inches(11.3), Inches(0.5), "Docente: Ing. José Rafael Delgado Bastidas", 20, BLANCO, True, PP_ALIGN.CENTER)
texto(sl, Inches(1), Inches(6.5), Inches(11.3), Inches(0.5), "Escuela Profesional de Ingeniería de Sistemas · UNSA · Arequipa – Perú", 14, BLANCO, False, PP_ALIGN.CENTER)

destino = AQUI / "Diapositivas_Entregable2_SaborPedidos.pptx"
try:
    prs.save(destino)
except PermissionError:
    destino = AQUI / "Diapositivas_Entregable2_SaborPedidos_NUEVO.pptx"
    prs.save(destino)
print("generado", destino, n_slide[0], "diapositivas")
