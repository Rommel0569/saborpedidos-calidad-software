"""Lee los 4 documentos de elicitacion llenados por el equipo (E-01 entrevista, Q-01 cuestionario, O-01 observacion, hallazgos).
Fuente unica de los resultados de elicitacion para la ERS, G02 y el informe final."""
import glob
from pathlib import Path

import docx

AQUI = Path(__file__).parent
ROL_CLAVE = {"Administrador": "Administrador / propietario", "Mesero": "Mesero", "Cocina": "Cocina", "Cajero": "Cajero"}


def _tabla(d, i):
    return [[c.text.strip().replace("\n", " ") for c in r.cells] for r in d.tables[i].rows]


def cargar():
    res = []
    for f in sorted(glob.glob(str(AQUI / "G01_Instrumentos_Elicitacion_*.docx"))):
        d = docx.Document(f)
        datos = {r[0]: r[1] for r in _tabla(d, 1)[1:]}
        entrevista = [r for r in _tabla(d, 2)[1:] if len(r) >= 4 and r[1]]
        cuest = []
        for r in _tabla(d, 3)[1:]:
            nota = next((k for k, v in enumerate(r[2:7], 1) if v.upper().startswith("X")), None)
            cuest.append({"n": r[0], "necesidad": r[1], "nota": nota, "comentario": r[7] if len(r) > 7 else ""})
        obs = _tabla(d, 4)[1:]
        hall = [r for r in _tabla(d, 5)[1:] if r[0]]
        participante = datos.get("Participante / cargo", "")
        nombre, rol = (participante.split(" / ") + [""])[:2]
        res.append({"archivo": Path(f).name, "fecha": datos.get("Fecha", ""), "entrevistador": datos.get("Entrevistador", ""), "establecimiento": datos.get("Establecimiento", ""), "participante": nombre, "rol": rol,
                    "tipo": "Representado" if "[X] usuario representado" in datos.get("Tipo de participante", "") else ("Real" if "[X] usuario real" in datos.get("Tipo de participante", "") else "?"),
                    "entrevista": entrevista, "cuestionario": cuest, "observacion": obs, "hallazgos": hall})
    return res


def promedios(datos):
    """{numero_necesidad: (promedio, [notas por participante en el orden de datos])}"""
    out = {}
    for i in range(10):
        notas = [d["cuestionario"][i]["nota"] for d in datos]
        v = [n for n in notas if n]
        out[i + 1] = (round(sum(v) / len(v), 2) if v else None, notas, datos[0]["cuestionario"][i]["necesidad"])
    return out


if __name__ == "__main__":
    D = cargar()
    for d in D:
        print(d["rol"], d["tipo"], len(d["entrevista"]), "resp.", len(d["hallazgos"]), "hallazgos")
    for k, (p, n, t) in promedios(D).items():
        print(k, p, n, t)
