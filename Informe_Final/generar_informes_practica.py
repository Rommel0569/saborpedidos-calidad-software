"""Informes de practica G01-G04 con la estructura exigida por el enunciado (seccion 11):
objetivo, procedimiento, resultados, analisis y conclusiones + herramienta y version, ubicacion de evidencias, requisito vinculado, limitaciones."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
import docgen as g  # noqa: E402

INFORMES = {
    "G01_Requerimientos": ("G01", "Requerimientos", "G01_Informe_Practica.docx", {
        "objetivo": "Construir una especificacion de requisitos del software (ERS) verificable, tomando IEEE 830 como referencia de estructura, e identificar cliente, usuarios e interesados.",
        "procedimiento": [
            "Se identificaron cliente (propietario del restaurante de referencia), usuarios (mesero, cocina, cajero, administrador) e interesados (docente, equipo).",
            "Elicitacion el 24-11-2026 con dos tecnicas: entrevista semiestructurada E-01 y cuestionario Q-01 (la observacion O-01 no se realizo). Participantes REPRESENTADOS: cuatro integrantes actuando los roles.",
            "Se especificaron 25 RF y 16 RNF con ID, descripcion, fuente, prioridad y criterio de aceptacion; se definio una linea base de 10 RF y 5 RNF con indicadores medibles.",
            "Se identificaron siete conflictos de requisitos (C-01 a C-07) y se registro su resolucion; se elaboro el Gantt, el organigrama de roles y la comparacion de herramientas; se hizo la revision de claridad, consistencia, completitud y verificabilidad."],
        "resultados": [
            "ERS v1.1 con propositos, alcance, contexto, interfaces, supuestos, restricciones y requisitos (G01_ERS_SaborPedidos).",
            "Resultados de elicitacion: 17 respuestas de entrevista y cuestionario con promedios; la necesidad mejor valorada fue anular un pedido equivocado (4.5/5); 8 candidatos RC-01..RC-08 para una v1.1.",
            "Cronograma (Gantt) con 223 horas planificadas distribuidas entre los cuatro integrantes.",
            "Revision de la ERS: 24 de 25 RF con prueba automatizada vinculada; todos los RNF base con indicador numerico."],
        "analisis": "Cada requisito tiene una condicion observable de cumplimiento y puede vincularse a una prueba (matriz de trazabilidad). La elicitacion confirmo requisitos existentes (calculo automatico, estado de mesas, anulacion, auditoria) y revelo necesidades fuera de alcance (propinas y pagos partidos, observaciones por producto), que se registran como evolucion sin ampliar la linea base.",
        "conclusiones": "La ERS es verificable y trazable. La elicitacion con usuarios representados orienta pero no reemplaza datos de campo; es la limitacion principal de esta guia.",
        "herramienta": "Word generado con python-docx 1.2.0; Gantt en PlantUML 1.2024.7; libros Excel con openpyxl 3.1.5.",
        "ubicacion": "G01_Requerimientos/: G01_ERS_SaborPedidos, G01_Instrumentos_Elicitacion (plantilla), 4 instrumentos llenados, G01_Cronograma_y_Horas.xlsx, cronograma_gantt.puml.",
        "requisitos": "RF-01..RF-25 y RNF-01..RNF-16 (linea base: RF-01, 02, 08, 09, 10, 12, 14, 15, 16, 18; RNF-01, 02, 03, 05, 09).",
        "limitaciones": "Usuarios representados (n=4); sin observacion; horas reales pendientes de registro; la guia PRAC01 no se recibio, por lo que no se respondio un cuestionario propio de esa practica.",
    }),
    "G02_Proceso_Requerimientos": ("G02", "Proceso de requerimientos", "G02_Informe_Practica.docx", {
        "objetivo": "Controlar requisitos y cambios con un flujo definido, un registro con historial y solicitudes de cambio con analisis de impacto.",
        "procedimiento": [
            "Se definio el flujo registrado -> analizado -> aprobado o rechazado -> implementado -> verificado -> cerrado (diagrama PlantUML).",
            "Herramienta: registro de requisitos en Excel versionado en SVN (gestor equivalente; la comparacion con GitHub Issues/Jira y OSMRT/REM esta en el informe de cambios).",
            "Se gestionaron 6 requisitos (RF-02, RF-08, RF-10, RF-15, RF-16 y RF-25) con fecha, responsable y evidencia en cada transicion.",
            "Se redactaron dos solicitudes de cambio: CC-01 (anular pedidos PENDIENTES) y CC-02 (confirmacion extra antes de cobrar). CC-01 se implemento en una rama SVN y se verifico con pruebas."],
        "resultados": [
            "CC-01 aprobada e implementada: nuevo RF-25, estado ANULADO, pruebas PU-59..PU-64 y SE-12; version 0.9.0 -> 1.0.0; integrada en trunk con un conflicto resuelto (r12-r21).",
            "CC-02 rechazada con sustento (el beneficio ya lo dan las validaciones; costo en usabilidad y pruebas).",
            "Informe de seguimiento con conteos por estado y proceso (formulas en la hoja Seguimiento).",
            "La elicitacion posterior corroboro CC-01 (promedio 4.5/5 en el cuestionario)."],
        "analisis": "El recorrido de los seis requisitos puede reconstruirse desde el historial y el cambio implementado conduce a una version (v1.0.0) y a pruebas verificables repetidas tras el cambio.",
        "conclusiones": "El control de cambios conecto G02 con G05 (rama y etiqueta) y G07/G09 (regresion). Los candidatos surgidos de la elicitacion se difieren a una version posterior.",
        "herramienta": "Excel (openpyxl 3.1.5), PlantUML 1.2024.7, Apache Subversion 1.14.5.",
        "ubicacion": "G02_Proceso_Requerimientos/: G02_Registro_Requisitos.xlsx, G02_Solicitudes_de_Cambio.docx, flujo_requisitos.puml.",
        "requisitos": "RF-25, RF-12, RF-15, RF-02, RF-08, RF-10, RF-16.",
        "limitaciones": "Gestor sin trazas automaticas; las fechas de las transiciones son las del dia en que la evidencia quedo en el repositorio; la guia PRAC02 no se recibio (sin cuestionario propio).",
    }),
    "G03_Analisis": ("G03", "Analisis de sistemas", "G03_Informe_Practica.docx", {
        "objetivo": "Modelar estructura, comportamiento e interfaz del producto con un SDD (IEEE 1016 como referencia), diagramas UML y mockups.",
        "procedimiento": [
            "Se identificaron interesados, preocupaciones, vistas y decisiones de diseno (D-01 a D-09).",
            "Se elaboraron 9 diagramas en PlantUML: casos de uso, clases, estados, actividad con carriles (flujo completo), tres secuencias, arquitectura y modelo de datos.",
            "Se especificaron los casos de uso CU-01, CU-02 y CU-03 con precondiciones, flujo principal, alternativas, excepciones y poscondiciones, y 6 mockups editables (PlantUML Salt).",
            "Se verifico la coherencia de nombres entre reglas, clases, tablas y pantallas y se reviso el SDD contra los criterios de la referencia."],
        "resultados": [
            "SDD v1.1 (incluye el diseno de CC-01) con tabla de utilidad de los diagramas y revision de criterios cumplidos, parciales y pendientes.",
            "Las pantallas implementadas conservan los nombres y flujos de los mockups (comparacion en las diapositivas y en el manual de usuario).",
            "El diagrama de actividad con carriles explica de extremo a extremo los tres procesos."],
        "analisis": "El diseno explica los tres procesos y sus elementos se rastrean hacia requisitos y codigo (tabla de trazabilidad del SDD). La regla de estados esta centralizada en una clase probada con JUnit.",
        "conclusiones": "El SDD es suficiente para comprender la implementacion. Falta un acta de revision por pares, declarada como pendiente.",
        "herramienta": "PlantUML 1.2024.7 (fuente + PNG); python-docx 1.2.0.",
        "ubicacion": "G03_Analisis/: G03_SDD_SaborPedidos.docx, uml/*.puml, png/, mockups/*.puml, png_mockups/.",
        "requisitos": "CU-01..CU-03; RF-01..RF-25 (tabla de trazabilidad del SDD, seccion 8).",
        "limitaciones": "Revision formal por pares sin acta; la guia PRAC03 no se recibio (sin cuestionario propio).",
    }),
    "G04_Dimensionamiento": ("G04", "Dimensionamiento y estimacion", "G04_Informe_Practica.docx", {
        "objetivo": "Estimar tamano, esfuerzo, costo y plazo con NESMA, COSMIC y COCOMO, manteniendo las magnitudes separadas.",
        "procedimiento": [
            "Frontera: la aplicacion SaborPedidos v1.0.0 sin sistemas externos; linea base: requisitos funcionales implementados.",
            "NESMA detallado (7 ILF, 10 EI, 2 EO, 11 EQ), COSMIC (23 procesos funcionales con movimientos E, X, R, W) y COCOMO basico organico con dos tamanos (derivado de PF y medido).",
            "Costos en soles y plazos para una y tres personas con dedicacion, horas por mes, tarifa y coordinacion explicitas; sensibilidad de +/-20 %."],
        "resultados": [
            "128 PF-NESMA (indicativo: 245) y 91 CFP COSMIC, en unidades separadas.",
            "COCOMO: 17.9 PM con tamano derivado de PF (6.8 KLOC) y 2.87 PM con tamano medido (1.18 KLOC).",
            "Con tamano medido: 1 persona 7.3 meses y 3 personas 3.9 meses (no es plazo dividido entre 3); costos y sensibilidad en el libro y en la memoria de calculo."],
        "analisis": "La conversion generica de PF a lineas de codigo sobreestima 5.7 veces el codigo real de este stack: limitacion de calibracion. Tamano funcional, esfuerzo, duracion y costo son magnitudes distintas.",
        "conclusiones": "La estimacion con tamano medido es coherente con el plan de 223 horas; la confrontacion con horas reales queda pendiente de su registro.",
        "herramienta": "Excel con formulas (openpyxl 3.1.5); calculo de verificacion independiente en Python 3.13.9.",
        "ubicacion": "G04_Dimensionamiento/: G04_Estimacion_Restaurante.xlsx, G04_Informe_Dimensionamiento.docx (memoria de calculo).",
        "requisitos": "Todos los RF implementados (alcance del conteo).",
        "limitaciones": "Tarifa, dedicacion y coordinacion son supuestos; el factor LOC/PF no esta calibrado; horas reales sin registrar; la guia PRAC04 no se recibio.",
    }),
}

for carpeta, (cod, nombre, archivo, c) in INFORMES.items():
    d = g.nuevo(f"Informe de practica {cod}: {nombre}", "Estructura del enunciado: objetivo, procedimiento, resultados, analisis y conclusiones", "v1.0.0", cod)
    g.h(d, "I. Objetivo")
    g.p(d, c["objetivo"])
    g.h(d, "II. Descripcion del procedimiento realizado")
    g.lista(d, c["procedimiento"])
    g.h(d, "III. Resultados obtenidos")
    g.lista(d, c["resultados"])
    g.h(d, "IV. Analisis de resultados")
    g.p(d, c["analisis"])
    g.h(d, "V. Conclusiones")
    g.p(d, c["conclusiones"])
    g.h(d, "Datos de la guia")
    g.tabla(d, ["Campo", "Contenido"], [["Herramienta y version", c["herramienta"]], ["Ubicacion de las evidencias", c["ubicacion"]], ["Requisito vinculado", c["requisitos"]], ["Limitaciones", c["limitaciones"]],
                                        ["Cuestionario de la guia", "No se recibio el enunciado de esta practica (solo PRAC05-PRAC09); pendiente de responder si el docente lo exige."]], [4, 12], tam=9)
    g.guardar(d, RAIZ / carpeta / archivo)
