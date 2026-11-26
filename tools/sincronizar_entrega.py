"""Regenera PDFs, une el PDF completo y sincroniza ENTREGA con las carpetas de trabajo (ejecutar tras cambiar documentos)."""
import pathlib
import shutil
import sys
import time

import fitz

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
from docx_a_pdf import convertir  # noqa: E402

E = RAIZ / "ENTREGA"
CARPETAS = ["G00_Herramientas", "G01_Requerimientos", "G02_Proceso_Requerimientos", "G03_Analisis", "G04_Dimensionamiento", "G05_Configuracion", "G06_Riesgos",
            "G07_Pruebas_Unitarias", "G08_Rendimiento", "G09_Calidad_Selenium", "Manuales", "Trazabilidad_y_Defectos", "Informe_Final"]
# archivos de trabajo que ya no existen o fueron sustituidos
OBSOLETOS = ["G01_Requerimientos/G01_Respuestas_Elicitacion.xlsx", "G01_Requerimientos/G01_Cronograma_y_Horas_NUEVO.xlsx"]
for o in OBSOLETOS:
    for base in (RAIZ, E):
        f = base / o
        if f.exists():
            f.unlink()

# copiar solo documentos y planillas editables (el resto de ENTREGA ya esta completo)
for c in CARPETAS:
    for patron in ("*.docx", "*.xlsx", "*.puml", "*.py", "*.png", "*.md"):
        for f in (RAIZ / c).glob(patron):
            if f.name.startswith("~$"):
                continue
            destino = E / c / f.name
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, destino)
for sub in ("png", "png_mockups"):
    if (RAIZ / "G01_Requerimientos" / sub).exists():
        shutil.copytree(RAIZ / "G01_Requerimientos" / sub, E / "G01_Requerimientos" / sub, dirs_exist_ok=True)

# PDFs
for d in sorted(E.rglob("*.docx")):
    if d.name.startswith("~$"):
        continue
    pdf = d.with_suffix(".pdf")
    if pdf.exists():
        pdf.unlink()
    try:
        convertir(str(d), str(pdf))
    except Exception:
        pass
    for _ in range(40):
        if pdf.exists() and pdf.stat().st_size > 1000:
            break
        time.sleep(0.5)
    print("PDF", d.name, "OK" if pdf.exists() else "FALTA")

orden = [("Informe_Final", "Informe_Final_SaborPedidos.pdf", "Informe final"), ("Informe_Final", "Dictamen_de_Liberacion.pdf", "Dictamen de liberacion"),
         ("G00_Herramientas", "G00_Fichas_de_Herramientas.pdf", "G00 Fichas de herramientas"), ("G01_Requerimientos", "G01_ERS_SaborPedidos.pdf", "G01 ERS (incluye resultados de elicitacion)"),
         ("G01_Requerimientos", "G01_Instrumentos_Elicitacion.pdf", "G01 Instrumentos de elicitacion (plantilla)")]
for f in sorted((E / "G01_Requerimientos").glob("G01_Instrumentos_Elicitacion_*.pdf")):
    orden.append(("G01_Requerimientos", f.name, "G01 Elicitacion llenada: " + f.stem.replace("G01_Instrumentos_Elicitacion_", "")))
orden += [("G02_Proceso_Requerimientos", "G02_Solicitudes_de_Cambio.pdf", "G02 Solicitudes de cambio y seguimiento"), ("G03_Analisis", "G03_SDD_SaborPedidos.pdf", "G03 SDD"),
          ("G04_Dimensionamiento", "G04_Informe_Dimensionamiento.pdf", "G04 Dimensionamiento"), ("G05_Configuracion", "G05_Informe_Configuracion.pdf", "G05 Configuracion"),
          ("G06_Riesgos", "G06_Informe_Riesgos.pdf", "G06 Riesgos"), ("G07_Pruebas_Unitarias", "G07_Informe_Pruebas_Unitarias.pdf", "G07 Pruebas unitarias"),
          ("G08_Rendimiento", "G08_Informe_Rendimiento.pdf", "G08 Rendimiento"), ("G09_Calidad_Selenium", "G09_Informe_Selenium.pdf", "G09 Selenium"),
          ("Manuales", "Manual_de_Usuario.pdf", "Manual de usuario"), ("Manuales", "Manual_Tecnico.pdf", "Manual tecnico")]
# informes de practica G01-G04 (estructura del enunciado) junto a cada guia
extra = {"G01_ERS_SaborPedidos.pdf": ("G01_Requerimientos", "G01_Informe_Practica.pdf", "G01 Informe de practica"),
         "G02_Solicitudes_de_Cambio.pdf": ("G02_Proceso_Requerimientos", "G02_Informe_Practica.pdf", "G02 Informe de practica"),
         "G03_SDD_SaborPedidos.pdf": ("G03_Analisis", "G03_Informe_Practica.pdf", "G03 Informe de practica"),
         "G04_Informe_Dimensionamiento.pdf": ("G04_Dimensionamiento", "G04_Informe_Practica.pdf", "G04 Informe de practica")}
orden2 = []
for item in orden:
    if item[1] in extra:
        orden2.append(extra[item[1]])
    orden2.append(item)
orden = orden2
out = fitz.open()
toc = []
for carpeta, arch, titulo in orden:
    p = E / carpeta / arch
    if not p.exists():
        print("FALTA", p)
        continue
    toc.append([1, titulo, len(out) + 1])
    out.insert_pdf(fitz.open(p))
out.set_toc(toc)
dest = E / "Informe_Final" / "Informe_Completo_con_anexos.pdf"
out.save(dest)
print(len(out), "paginas en el PDF completo,", round(dest.stat().st_size / 1048576, 1), "MB")
