# -*- coding: utf-8 -*-
"""Exporta el catálogo .docx a PDF sin Word: HTML con el mismo formato -> Microsoft Edge sin cabeza.
Añade números de página al índice, pie de página y marcadores."""
import base64
import html
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import docx
import fitz
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """
@page { size: 210mm 297mm; margin: 17mm 22mm 17mm 22mm; }
@page horizontal { size: 297mm 210mm; margin: 17mm 17mm 17mm 17mm; }
html, body { margin: 0; padding: 0; }
body { font-family: Calibri, Arial, sans-serif; font-size: 10.5pt; color: #111; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.horizontal { page: horizontal; }
h1, h2, h3 { color: #1F3864; break-after: avoid; margin: 10px 0 7px; }
h1 { font-size: 14pt; } h2 { font-size: 12pt; } h3 { font-size: 11pt; }
p { margin: 0 0 5px; white-space: pre-wrap; line-height: 1.12; min-height: 1.1em; }
.salto { break-before: page; }
table { border-collapse: collapse; table-layout: fixed; width: 100%; margin: 0 auto 2px; }
td { border: 1px solid #444; padding: 3px 5px; vertical-align: top; overflow-wrap: anywhere; }
td p { margin: 0; min-height: 0; line-height: 1.15; }
table.ancha tr { break-inside: avoid; }
thead { display: table-header-group; }
img { display: block; margin: 4px auto 8px; break-inside: avoid; }
a { color: #0563C1; }
.indice p { display: flex; justify-content: space-between; font-size: 11pt; margin-bottom: 7px; border-bottom: 1px dotted #888; }
.indice a { color: #111; text-decoration: none; }
"""


def estilo_run(r):
    css = []
    rpr = r.find(qn("w:rPr"))
    if rpr is not None:
        if rpr.find(qn("w:b")) is not None and rpr.find(qn("w:b")).get(qn("w:val")) not in ("0", "false"):
            css.append("font-weight:bold")
        if rpr.find(qn("w:i")) is not None:
            css.append("font-style:italic")
        if rpr.find(qn("w:sz")) is not None:
            css.append(f"font-size:{int(rpr.find(qn('w:sz')).get(qn('w:val'))) / 2}pt")
        color = rpr.find(qn("w:color"))
        if color is not None and color.get(qn("w:val")) != "auto":
            css.append(f"color:#{color.get(qn('w:val'))}")
        fuente = rpr.find(qn("w:rFonts"))
        if fuente is not None and fuente.get(qn("w:ascii")) == "Consolas":
            css.append("font-family:Consolas,monospace")
    return ";".join(css)


def run_html(r, parte):
    salida = []
    for h in r:
        if h.tag == qn("w:t"):
            salida.append(html.escape(h.text or ""))
        elif h.tag == qn("w:br"):
            salida.append("<br>")
        elif h.tag == qn("w:tab"):
            salida.append(" ")
        elif h.tag == qn("w:drawing"):
            blip = next(h.iter(qn("a:blip")))
            img = parte.related_parts[blip.get(qn("r:embed"))]
            ext = next(h.iter(qn("wp:extent")))
            ancho, alto = (int(ext.get(k)) / 360000 for k in ("cx", "cy"))
            datos = base64.b64encode(img.blob).decode()
            salida.append(f"<img src='data:{img.content_type};base64,{datos}' style='width:{ancho:.2f}cm;height:{alto:.2f}cm'>")
    texto = "".join(salida)
    css = estilo_run(r)
    return f"<span style='{css}'>{texto}</span>" if css and texto else texto


def parrafo_html(p, parte):
    par = Paragraph(p, None)
    ids, cuerpo = [], []
    en_instruccion = False
    for h in p:
        if h.tag == qn("w:bookmarkStart"):
            ids.append(h.get(qn("w:name")))
        elif h.tag == qn("w:r"):
            f = h.find(qn("w:fldChar"))
            if f is not None:
                en_instruccion = f.get(qn("w:fldCharType")) == "begin"
                continue
            if not en_instruccion:
                cuerpo.append(run_html(h, parte))
        elif h.tag == qn("w:hyperlink"):
            dentro = "".join(run_html(r, parte) for r in h.findall(qn("w:r")))
            cuerpo.append(f"<a href='#{h.get(qn('w:anchor'))}'>{dentro}</a>")
    estilo = ""
    ppr = p.find(qn("w:pPr"))
    if ppr is not None and ppr.find(qn("w:pStyle")) is not None:
        estilo = ppr.find(qn("w:pStyle")).get(qn("w:val"))
    etiqueta = {"Heading1": "h1", "Heading2": "h2", "Heading3": "h3"}.get(estilo, "p")
    css, clases = [], []
    if ppr is not None:
        jc = ppr.find(qn("w:jc"))
        if jc is not None:
            css.append("text-align:" + {"center": "center", "both": "justify", "right": "right"}.get(jc.get(qn("w:val")), "left"))
        ind = ppr.find(qn("w:ind"))
        if ind is not None:
            for attr, prop, signo in (("w:left", "padding-left", 1), ("w:hanging", "text-indent", -1)):
                v = ind.get(qn(attr))
                if v:
                    css.append(f"{prop}:{signo * int(v) / 567:.2f}cm")
        esp = ppr.find(qn("w:spacing"))
        if esp is not None and esp.get(qn("w:after")) and int(esp.get(qn("w:after"))) > 100:
            css.append(f"margin-bottom:{int(esp.get(qn('w:after'))) / 20}pt")
        if ppr.find(qn("w:pageBreakBefore")) is not None:
            clases.append("salto")
    anclas = "".join(f"<a id='{i}'></a>" for i in ids)
    del par
    return f"<{etiqueta} class='{' '.join(clases)}' style='{';'.join(css)}'>{anclas}{''.join(cuerpo)}</{etiqueta}>"


def tabla_html(t, parte):
    filas = t.findall(qn("w:tr"))
    anchos = []
    for c in filas[-1].findall(qn("w:tc")):
        w = c.find(qn("w:tcPr") + "/" + qn("w:tcW"))
        anchos.append(int(w.get(qn("w:w"))) if w is not None else 1000)
    total = sum(anchos)
    cols = "".join(f"<col style='width:{a / total:.2%}'>" for a in anchos)
    cabeza, resto = [], []
    for fila in filas:
        celdas = []
        for c in fila.findall(qn("w:tc")):
            shd = c.find(qn("w:tcPr") + "/" + qn("w:shd"))
            fondo = f" style='background:#{shd.get(qn('w:fill'))}'" if shd is not None else ""
            celdas.append(f"<td{fondo}>" + "".join(parrafo_html(p, parte) for p in c.findall(qn("w:p"))) + "</td>")
        destino = cabeza if fila.find(qn("w:trPr") + "/" + qn("w:tblHeader")) is not None else resto
        destino.append("<tr>" + "".join(celdas) + "</tr>")
    ancho_cm = total / 567
    clase = "ancha" if len(anchos) > 2 else "ficha"
    return (f"<table class='{clase}' style='max-width:{ancho_cm:.2f}cm'><colgroup>{cols}</colgroup>"
            f"{'<thead>' + ''.join(cabeza) + '</thead>' if cabeza else ''}<tbody>{''.join(resto)}</tbody></table>")


def documento_html(ruta, paginas_indice=None):
    d = docx.Document(str(ruta))
    parte = d.part
    secciones, actual = [], []
    indice = False
    for el in d.element.body:
        if el.tag == qn("w:p"):
            instr = "".join(x.text or "" for x in el.iter(qn("w:instrText")))
            sect = el.find(qn("w:pPr") + "/" + qn("w:sectPr"))
            if "TOC" in instr:
                indice = True
                actual.append("<div class='indice'>")
            h = parrafo_html(el, parte)
            if indice:
                ancla = next((x.get(qn("w:anchor")) for x in el.iter(qn("w:hyperlink"))), None)
                if ancla:
                    num = "" if paginas_indice is None else str(paginas_indice.get(ancla, ""))
                    actual.append(h.replace("</p>", f"<span>{num or '00'}</span></p>"))
                if any(f.get(qn("w:fldCharType")) == "end" for f in el.iter(qn("w:fldChar"))):
                    actual.append("</div>")
                    indice = False
            elif sect is None or el.findall(qn("w:r")):
                actual.append(h)
            if sect is not None:
                secciones.append((sect, actual))
                actual = []
        elif el.tag == qn("w:tbl"):
            actual.append(tabla_html(el, parte))
        elif el.tag == qn("w:sectPr"):
            secciones.append((el, actual))
    bloques = []
    for sect, contenido in secciones:
        tam = sect.find(qn("w:pgSz"))
        horizontal = int(tam.get(qn("w:w"))) > int(tam.get(qn("w:h")))
        bloques.append(f"<div class='{'horizontal' if horizontal else 'vertical'}'>{''.join(contenido)}</div>")
    return f"<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(bloques)}</body></html>"


def imprimir(texto_html, carpeta, nombre):
    pagina = carpeta / f"{nombre}.html"
    pdf = carpeta / f"{nombre}.pdf"
    pagina.write_text(texto_html, encoding="utf-8")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + tempfile.mkdtemp(),
                    f"--print-to-pdf={pdf}", pagina.as_uri()], check=True, timeout=300, capture_output=True)
    tam = -1
    for _ in range(240):  # Edge escribe el PDF de forma asincrona
        if pdf.exists() and pdf.stat().st_size > 1000 and pdf.stat().st_size == tam:
            return pdf
        tam = pdf.stat().st_size if pdf.exists() else -1
        time.sleep(0.5)
    raise SystemExit("Edge no generó el PDF")


def exportar(ruta):
    ruta = Path(ruta)
    carpeta = Path(tempfile.mkdtemp())
    primero = fitz.open(imprimir(documento_html(ruta), carpeta, "paso1"))
    d = docx.Document(str(ruta))
    anclas = [(h.get(qn("w:anchor")), "".join(t.text for t in h.iter(qn("w:t"))))
              for p in d.element.body.findall(qn("w:p")) for h in p.findall(qn("w:hyperlink"))]
    secciones = [(a, t) for a, t in anclas if a.startswith("SEC")]
    # el destino de cada enlace del índice indica la página real
    destinos = []
    for pagina in primero:
        enlaces = [e for e in pagina.get_links() if e.get("page", -1) >= 0 or e.get("nameddest")]
        if len(enlaces) >= len(secciones):
            for e in sorted(enlaces, key=lambda x: x["from"].y0):
                n = e.get("page", -1)
                if n < 0:
                    n = primero.resolve_names()[e["nameddest"]]["page"]
                destinos.append(int(n) + 1)
            break
    if len(destinos) != len(secciones):
        raise SystemExit(f"No se pudo leer el índice ({len(destinos)} de {len(secciones)})")
    paginas = {a: n for (a, _), n in zip(secciones, destinos)}
    final = fitz.open(imprimir(documento_html(ruta, paginas), carpeta, "paso2"))
    for k, pagina in enumerate(final):
        if k:
            r = pagina.rect
            pagina.insert_text((r.width / 2 - 6, r.height - 22), str(k + 1), fontsize=10, fontname="helv")
    final.set_toc([[1, t, paginas[a]] for a, t in secciones])
    salida = ruta.with_suffix(".pdf")
    final.save(salida, garbage=3, deflate=True)
    horizontales = sum(1 for p in final if p.rect.width > p.rect.height)
    print(f"PDF {salida.name}: {len(final)} páginas ({horizontales} horizontales)")
    print("Índice:", ", ".join(f"{t.split('.')[0]}={paginas[a]}" for a, t in secciones))
    final.close()
    primero.close()
    shutil.rmtree(carpeta, ignore_errors=True)


if __name__ == "__main__":
    exportar(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "G01_Catalogo_Requisitos.docx")
