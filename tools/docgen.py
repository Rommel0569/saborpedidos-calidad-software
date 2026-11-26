"""Utilidades para generar documentos Word (.docx) con estilo uniforme. Usado por los generadores de cada guia."""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

EQUIPO = [
    "Chambi Velasquez Rommel Abraham",
    "Chura Monroy Daniel Wilston",
    "Martell Villanueva Gabriela Vanessa",
    "Soncco Mamani Max Junior",
]


def _sombrear(celda, color):
    tcPr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def nuevo(titulo, subtitulo="", version="v1.0.0", guia=""):
    d = Document()
    sec = d.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.2)
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    for n, tam in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
        h = d.styles[n]
        h.font.name = "Calibri"
        h.font.size = Pt(tam)
        h.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    cab = sec.header.paragraphs[0]
    cab.text = f"Calidad de Software - Grupo E | {guia}".strip(" |")
    cab.runs[0].font.size = Pt(8.5)
    cab.runs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    pie = sec.footer.paragraphs[0]
    pie.text = "UNSA - Escuela Profesional de Ingenieria de Sistemas | SaborPedidos " + version
    pie.runs[0].font.size = Pt(8.5)
    pie.runs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("UNIVERSIDAD NACIONAL DE SAN AGUSTIN\nFACULTAD DE INGENIERIA DE PRODUCCION Y SERVICIOS\nESCUELA PROFESIONAL DE INGENIERIA DE SISTEMAS")
    r.bold = True
    r.font.size = Pt(10)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(titulo)
    r.bold = True
    r.font.size = Pt(20)
    r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    if subtitulo:
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(subtitulo)
        r.font.size = Pt(12)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Producto: SaborPedidos - Sistema Web de Gestion de Pedidos para Restaurantes\n").bold = True
    p.add_run(f"Version del producto: {version} | Grupo E | Docente: Jose Rafael Delgado Bastidas\n")
    p.add_run("Integrantes: " + "; ".join(EQUIPO))
    return d


def h(d, texto, nivel=1):
    return d.add_heading(texto, level=nivel)


def p(d, texto, negrita=False, cursiva=False):
    par = d.add_paragraph()
    r = par.add_run(texto)
    r.bold = negrita
    r.italic = cursiva
    return par


def lista(d, items, numerada=False):
    estilo = "List Number" if numerada else "List Bullet"
    for it in items:
        d.add_paragraph(it, style=estilo)


def nota(d, texto, tipo="pendiente"):
    """Cuadro destacado: pendiente (amarillo), aviso (celeste) o ok (verde)."""
    color = {"pendiente": "FFF2CC", "aviso": "DDEBF7", "ok": "E2F0D9"}[tipo]
    t = d.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    _sombrear(c, color)
    c.text = ""
    par = c.paragraphs[0]
    par.add_run(texto).font.size = Pt(10)
    d.add_paragraph()


def tabla(d, encabezados, filas, anchos=None, tam=9):
    t = d.add_table(rows=1, cols=len(encabezados))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, e in enumerate(encabezados):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(str(e))
        r.bold = True
        r.font.size = Pt(tam)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        _sombrear(c, "1F3864")
    for fila in filas:
        cel = t.add_row().cells
        for i, v in enumerate(fila):
            cel[i].text = ""
            r = cel[i].paragraphs[0].add_run("" if v is None else str(v))
            r.font.size = Pt(tam)
    if anchos:
        for fila in t.rows:
            for i, a in enumerate(anchos):
                fila.cells[i].width = Cm(a)
    d.add_paragraph()
    return t


def imagen(d, ruta, ancho_cm=16, pie=None):
    ruta = Path(ruta)
    if ruta.exists():
        d.add_picture(str(ruta), width=Cm(ancho_cm))
        d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if pie:
            q = d.add_paragraph(pie)
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            q.runs[0].italic = True
            q.runs[0].font.size = Pt(9)
    else:
        nota(d, f"[Imagen no encontrada: {ruta}]", "pendiente")


def guardar(d, ruta):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    d.save(str(ruta))
    print("generado", ruta)
