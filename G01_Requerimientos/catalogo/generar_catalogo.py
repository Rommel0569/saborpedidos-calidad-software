# -*- coding: utf-8 -*-
"""Genera el Artefacto Catálogo de Requisitos (estructura de 17 secciones) y comprueba su coherencia."""
import re
import subprocess
import sys
from pathlib import Path

import docx
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(AQUI), str(RAIZ / "tools")]
import catalogo_pruebas as cp  # noqa: E402
import datos_catalogo as D  # noqa: E402
import datos_proyecto as DP  # noqa: E402

PRODUCTO = RAIZ / "github_repo" / "producto"
CAPTURAS = RAIZ / "github_repo" / "docs" / "capturas"
SALIDA = AQUI.parent / "G01_Catalogo_Requisitos.docx"
AZUL = RGBColor(0x1F, 0x38, 0x64)
EXTRA = {"IGU-03": ["04_pedido_registrado.png"], "IGU-05": ["06_cocina_en_preparacion.png"], "IGU-06": ["09_caja_cobrado.png"]}
NIVEL_P = {"B": ("Baja", 0.10), "MB": ("Media-baja", 0.25), "M": ("Media", 0.50), "MA": ("Media-alta", 0.75)}
NIVEL_I = {1: "Muy bajo", 2: "Bajo", 3: "Medio", 4: "Alto", 5: "Muy alto"}
ILAS = {i["cod"]: i for i in D.I}
ESP = lambda c: c.replace("ILA", "ESP")

# ------------------------------------------------------------ pruebas reales
mapa = cp.mapa_metodos(PRODUCTO / "src" / "test")
_, casos = cp.resultados(PRODUCTO / "target" / "surefire-reports")
ESTADO_PRUEBA = cp.estado_por_id(casos, mapa)
CATALOGO = {c["id"] for c in cp.catalogo(PRODUCTO / "src" / "test")}


def toasts_de(i):
    texto = " ".join(i["pasos"] + i["post"]) + i["pseudo"]
    return sorted(set(re.findall(r"TST-\d{3}", texto)))


def verificar():
    errores = []
    elementos = {e[0] for g in D.IGUS for e in g[4]} | {g[0] for g in D.IGUS}
    for i in D.I:
        todo = " ".join(i["pre"] + i["pasos"] + i["post"] + [i["igus"], i["coment"], i["pseudo"]])
        errores += [f"{i['cod']}: toast inexistente {t}" for t in toasts_de(i) if t not in D.TOASTS]
        errores += [f"{i['cod']}: artefacto inexistente {c}" for c in set(re.findall(r"IGU-\d{2}(?:-[A-Z]{2}-\d{2})?", todo)) if c not in elementos]
        errores += [f"{i['cod']}: prueba inexistente {p}" for p in i["pruebas"] if p not in CATALOGO]
        errores += [f"{i['cod']}: prueba sin resultado aprobado {p} ({ESTADO_PRUEBA.get(p)})" for p in i["pruebas"] if ESTADO_PRUEBA.get(p) != "APROBADO"]
        if i["edu"] not in {e["cod"] for e in D.E}:
            errores.append(f"{i['cod']}: educción inexistente")
    errores += [f"RF sin ilación: {r[0]}" for r in DP.RF if r[0] not in {i["rf"] for i in D.I}]
    errores += [f"TST sin uso: {t}" for t in D.TOASTS if not any(t in toasts_de(i) for i in D.I)]
    if [i["cod"] for i in D.I] != [f"ILA-{n:04d}" for n in range(1, len(D.I) + 1)]:
        errores.append("numeración de ilaciones no correlativa")
    if len(D.N) != len(DP.RNF):
        errores.append("cantidad de RNF distinta al ERS")
    return errores


# ------------------------------------------------------------ utilidades Word
def sombrear(celda, color):
    pr = celda._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), color)
    pr.append(s)


def campo(parrafo, instruccion, marcador=""):
    for tipo in ("begin", None, "separate", "texto", "end"):
        r = parrafo.add_run()
        if tipo is None:
            t = OxmlElement("w:instrText")
            t.set(qn("xml:space"), "preserve")
            t.text = instruccion
            r._r.append(t)
        elif tipo == "texto":
            r.text = marcador
        else:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)


_bm = [0]


def marcador(parrafo, nombre):
    _bm[0] += 1
    a = OxmlElement("w:bookmarkStart")
    a.set(qn("w:id"), str(_bm[0]))
    a.set(qn("w:name"), nombre)
    b = OxmlElement("w:bookmarkEnd")
    b.set(qn("w:id"), str(_bm[0]))
    parrafo._p.insert(1, a)
    parrafo._p.append(b)


def enlace(parrafo, texto, destino, tam=9):
    h = OxmlElement("w:hyperlink")
    h.set(qn("w:anchor"), destino.replace("-", "_"))
    r = parrafo.add_run(texto)
    r.font.size = Pt(tam)
    r.font.color.rgb = RGBColor(0x05, 0x63, 0xC1)
    r.font.underline = True
    h.append(r._r)
    parrafo._p.append(h)


def escribir(celda, contenido, tam=9):
    """contenido: str | ('vinetas'|'pasos', [items]) | ('codigo', texto) | ('enlaces', [codigos]) | lista de bloques."""
    celda.text = ""
    for vacio in celda.paragraphs[0].runs:  # python-docx deja un run vacío al limpiar la celda
        vacio._r.getparent().remove(vacio._r)
    bloques = contenido if isinstance(contenido, list) else [contenido]
    primero = True

    def parrafo():
        nonlocal primero
        p = celda.paragraphs[0] if primero else celda.add_paragraph()
        primero = False
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        return p

    for b in bloques:
        if isinstance(b, str):
            parrafo().add_run(b).font.size = Pt(tam)
            continue
        tipo, dato = b
        if tipo in ("vinetas", "pasos"):
            n = 0
            for it in dato:
                p = parrafo()
                if it.startswith("- "):
                    p.paragraph_format.left_indent = Cm(1.0)
                    p.paragraph_format.first_line_indent = Cm(-0.35)
                    texto = "•  " + it[2:]
                else:
                    n += 1
                    p.paragraph_format.left_indent = Cm(0.6)
                    p.paragraph_format.first_line_indent = Cm(-0.5)
                    texto = (f"{n}.  " if tipo == "pasos" else "•  ") + it
                p.add_run(texto).font.size = Pt(tam)
        elif tipo == "codigo":
            for linea in dato.split("\n"):
                r = parrafo().add_run(linea or " ")
                r.font.size = Pt(7.5)
                r.font.name = "Consolas"
        elif tipo == "enlaces":
            p = parrafo()
            for k, c in enumerate(dato):
                if k:
                    p.add_run(", ").font.size = Pt(tam)
                enlace(p, c, c, tam)


def ficha(d, filas):
    t = d.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for etiqueta, valor in filas:
        c = t.add_row().cells
        escribir(c[0], etiqueta)
        c[0].paragraphs[0].runs[0].bold = True
        sombrear(c[0], "D9E2F3")
        escribir(c[1], valor)
        c[0].width, c[1].width = Cm(3.8), Cm(12.6)
    for k, col in enumerate(t.columns):
        col.width = Cm((3.8, 12.6)[k])
    d.add_paragraph()
    return t


def tabla(d, cab, filas, anchos, tam=8.5, colores=None):
    t = d.add_table(rows=1, cols=len(cab))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, x in enumerate(cab):
        c = t.rows[0].cells[i]
        escribir(c, str(x), tam)
        c.paragraphs[0].runs[0].bold = True
        c.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        sombrear(c, "1F3864")
    rep = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(rep)
    for fila in filas:
        cel = t.add_row().cells
        for i, v in enumerate(fila):
            escribir(cel[i], v if isinstance(v, (tuple, list)) else str(v), tam)
            if colores and isinstance(v, str) and v in colores:
                sombrear(cel[i], colores[v])
    for fila in t.rows:
        for i, a in enumerate(anchos):
            fila.cells[i].width = Cm(a)
    d.add_paragraph()
    return t


def titulo(d, texto, nivel=1, ancla=None, salto=False):
    h = d.add_heading(texto, level=nivel)
    if salto:
        h.paragraph_format.page_break_before = True
    if ancla:
        marcador(h, ancla.replace("-", "_"))
    if nivel == 1 and re.match(r"\d+\. ", texto):
        marcador(h, "SEC" + texto.split(".")[0])
    return h


def centrado(d, texto, tam=11, negrita=False, color=None, despues=6):
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(despues)
    r = p.add_run(texto)
    r.font.size = Pt(tam)
    r.bold = negrita
    if color is not None:
        r.font.color.rgb = color
    return p


SECCIONES = ["DESCRIPCIÓN", "ESTADO DEL ARTE", "REQUISITOS BAJO EDUCCIÓN", "REQUISITOS BAJO ILACIÓN", "REQUISITOS BAJO ESPECIFICACIÓN",
             "GESTIÓN DEL RIESGO PARA LA EDUCCIÓN", "GESTIÓN DEL RIESGO PARA LA ILACIÓN", "GESTIÓN DEL RIESGO PARA LA ESPECIFICACIÓN DE REQUISITOS",
             "GESTIÓN DEL RIESGO PARA REQUISITOS NO FUNCIONALES", "TRAZABILIDAD", "OTROS ARTEFACTOS", "MÉTRICAS DE EDUCCIÓN", "MÉTRICAS DE ILACIÓN",
             "MÉTRICAS DE ESPECIFICACIÓN", "PRUEBAS DE SOFTWARE", "REQUERIMIENTOS NO FUNCIONALES", "REFERENCIAS BIBLIOGRÁFICAS"]


def indice(d):
    """Campo TOC de Word con resultado previo (enlaces); en Word se actualiza con F9 para ver las páginas."""
    parrafos = []
    for n, nombre in enumerate(SECCIONES, 1):
        p = d.add_paragraph()
        if n == 1:
            campo(p, ' TOC \\o "1-1" \\h \\z ')
            p._p.remove(p._p[-1])  # el cierre del campo va en el último párrafo
        enlace(p, f"{n}. {nombre}", f"SEC{n}", 11)
        parrafos.append(p)
    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")
    parrafos[-1].add_run()._r.append(fin)


# ------------------------------------------------------------ interfaces propuestas
def wireframes():
    carpeta = AQUI / "wireframes"
    carpeta.mkdir(exist_ok=True)
    for cod, cuerpo in D.WIREFRAMES.items():
        (carpeta / f"{cod}.puml").write_text("@startsalt\nskinparam dpi 140\n" + cuerpo + "\n@endsalt\n", encoding="utf-8")
    subprocess.run(["java", "-jar", str(RAIZ / "tools" / "plantuml.jar"), "-charset", "UTF-8", str(carpeta / "*.puml")], check=True)
    return carpeta


def conflictos_del_ers():
    ers = docx.Document(str(AQUI.parent / "G01_ERS_SaborPedidos.docx"))
    for t in ers.tables:
        filas = [[c.text.strip() for c in f.cells] for f in t.rows]
        datos = [f for f in filas[1:] if re.match(r"C-\d\d", f[0])]
        if datos:
            return filas[0], datos
    return None, []


def riesgos(d, filas_riesgo):
    cab = ["Código", "Riesgo identificado", "Probabilidad", "%", "Impacto", "Índice P-I", "Costo por error (S/)", "Exposición (S/)", "Estado", "Plan de mitigación", "Artefactos"]
    filas = []
    for cod, (desc, p, imp, costo, estado, plan), arte in filas_riesgo:
        nombre, pr = NIVEL_P[p]
        indice = pr * imp
        filas.append([cod, desc, nombre, f"{pr:.0%}", f"{NIVEL_I[imp]} ({imp})", f"{indice:.2f}", f"{costo:.2f}", f"{indice * costo:.2f}", estado, plan, arte])
    total = sum(NIVEL_P[r[1][1]][1] * r[1][2] * r[1][3] for r in filas_riesgo)
    filas.append(["TOTAL", f"{len(filas_riesgo)} riesgos", "", "", "", "", "", f"{total:.2f}", "", "", ""])
    tabla(d, cab, filas, [1.7, 4.2, 1.6, 1.0, 1.5, 1.1, 1.5, 1.5, 1.5, 4.6, 2.5], tam=7.5, colores={"Resuelto": "C6EFCE", "En proceso": "FFEB9C"})


def orientar(d, horizontal):
    s = d.add_section()
    ancho, alto = (Cm(29.7), Cm(21.0)) if horizontal else (Cm(21.0), Cm(29.7))
    s.orientation = WD_ORIENT.LANDSCAPE if horizontal else WD_ORIENT.PORTRAIT
    s.page_width, s.page_height = ancho, alto
    s.left_margin = s.right_margin = Cm(1.8 if horizontal else 2.3)
    s.top_margin = s.bottom_margin = Cm(1.8)


def metricas(d, nombre, codigos, estados, num):
    titulo(d, f"{num}. MÉTRICAS DE {nombre.upper()}", salto=True)
    titulo(d, f"{num}.1. Tiempos", 2)
    d.add_paragraph("Pendiente de registro por el equipo: no se midieron los tiempos reales y no se completan con valores estimados.")
    actividades = ["Entrevista (usuario representado)", f"{nombre.capitalize()} de requisitos", "Detección de inconsistencias", "Detección de ambigüedades",
                   "Corrección de inconsistencias", "Corrección de ambigüedades"]
    tabla(d, ["Actividad", "Responsable", "Inicio", "Fin", "Minutos"], [[a, "", "", "", ""] for a in actividades], [6.2, 4.0, 2.0, 2.0, 2.0])
    titulo(d, f"{num}.2. Cantidades", 2)
    tabla(d, ["Indicador", "Cantidad"], [[f"Requisitos en {nombre.lower()}", len(codigos)], ["Completados", estados.count("Completado")],
                                        ["Pendientes", estados.count("Pendiente")], ["Versiones por código", "1 (01.00)"], ["Total de versiones", len(codigos)]], [9, 3])


def construir():
    wf = wireframes()
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.3)
    s.top_margin = s.bottom_margin = Cm(1.8)
    normal = d.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    for n, tam in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)):
        e = d.styles[n]
        e.font.name = "Calibri"
        e.font.size = Pt(tam)
        e.font.color.rgb = AZUL
    pie = s.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo(pie, " PAGE ", "1")

    # portada
    centrado(d, "UNIVERSIDAD NACIONAL DE SAN AGUSTÍN\nESCUELA PROFESIONAL DE INGENIERÍA DE SISTEMAS", 14, True, despues=24)
    centrado(d, "CURSO: CALIDAD DE SOFTWARE\nDOCENTE: Ing. José Rafael Delgado Bastidas\nGRUPO E", 12, True, despues=48)
    centrado(d, "NOMBRE DEL SISTEMA A CONSTRUIR", 11)
    centrado(d, "Sistema Web de Gestión de Pedidos para Restaurantes (SaborPedidos)", 16, True, AZUL, 36)
    centrado(d, "ARTEFACTO CATÁLOGO DE REQUISITOS", 22, True, AZUL, 6)
    centrado(d, "VERSIÓN V01.00", 13, True, despues=48)
    centrado(d, "INTEGRANTES", 12, True)
    centrado(d, "\n".join(a[1] for a in D.AUTORES), 12, despues=60)
    centrado(d, "AREQUIPA 2026", 12, True)

    titulo(d, "HISTORIAL DE REVISIONES", salto=True)
    tabla(d, ["Fecha", "Observaciones", "Versión", "Nota", "V° B°"], [["", "Pendiente de revisión docente", "01.00", "", ""]] + [[""] * 5 for _ in range(4)], [2.4, 8.0, 2.0, 1.6, 2.0])
    titulo(d, "HISTORIAL DE VERSIONES")
    tabla(d, ["Fecha", "Versión", "Descripción", "Autores"],
          [[D.FECHA, "01.00", f"Primera versión del catálogo: {len(D.E)} educciones, {len(D.I)} ilaciones, {len(D.I)} especificaciones, {len(D.N)} requisitos no funcionales y {len(D.IGUS)} interfaces.",
            ", ".join(a[0] for a in D.AUTORES)]], [2.4, 2.0, 8.6, 3.0])
    titulo(d, "ÍNDICE", salto=True)
    indice(d)

    # 1
    titulo(d, "1. DESCRIPCIÓN", salto=True)
    for x in ["Este catálogo reúne los requisitos de SaborPedidos, un sistema web para registrar pedidos por mesa, coordinar su preparación y entrega, cobrar y consultar las ventas de un restaurante de referencia. Los requisitos se presentan en tres niveles: educción (necesidad del interesado), ilación (comportamiento esperado, con precondición, procedimiento y postcondición) y especificación (el mismo comportamiento en pseudocódigo). Completan el documento la gestión de riesgos, la trazabilidad, las interfaces, las métricas, las pruebas y los requisitos no funcionales.",
              "Los requisitos describen la versión 1.0.0 del producto. Lo marcado como Pendiente no está implementado o no está verificado por completo. Las interfaces IGU-11 a IGU-14 son wireframes propuestos.",
              "Las entrevistas y cuestionarios del 24/11/2026 se hicieron con usuarios representados por los integrantes del equipo; no son datos de campo. El autor indicado en cada ficha es el integrante responsable de revisarla y sustentarla. El documento se elaboró con asistencia de IA (Claude, Anthropic) bajo la dirección del equipo."]:
        d.add_paragraph(x).alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    titulo(d, "1.1. Autores", 2)
    tabla(d, ["Código", "Integrante"], [list(a) for a in D.AUTORES], [3, 10])
    titulo(d, "1.2. Actores", 2)
    tabla(d, ["Código", "Actor", "Responsabilidad"], [list(a[:3]) for a in D.ACTORES], [2.5, 3.0, 10.5])
    titulo(d, "1.3. Fuentes", 2)
    tabla(d, ["Código", "Tipo", "Descripción"], [list(f) for f in D.FUENTES], [2.5, 3.8, 9.7])
    titulo(d, "1.4. Convenciones", 2)
    tabla(d, ["Prefijo", "Significado"], [["EDU / ILA / ESP", "Educción, ilación y especificación"], ["RNF", "Requisito no funcional"], ["IGU-nn", "Interfaz gráfica de usuario"],
                                          ["IGU-nn-IP / BT / LB / TB", "Entrada, botón, etiqueta y tabla de una interfaz"], ["TST", "Mensaje emergente (toast), con el texto exacto de la aplicación"],
                                          ["RF", "Identificador del requisito en la ERS"]], [5, 11])

    # 2
    titulo(d, "2. ESTADO DEL ARTE", salto=True)
    for t, a, r in [("Requirements Elicitation: A Survey of Techniques, Approaches, and Tools [1]", "D. Zowghi y C. Coulin (2005)", "Revisa las técnicas de obtención de requisitos y sostiene que conviene combinarlas según el contexto. En este proyecto se combinaron entrevista semiestructurada y cuestionario."),
                    ("Requirements Engineering: A Roadmap [2]", "B. Nuseibeh y S. Easterbrook (2000)", "Describe la ingeniería de requisitos como obtención, modelado y análisis, comunicación, acuerdo y evolución. El historial de versiones y las solicitudes de cambio del proyecto atienden la evolución."),
                    ("Effectiveness of Requirements Elicitation Techniques: Empirical Results Derived from a Systematic Review [3]", "A. Davis, O. Dieste, A. Hickey, N. Juristo y A. Moreno (2006)", "Sintetiza evidencia empírica sobre técnicas de obtención y destaca la efectividad de las entrevistas, en especial las estructuradas.")]:
        ficha(d, [("Título", t), ("Autores", a), ("Resumen", r)])

    # 3
    titulo(d, "3. REQUISITOS BAJO EDUCCIÓN", salto=True)
    for e in D.E:
        hijos = [i["cod"] for i in D.I if i["edu"] == e["cod"]]
        titulo(d, f"{e['cod']} {e['nombre']}", 2)
        ficha(d, [("Código educción", e["cod"]), ("Nombre", e["nombre"]), ("Versión", "01.00"), ("Fecha", D.FECHA), ("Autor de la plantilla", e["autor"]),
                  ("Actor", e["actores"]), ("Fuente", e["fuentes"]), ("Experto", "Ninguno"), ("Código ilación", ", ".join(hijos)), ("Descripción", e["desc"]),
                  ("Importancia", e["imp"]), ("Estado", e["estado"]), ("Comentario", e["coment"])])

    # 4
    titulo(d, "4. REQUISITOS BAJO ILACIÓN", salto=True)
    for i in D.I:
        titulo(d, f"{i['cod']} {i['nombre']}", 2)
        pre = ["Cargar el sistema."]
        if i["tablas"]:
            pre.append("Se carga la base de datos restaurante.")
            pre.append("Existen las tablas: " + ", ".join(i["tablas"]) + ".")
        if i["cod"] != "ILA-0001":
            roles = [D.NOMBRE_ROL[a.strip()] for a in i["actor"].split(",")]
            pre.append("El usuario ha iniciado sesión con rol " + " o ".join(roles) + "." if len(roles) < 4 else "El usuario cuenta con credenciales del sistema.")
        pre += i["pre"]
        if i["trigger"]:
            pre.append(f"Se ha seleccionado {i['trigger']}.")
        pre.append(f"La interfaz {i['igu']} se encuentra disponible." if i["estado"] == "Completado" or i["igu"] != "IGU-08" else "La interfaz se encuentra disponible.")
        igu_com = sorted(set(re.findall(r"IGU-\d\d", i["igus"])))
        msgs = [f"{t}: {D.TOASTS[t]}" for t in toasts_de(i)]
        coment = [x for x in [i["coment"], f"Requisito de la ERS: {i['rf']}."] if x]
        if msgs:
            coment.append(("vinetas", msgs))
        coment += ["Interfaces vinculadas:", ("enlaces", igu_com)]
        ficha(d, [("Código ilación", i["cod"]), ("Nombre", i["nombre"]), ("Versión", "01.00"), ("Fecha", D.FECHA), ("Autor de la plantilla", i["autor"]),
                  ("Actor", i["actor"]), ("Fuente", i["fuentes"]), ("Experto", "Ninguno"), ("Código educción", i["edu"]), ("Código especificación", ESP(i["cod"])),
                  ("Precondición", ("vinetas", pre)), ("Procedimiento", ("pasos", i["pasos"])),
                  ("Postcondición", ("vinetas", i["post"] + [f"Se cierra la tabla {t}." for t in i["tablas"]])),
                  ("Código de artefactos asociados", ", ".join([i["igus"]] + toasts_de(i))), ("Importancia", i["imp"]), ("Estado", i["estado"]), ("Comentario", coment)])

    # 5
    titulo(d, "5. REQUISITOS BAJO ESPECIFICACIÓN", salto=True)
    for i in D.I:
        cod = ESP(i["cod"])
        titulo(d, f"{cod} {i['nombre']}", 2)
        pre = ['// 1. Sistema activo', 'SISTEMA "SaborPedidos" IS RUNNING']
        if i["tablas"]:
            pre += ['db.connect("restaurante")', "// 2. Tablas existentes y vinculadas"]
            pre += [f'TABLE "{t}" LINKED TO "restaurante"' for t in i["tablas"]]
        if i["cod"] != "ILA-0001":
            roles = [D.NOMBRE_ROL[a.strip()] for a in i["actor"].split(",")]
            pre += ["// 3. Sesión y rol", "SESIÓN_ACTIVA CON ROL " + " | ".join(f'"{r}"' for r in roles)]
        pre += ["// 4. Interfaz disponible", f'INTERFAZ "{i["igu"]}" IS DISPLAYED']
        post = ["// Resultado"] + [f"// - {x}" for x in i["post"]] + [f'CLOSE TABLE "{t}"' for t in i["tablas"]] + (['db.close("restaurante")'] if i["tablas"] else [])
        ficha(d, [("Código especificación", cod), ("Nombre", i["nombre"]), ("Versión", "01.00"), ("Fecha", D.FECHA), ("Autor de la plantilla", i["autor"]),
                  ("Actor", i["actor"]), ("Fuente", i["fuentes"]), ("Experto", "Ninguno"), ("Código ilación", i["cod"]),
                  ("Precondición", ("codigo", "\n".join(pre))), ("Procedimiento", ("codigo", i["pseudo"])), ("Postcondición", ("codigo", "\n".join(post))),
                  ("Código de artefactos asociados", ", ".join([i["igus"]] + toasts_de(i))), ("Importancia", i["imp"]), ("Estado", i["estado"]),
                  ("Comentario", [x for x in [i["coment"] or "Sin observaciones."] if x] + ["Interfaces vinculadas:", ("enlaces", sorted(set(re.findall(r"IGU-\d\d", i["igus"]))))])])

    # 6-9
    orientar(d, True)
    titulo(d, "6. GESTIÓN DEL RIESGO PARA LA EDUCCIÓN")
    d.add_paragraph("Escalas: probabilidad Baja 10 %, Media-baja 25 %, Media 50 %, Media-alta 75 %; impacto de 1 a 5. Índice P-I = probabilidad x impacto. Exposición = índice x costo por error. "
                    "Los costos son supuestos del equipo para priorizar, no mediciones. Complementa el análisis MAGERIT de la guía G06.")
    riesgos(d, [(e["cod"], e["riesgo"], ", ".join(i["cod"] for i in D.I if i["edu"] == e["cod"])) for e in D.E])
    titulo(d, "7. GESTIÓN DEL RIESGO PARA LA ILACIÓN", salto=True)
    riesgos(d, [(i["cod"], i["r_ila"], i["igus"]) for i in D.I])
    titulo(d, "8. GESTIÓN DEL RIESGO PARA LA ESPECIFICACIÓN DE REQUISITOS", salto=True)
    riesgos(d, [(ESP(i["cod"]), i["r_esp"], ", ".join([i["cod"]] + toasts_de(i))) for i in D.I])
    titulo(d, "9. GESTIÓN DEL RIESGO PARA REQUISITOS NO FUNCIONALES", salto=True)
    riesgos(d, [(f"RNF-{k:04d}", n[8], n[1]) for k, n in enumerate(D.N, 1)])

    # 10
    titulo(d, "10. TRAZABILIDAD", salto=True)
    filas = []
    for i in D.I:
        res = f"Aprobadas ({len(i['pruebas'])})" if i["pruebas"] else "Sin prueba"
        filas.append([i["edu"], i["cod"], ESP(i["cod"]), ("enlaces", sorted(set(re.findall(r"IGU-\d\d", i["igus"])))), i["rf"],
                      ", ".join(toasts_de(i)) or "-", ", ".join(i["pruebas"]) or "-", res, i["estado"]])
    tabla(d, ["Educción", "Ilación", "Especificación", "Interfaces", "RF (ERS)", "Toasts", "Pruebas", "Resultado", "Estado"], filas,
          [1.8, 1.7, 1.9, 2.8, 1.4, 4.2, 5.4, 2.2, 2.0], tam=7.5, colores={"Completado": "C6EFCE", "Pendiente": "FFEB9C"})

    # 11
    orientar(d, False)
    titulo(d, "11. OTROS ARTEFACTOS")
    titulo(d, "11.1. Interfaces gráficas de usuario", 2)
    d.add_paragraph("IGU-01 a IGU-10: capturas de la aplicación v1.0.0. IGU-11 a IGU-14: wireframes de funciones propuestas.")
    for k, (cod, nombre, img, actor, elementos) in enumerate(D.IGUS):
        titulo(d, f"{cod} {nombre}", 3, ancla=cod, salto=k > 0)
        usan = [i["cod"] for i in D.I if re.search(cod + r"(?!\d)", i["igus"] + " " + i["igu"])]
        d.add_paragraph(f"Actor: {actor}.   Ilaciones: {', '.join(usan) if usan else 'aviso común de autorización (ILA-0002)'}.")
        imagenes = [CAPTURAS / img] + [CAPTURAS / x for x in EXTRA.get(cod, [])] if img else [wf / f"{cod}.png"]
        for ruta in imagenes:
            if not ruta.exists():
                raise SystemExit(f"Falta la imagen {ruta}")
            pic = d.add_picture(str(ruta))
            escala = min(Cm(16.2) / pic.width, Cm(10.5) / pic.height, 1 if not img else 99)
            pic.width, pic.height = int(pic.width * escala), int(pic.height * escala)
            d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        tabla(d, ["Código", "Elemento", "Identificador en la página"], [list(e) for e in elementos], [3.4, 8.4, 4.4])
    titulo(d, "11.2. Mensajes emergentes (toasts)", 2, salto=True)
    d.add_paragraph("Se copian tal como los muestra la aplicación v1.0.0 (sin tildes). Los textos entre llaves son valores variables.")
    tabla(d, ["Código", "Mensaje", "Ilaciones"], [[t, m, ", ".join(i["cod"] for i in D.I if t in toasts_de(i))] for t, m in D.TOASTS.items()], [1.9, 9.0, 5.4], tam=8)
    titulo(d, "11.3. Tablas de la base de datos", 2)
    campos = {"usuarios": "id, username, password_hash, nombre, rol, activo", "mesas": "id, numero, estado", "productos": "id, nombre, precio, categoria, activo",
              "pedidos": "id, mesa_id, mesero_id, estado, total, fecha_creacion, clave_operacion, version", "detalles_pedido": "id, pedido_id, producto_id, cantidad, precio_unitario",
              "pagos": "id, pedido_id, cajero_id, monto_recibido, total, cambio, fecha", "historial_estados": "id, pedido_id, desde, hasta, usuario, fecha",
              "eventos_auditoria": "id, usuario, accion, entidad, entidad_id, resultado, fecha", "categorias (propuesta)": "id, nombre, activa"}
    tabla(d, ["Tabla", "Campos", "Ilaciones"], [[t, c, ", ".join(i["cod"] for i in D.I if t in i["tablas"])] for t, c in campos.items()], [3.8, 6.8, 5.6], tam=8)

    # 12-14
    metricas(d, "educción", [e["cod"] for e in D.E], [e["estado"] for e in D.E], 12)
    cab, conf = conflictos_del_ers()
    if conf:
        titulo(d, "12.3. Conflictos de requisitos registrados en la ERS", 2)
        tabla(d, cab, conf, [16.2 / len(cab)] * len(cab), tam=8)
    metricas(d, "ilación", [i["cod"] for i in D.I], [i["estado"] for i in D.I], 13)
    metricas(d, "especificación", [ESP(i["cod"]) for i in D.I], [i["estado"] for i in D.I], 14)

    # 15
    titulo(d, "15. PRUEBAS DE SOFTWARE", salto=True)
    d.add_paragraph("Resultados de la ejecución del 25/11/2026 sobre una copia del repositorio (73 pruebas unitarias y 38 de integración y aceptación aprobadas).")
    tabla(d, ["Tipo", "Descripción", "Prefijo"], [list(t) for t in D.TIPOS_PRUEBA], [2.0, 11.0, 2.0])
    tabla(d, ["Clave", "Descripción de la prueba", "Tipo", "Casos ejecutados", "Resultado"],
          [[i["cod"], i["prueba"], i["tipo"], ", ".join(i["pruebas"]) or "-", "Aprobado" if i["pruebas"] else "Pendiente"] for i in D.I],
          [1.7, 6.4, 1.9, 3.9, 2.3], tam=8, colores={"Aprobado": "C6EFCE", "Pendiente": "FFEB9C"})

    # 16
    titulo(d, "16. REQUERIMIENTOS NO FUNCIONALES", salto=True)
    for k, (nombre, atributo, autor, fuente, desc, imp, estado, coment, _) in enumerate(D.N, 1):
        titulo(d, f"RNF-{k:04d} {nombre}", 2)
        ficha(d, [("Código", f"RNF-{k:04d}"), ("Nombre", nombre), ("Atributo de calidad", atributo), ("Versión", "01.00"), ("Fecha", D.FECHA),
                  ("Autor de la plantilla", autor), ("Fuente", fuente), ("Experto", "Ninguno"), ("Descripción", desc), ("Importancia", imp), ("Estado", estado),
                  ("Comentario", f"{coment} Requisito de la ERS: RNF-{k:02d}.")])

    # 17
    titulo(d, "17. REFERENCIAS BIBLIOGRÁFICAS", salto=True)
    for r in ["[1] D. Zowghi and C. Coulin, \"Requirements Elicitation: A Survey of Techniques, Approaches, and Tools,\" in Engineering and Managing Software Requirements, A. Aurum and C. Wohlin, Eds. Springer, 2005, pp. 19-46.",
              "[2] B. Nuseibeh and S. Easterbrook, \"Requirements Engineering: A Roadmap,\" in Proc. Conf. The Future of Software Engineering (ICSE), 2000, pp. 35-46.",
              "[3] A. Davis, O. Dieste, A. Hickey, N. Juristo and A. M. Moreno, \"Effectiveness of Requirements Elicitation Techniques: Empirical Results Derived from a Systematic Review,\" in Proc. 14th IEEE International Requirements Engineering Conference (RE'06), 2006.",
              "[4] ISO/IEC/IEEE 29148:2018, Systems and software engineering - Life cycle processes - Requirements engineering.",
              "[5] IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications."]:
        d.add_paragraph(r)
    escritos = [p.text for p in d.paragraphs if p.style.name == "Heading 1" and re.match(r"\d+\. ", p.text)]
    if escritos != [f"{n}. {x}" for n, x in enumerate(SECCIONES, 1)]:
        raise SystemExit(f"El índice no coincide con los títulos: {escritos}")
    d.save(SALIDA)
    print("generado", SALIDA)


if __name__ == "__main__":
    errores = verificar()
    for e in errores:
        print("ERROR", e)
    if errores:
        sys.exit(1)
    construir()
