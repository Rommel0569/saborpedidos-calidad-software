"""Extrae el catalogo de pruebas (ID, requisitos, descripcion) desde los @DisplayName del codigo fuente y,
si existen, los resultados reales de Surefire (target/surefire-reports/*.xml). Fuente unica: el codigo."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PATRON = re.compile(r'@(?:Test|ParameterizedTest)[^\n]*\n\s*@DisplayName\("([A-Z]{2}-\d+)\s*(?:\[([^\]]*)\])?\s*(.*?)"\)', re.S)
PATRON_PT = re.compile(r'@ParameterizedTest\(name\s*=\s*"([A-Z]{2}-\d+)\s*(?:\[([^\]]*)\])?\s*(.*?)"\)')
PATRON_DN = re.compile(r'@DisplayName\("([A-Z]{2}-\d+)\s*(?:\[([^\]]*)\])?\s*(.*?)"\)')


def catalogo(raiz_pruebas):
    """Devuelve lista de dicts: id, reqs, desc, clase."""
    res = {}
    for f in sorted(Path(raiz_pruebas).rglob("*.java")):
        txt = f.read_text(encoding="utf-8")
        for rx in (PATRON_DN, PATRON_PT):
            for m in rx.finditer(txt):
                pid, reqs, desc = m.group(1), (m.group(2) or "").strip(), m.group(3).strip()
                res.setdefault(pid, {"id": pid, "reqs": reqs, "desc": desc, "clase": f.stem})
    orden = lambda x: (x["id"][:2], int(x["id"].split("-")[1]))
    return sorted(res.values(), key=orden)


def resultados(carpeta_reportes):
    """Lee los XML de Surefire y devuelve {clase: {total, fallos, errores, omitidas, tiempo}} y lista de casos."""
    clases, casos = {}, []
    carpeta = Path(carpeta_reportes)
    if not carpeta.exists():
        return clases, casos
    for xml in carpeta.glob("TEST-*.xml"):
        raiz = ET.parse(xml).getroot()
        nombre = raiz.get("name", "").split(".")[-1]
        clases[nombre] = {k: raiz.get(k) for k in ("tests", "failures", "errors", "skipped", "time", "timestamp")}
        for tc in raiz.iter("testcase"):
            estado = "APROBADO"
            if tc.find("failure") is not None:
                estado = "FALLO"
            elif tc.find("error") is not None:
                estado = "ERROR"
            elif tc.find("skipped") is not None:
                estado = "OMITIDO"
            casos.append({"clase": nombre, "nombre": tc.get("name", ""), "estado": estado, "tiempo": tc.get("time")})
    return clases, casos


def mapa_metodos(raiz_pruebas):
    """{(clase, metodo): ID} leyendo el codigo: cada @DisplayName / @ParameterizedTest(name=...) con ID precede a 'void metodo('."""
    mapa = {}
    rx = re.compile(r'(?:@DisplayName\("|@ParameterizedTest\(name\s*=\s*")([A-Z]{2}-\d+)[^\n]*\n(?:[^\n]*\n){0,40}?\s*(?:public\s+)?void\s+(\w+)\s*\(')
    for f in sorted(Path(raiz_pruebas).rglob("*.java")):
        for m in rx.finditer(f.read_text(encoding="utf-8")):
            mapa[(f.stem, m.group(2))] = m.group(1)
    return mapa


def estado_por_id(casos, mapa=None):
    """Mapea ID de prueba -> estado agregado, buscando el ID en el nombre del caso (DisplayName)."""
    out = {}
    for c in casos:
        metodo = re.sub(r"[\(\[].*$", "", c["nombre"])
        pid = (mapa or {}).get((c["clase"], metodo))
        if pid is None:
            m = re.search(r"([A-Z]{2}-\d+)", c["nombre"])
            pid = m.group(1) if m else None
        if pid:
            previo = out.get(pid)
            out[pid] = c["estado"] if previo in (None, "APROBADO") else previo
    return out


if __name__ == "__main__":
    for c in catalogo(sys.argv[1]):
        print(c["id"], c["reqs"], "|", c["desc"][:60])
