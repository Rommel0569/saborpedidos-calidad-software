"""Convierte .docx a PDF sin Word: mammoth (docx->HTML con imagenes incrustadas) + Microsoft Edge sin cabeza (HTML->PDF)."""
import subprocess, sys, tempfile, pathlib, mammoth

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """<style>
@page { size: A4; margin: 16mm 14mm; }
body { font-family: Calibri, Arial, sans-serif; font-size: 10.5pt; color: #111; }
h1 { font-size: 17pt; color: #1F3864; border-bottom: 2px solid #1F3864; padding-bottom: 3px; margin-top: 18px; page-break-after: avoid; }
h2 { font-size: 13.5pt; color: #1F3864; page-break-after: avoid; } h3 { font-size: 11.5pt; color: #1F3864; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; table-layout: auto; margin: 6px 0 12px; font-size: 8.5pt; }
td, th { border: 1px solid #9aa5b8; padding: 3px 5px; vertical-align: top; word-wrap: break-word; }
tr:first-child td, th { background: #1F3864; color: #fff; font-weight: bold; }
img { max-width: 100%; height: auto; display: block; margin: 8px auto; page-break-inside: avoid; }
tr { page-break-inside: avoid; } p { margin: 4px 0; }
</style>"""

def convertir(docx, pdf):
    with open(docx, "rb") as f:
        html = mammoth.convert_to_html(f).value
    tmp = pathlib.Path(tempfile.mkdtemp()) / "doc.html"
    tmp.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'>{CSS}</head><body>{html}</body></html>", encoding="utf-8")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + tempfile.mkdtemp(), f"--print-to-pdf={pdf}", tmp.as_uri()],
                   check=True, timeout=180, capture_output=True)

if __name__ == "__main__":
    convertir(sys.argv[1], sys.argv[2]); print("PDF:", sys.argv[2])
