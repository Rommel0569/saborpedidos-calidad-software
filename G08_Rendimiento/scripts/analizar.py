"""Analiza resultados JMeter (.jtl) y monitoreo (CPU/memoria): percentiles por transaccion y fase, errores, throughput, graficos.
Uso: python analizar.py <etiqueta> <escenario>   (lee resultados/<etiqueta>/<escenario>/resultados.jtl y monitoreo.csv)"""
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BASE = Path(__file__).resolve().parents[1] / "resultados"

# Fases (segundos desde el inicio) por escenario, segun el perfil documentado
FASES = {
    "carga": [("Rampa (0-30 s)", 0, 30), ("Estable (30-300 s)", 30, 300)],
    "estres": [("Nivel 1: 10 usuarios", 0, 180), ("Nivel 2: 25 usuarios", 180, 360), ("Nivel 3: 50 usuarios", 360, 540)],
    "pico": [("Base 10 usuarios (0-120 s)", 0, 120), ("Subida a 50 (120-130 s)", 120, 130), ("Pico 50 usuarios (130-240 s)", 130, 240), ("Retorno a 10 (240-360 s)", 240, 360)],
    "estabilidad": [("Minutos 1-5", 30, 300), ("Minutos 6-10", 300, 600), ("Minutos 11-15", 600, 900)],
}


def pct(valores, p):
    if not valores:
        return 0
    v = sorted(valores)
    return v[min(len(v) - 1, int(len(v) * p / 100))]


def resumen(filas, duracion):
    el = [int(r["elapsed"]) for r in filas]
    err = sum(1 for r in filas if r["success"] != "true")
    return {
        "muestras": len(filas), "errores": err, "error_pct": round(100 * err / max(1, len(filas)), 2),
        "media": round(statistics.mean(el)) if el else 0, "p50": pct(el, 50), "p90": pct(el, 90), "p95": pct(el, 95), "p99": pct(el, 99),
        "max": max(el) if el else 0, "throughput": round(len(filas) / duracion, 1) if duracion else 0,
    }


def analizar(etiqueta, escenario):
    carpeta = BASE / etiqueta / escenario
    jtl = carpeta / "resultados.jtl"
    if not jtl.exists():
        return None
    filas = list(csv.DictReader(open(jtl, encoding="utf-8", errors="ignore")))
    if not filas:
        return None
    t0 = min(int(r["timeStamp"]) for r in filas)
    for r in filas:
        r["_t"] = (int(r["timeStamp"]) - t0) / 1000.0
    fin = max(r["_t"] for r in filas)
    res = {"etiqueta": etiqueta, "escenario": escenario, "duracion_s": round(fin), "global": resumen(filas, fin)}

    por_tx = defaultdict(list)
    for r in filas:
        por_tx[r["label"]].append(r)
    res["transacciones"] = {k: resumen(v, fin) for k, v in sorted(por_tx.items())}
    criticas = [f for f in filas if f["label"].split(" ")[0] in ("T1", "T2", "T3")]
    res["criticas"] = resumen(criticas, fin)

    res["fases"] = []
    for nombre, a, b in FASES.get(escenario, []):
        sub = [r for r in filas if a <= r["_t"] < b]
        if sub:
            res["fases"].append({"fase": nombre, **resumen(sub, b - a)})

    codigos = defaultdict(int)
    for r in filas:
        if r["success"] != "true":
            codigos[f'{r["label"].split(" ")[0]}:{r["responseCode"]}'] += 1
    res["errores_por_codigo"] = dict(codigos)

    # monitoreo
    mon = carpeta / "monitoreo.csv"
    if mon.exists():
        m = list(csv.DictReader(open(mon)))
        cpu = [float(x["cpu_pct"]) for x in m]
        mem = [float(x["memoria_mb"]) for x in m]
        if cpu:
            res["recursos"] = {"cpu_media": round(statistics.mean(cpu), 1), "cpu_max": max(cpu), "mem_inicial": mem[0], "mem_final": mem[-1], "mem_max": max(mem),
                               "muestras": len(cpu), "nucleos_logicos": 20}
    # graficos
    (carpeta / "graficos").mkdir(exist_ok=True)
    vent = 10
    nb = int(fin // vent) + 1
    lat = [[] for _ in range(nb)]
    cnt = [0] * nb
    for r in filas:
        i = int(r["_t"] // vent)
        lat[i].append(int(r["elapsed"]))
        cnt[i] += 1
    xs = [i * vent for i in range(nb)]
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True)
    ax[0].plot(xs, [statistics.mean(v) if v else None for v in lat], label="media (ms)", color="#2764c5")
    ax[0].plot(xs, [pct(v, 95) if v else None for v in lat], label="p95 (ms)", color="#b5342b")
    ax[0].axhline(2000, color="#888", ls="--", lw=.8, label="umbral p95 = 2000 ms")
    ax[0].set_ylabel("Tiempo de respuesta (ms)")
    ax[0].set_title(f"{escenario} [{etiqueta}] - respuesta y rendimiento por ventana de {vent} s")
    ax[0].legend(loc="upper left", fontsize=8)
    ax[0].grid(alpha=.3)
    ax[1].plot(xs, [c / vent for c in cnt], color="#1f8f55")
    ax[1].set_ylabel("Throughput (solicitudes/s)")
    ax[1].set_xlabel("Tiempo (s)")
    ax[1].grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(carpeta / "graficos" / "respuesta_throughput.png", dpi=110)
    plt.close(fig)
    if mon.exists() and cpu:
        fig, ax = plt.subplots(2, 1, figsize=(10, 4.6), sharex=True)
        xs2 = [i * 5 for i in range(len(cpu))]
        ax[0].plot(xs2, cpu, color="#c9871b")
        ax[0].set_ylabel("CPU del proceso (% de 20 nucleos)")
        ax[0].grid(alpha=.3)
        ax[1].plot(xs2, mem, color="#6a45c2")
        ax[1].set_ylabel("Memoria (MB)")
        ax[1].set_xlabel("Tiempo (s)")
        ax[1].grid(alpha=.3)
        fig.tight_layout()
        fig.savefig(carpeta / "graficos" / "cpu_memoria.png", dpi=110)
        plt.close(fig)
    (carpeta / "resumen.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = analizar(sys.argv[1], sys.argv[2])
    print(json.dumps(r, indent=1, ensure_ascii=False) if r else "sin datos")
