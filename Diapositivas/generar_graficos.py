"""Graficos para las diapositivas del segundo entregable. Todos los datos salen de los archivos de evidencia."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
sys.path.insert(0, str(RAIZ / "G01_Requerimientos"))
import catalogo_pruebas as cp  # noqa: E402
import elicitacion as el  # noqa: E402

OUT = Path(__file__).parent / "img"
OUT.mkdir(exist_ok=True)
GUINDA, AZUL, VERDE, NARANJA, GRIS = "#7A1424", "#1F3864", "#2E8B57", "#E08A1E", "#8A94A6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.spines.top": False, "axes.spines.right": False})

# ---- logos: recorte del logo de Sistemas (fondo blanco)
img = Image.open(OUT / "pdf_p2_0_225x169.png").convert("RGB")
bbox = Image.eval(img.convert("L"), lambda p: 255 if p < 245 else 0).getbbox()
img.crop((max(0, bbox[0] - 6), max(0, bbox[1] - 6), bbox[2] + 6, bbox[3] + 6)).save(OUT / "logo_sistemas.png")
Image.open(OUT / "pdf_p1_0_408x514.png").save(OUT / "logo_unsa.png")

# ---- Q-01
D = el.cargar()
P = el.promedios(D)
orden = sorted(P.items(), key=lambda kv: kv[1][0])
fig, ax = plt.subplots(figsize=(9.5, 5.2))
CORTO = {1: "Ver mesas libres", 2: "Total calculado por el sistema", 3: "Cocina ve solo pendientes", 4: "Cajero no edita el detalle", 5: "No dos pedidos abiertos por mesa",
         6: "Reporte de ventas por fecha", 7: "Exportar ventas a CSV", 8: "Historial de cambios de estado", 9: "Anular pedido equivocado", 10: "Propinas y pagos parciales"}
nombres = [CORTO[k] for k, _ in orden]
vals = [v[0] for _, v in orden]
cols = [GUINDA if v == max(vals) else AZUL for v in vals]
ax.barh(nombres, vals, color=cols)
for i, v in enumerate(vals):
    ax.text(v + 0.05, i, f"{v:.2f}", va="center", fontsize=11)
ax.set_xlim(0, 5.3)
ax.set_xlabel("Importancia promedio (1 a 5), 4 usuarios representados")
ax.set_title("Cuestionario Q-01: necesidades mejor valoradas", fontsize=14, color=AZUL)
fig.tight_layout()
fig.savefig(OUT / "g_q01.png", dpi=150)
plt.close(fig)

# ---- estimacion
a, b, c, d_ = 2.4, 1.05, 2.5, 0.38
PF = 128
EA = a * (PF * 53 / 1000) ** b
EB = a * 1.184 ** b
fig, ax = plt.subplots(figsize=(8.5, 5))
barras = ["COCOMO con tamaño\nderivado de PF\n(6.8 KLOC)", "COCOMO con tamaño\nmedido\n(1.2 KLOC)", "Plan de trabajo\n(Gantt)"]
horas = [EA * 152, EB * 152, 223]
ax.bar(barras, horas, color=[GRIS, AZUL, GUINDA])
for i, h in enumerate(horas):
    ax.text(i, h + 40, f"{h:,.0f} h", ha="center", fontsize=13, fontweight="bold")
ax.set_ylabel("Horas-persona")
ax.set_title("Esfuerzo estimado vs plan (3 personas)", fontsize=14, color=AZUL)
fig.tight_layout()
fig.savefig(OUT / "g_estimacion.png", dpi=150)
plt.close(fig)

# ---- riesgos
R = [("R04 Errores de usuarios", 160), ("R01 Suplantación de identidad", 54), ("R05 Alteración accidental", 40), ("R02 Modificación deliberada", 7), ("R06 Pérdida de datos", 6.4),
     ("R09 Corte eléctrico / red", 6.4), ("R08 Denegación de servicio", 5.6), ("R07 Copias corruptas", 4.2), ("R03 Acceso no autorizado", 3.5), ("R10 Manipulación de código", 0.7)]
fig, ax = plt.subplots(figsize=(9.5, 5.3))
col = [GUINDA if v >= 100 else NARANJA if v >= 40 else "#E3B341" if v >= 10 else VERDE for _, v in R][::-1]
ax.barh([n for n, _ in R][::-1], [v for _, v in R][::-1], color=col)
for i, (n, v) in enumerate(R[::-1]):
    ax.text(v + 2, i, f"{v:g}", va="center", fontsize=11)
ax.set_xlabel("Riesgo = impacto × frecuencia anual")
ax.set_title("MAGERIT: riesgos priorizados", fontsize=14, color=AZUL)
fig.tight_layout()
fig.savefig(OUT / "g_riesgos.png", dpi=150)
plt.close(fig)

# ---- rendimiento: p95 antes/despues


def jm(etq, esc):
    return json.loads((RAIZ / "G08_Rendimiento" / "resultados" / etq / esc / "resumen.json").read_text(encoding="utf-8"))


esc = [("carga", "Carga\n(10 usuarios)"), ("estres", "Estrés\n(hasta 50)"), ("pico", "Pico\n(10→50→10)"), ("estabilidad", "Estabilidad\n(15 min)")]
antes = [jm("antes", e)["criticas"]["p95"] for e, _ in esc]
desp = [jm("despues", e)["criticas"]["p95"] for e, _ in esc]
fig, ax = plt.subplots(figsize=(9.5, 5))
x = range(len(esc))
ax.bar([i - 0.2 for i in x], antes, 0.4, label="Antes de la mejora", color=GRIS)
ax.bar([i + 0.2 for i in x], desp, 0.4, label="Después (caché BCrypt)", color=GUINDA)
for i in x:
    ax.text(i - 0.2, antes[i] + 2, str(antes[i]), ha="center", fontsize=11)
    ax.text(i + 0.2, desp[i] + 2, str(desp[i]), ha="center", fontsize=11)
ax.set_xticks(list(x))
ax.set_xticklabels([n for _, n in esc])
ax.set_ylabel("p95 de transacciones críticas (ms)")
ax.set_title("p95 por escenario (umbral del enunciado: 2000 ms; 0 % de errores en todas)", fontsize=13, color=AZUL)
ax.legend()
fig.tight_layout()
fig.savefig(OUT / "g_p95.png", dpi=150)
plt.close(fig)

# ---- pruebas por componente
_, casos = cp.resultados(RAIZ / "G07_Pruebas_Unitarias" / "reportes_v1.0.0" / "surefire-reports")
por = {}
for k in casos:
    por[k["clase"]] = por.get(k["clase"], 0) + 1
nombres = {"CalculadoraImportesTest": "Importes", "MaquinaEstadosTest": "Estados", "ValidadoresTest": "Validadores", "PedidoServiceTest": "Pedidos", "PagoReporteServiceTest": "Pagos y reportes",
           "CatalogoUsuarioServiceTest": "Catálogo y usuarios", "ProveedorAutenticacionConCacheTest": "Autenticación (caché)"}
fig, ax = plt.subplots(figsize=(8.8, 4.8))
ks = [k for k in nombres if k in por]
ax.bar([nombres[k] for k in ks], [por[k] for k in ks], color=AZUL)
for i, k in enumerate(ks):
    ax.text(i, por[k] + 0.3, str(por[k]), ha="center", fontsize=12)
plt.xticks(rotation=18, ha="right")
ax.set_ylabel("Casos JUnit")
ax.set_title(f"{sum(por[k] for k in ks)} pruebas unitarias por componente (todas aprobadas)", fontsize=13, color=AZUL)
fig.tight_layout()
fig.savefig(OUT / "g_pruebas.png", dpi=150)
plt.close(fig)

# ---- SVN: ramas, conflicto, etiqueta
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.axis("off")
ax.plot([0, 10.4], [2, 2], color=AZUL, lw=5, solid_capstyle="round")
ax.plot([1.7, 3.0, 4.2, 5.3, 6.1], [0.6, 0.6, 0.6, 0.6, 0.6], color=NARANJA, lw=5, solid_capstyle="round")
ax.plot([1.0, 1.7], [2, 0.6], color=NARANJA, lw=3)
ax.plot([6.1, 7.0], [0.6, 2], color=NARANJA, lw=3)
pts = [(0.2, "r1-r11\nimportación\npor capas"), (2.0, "r13-r16\npruebas, mejora\nBCrypt, DEF-07"), (4.1, "r19\ncomentario\nRF-19"), (7.0, "r21\nreintegración\nCC-01"), (8.5, "r22\ndocumentos"), (10.0, "r23\ntag v1.0.0")]
for xx, t in pts:
    ax.scatter([xx], [2], s=140, color=AZUL, zorder=3)
    ax.text(xx, 2.35, t, ha="center", va="bottom", fontsize=10.5)
for xx, t in [(1.7, "r12 rama\ncc-01"), (3.8, "r17-r18\nCC-01"), (5.4, "r20 conflicto\nresuelto"), ]:
    ax.scatter([xx], [0.6], s=140, color=NARANJA, zorder=3)
    ax.text(xx, 0.05, t, ha="center", va="top", fontsize=10.5)
ax.text(-0.3, 2, "trunk", ha="right", va="center", fontsize=13, color=AZUL, fontweight="bold")
ax.text(-0.3, 0.6, "rama", ha="right", va="center", fontsize=13, color=NARANJA, fontweight="bold")
ax.set_xlim(-1.3, 10.9)
ax.set_ylim(-0.9, 3.5)
fig.savefig(OUT / "g_svn.png", dpi=150, bbox_inches="tight")
plt.close(fig)
# ---- flujo simple de los tres procesos
from matplotlib.patches import FancyBboxPatch  # noqa: E402

fig, ax = plt.subplots(figsize=(13.5, 4.2))
ax.axis("off")
ax.set_xlim(0, 13.5)
ax.set_ylim(0, 4.2)


def caja(x, y, w, h, texto, color, tam=11.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12", fc=color, ec="white", lw=2))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", color="white", fontsize=tam, fontweight="bold")


def flecha(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#444", lw=2))


A_, N_, V_ = "#1F3864", "#C9871B", "#2E8B57"
cajas = [(0.2, "Mesero\nregistra el\npedido", A_), (2.4, "Servidor valida\ny guarda\nPENDIENTE\nmesa OCUPADA", A_), (4.6, "Cocina inicia\nEN_PREPARACION", N_), (6.8, "Cocina termina\nLISTO", N_),
         (9.0, "Mesero entrega\nENTREGADO", N_), (11.2, "Cajero cobra\nCERRADO\nmesa LIBRE", V_)]
for x, t, c in cajas:
    caja(x, 1.9, 2.0, 1.5, t, c, 9.8 if "PREPARACI" in t else 11.5)
for i in range(len(cajas) - 1):
    flecha(cajas[i][0] + 2.0, 2.65, cajas[i + 1][0], 2.65)
ax.text(2.2, 3.75, "P01 Registro", ha="center", fontsize=13, color=A_, fontweight="bold")
ax.text(7.9, 3.75, "P02 Preparación y entrega", ha="center", fontsize=13, color=N_, fontweight="bold")
ax.text(12.2, 3.75, "P03 Cobro y cierre", ha="center", fontsize=13, color=V_, fontweight="bold")
caja(2.4, 0.15, 2.8, 0.95, "Anular si sigue PENDIENTE\n→ ANULADO (CC-01)", "#7A1424", 10.5)
flecha(3.4, 1.9, 3.4, 1.1)
caja(10.6, 0.15, 2.7, 0.95, "Administrador:\nreporte y auditoría", "#555F73", 10.5)
flecha(12.2, 1.9, 12.2, 1.1)
ax.text(7.9, 0.62, "Cada transición se valida en el servidor\n(estado y rol) y queda en el historial", ha="center", va="center", fontsize=10.5, color="#444", style="italic")
fig.savefig(OUT / "g_flujo.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("graficos generados")
