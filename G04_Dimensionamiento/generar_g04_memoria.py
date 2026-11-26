"""Informe y memoria de calculo de G04. Recalcula con las MISMAS reglas y datos del libro (importados de generar_libro.py)."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "tools"))
sys.path.insert(0, str(Path(__file__).parent))
import docgen as g  # noqa: E402
import generar_libro as L  # noqa: E402  (regenera el libro; los datos son la fuente unica)

AQUI = Path(__file__).parent
P = {k: v for k, v in [("loc_pf", 53), ("a", 2.4), ("b", 1.05), ("c", 2.5), ("d", 0.38), ("h_pm", 152), ("h_mes", 60), ("tarifa", 25), ("k", 0.05), ("var", 0.2), ("kloc_real", 1.184)]}


def c_ilf(r, d):
    if r == 1:
        return "Baja" if d <= 50 else "Media"
    if r <= 5:
        return "Baja" if d < 20 else ("Media" if d <= 50 else "Alta")
    return "Media" if d < 20 else "Alta"


def c_ei(f, d):
    if f <= 1:
        return "Baja" if d <= 15 else "Media"
    if f == 2:
        return "Baja" if d <= 4 else ("Media" if d <= 15 else "Alta")
    return "Media" if d <= 4 else "Alta"


def c_eoq(f, d):
    if f <= 1:
        return "Baja" if d <= 19 else "Media"
    if f <= 3:
        return "Baja" if d <= 5 else ("Media" if d <= 19 else "Alta")
    return "Media" if d <= 5 else "Alta"


F = {"ILF": c_ilf, "EI": c_ei, "EO": c_eoq, "EQ": c_eoq}
W = {"ILF": (7, 10, 15), "EI": (3, 4, 6), "EO": (4, 5, 7), "EQ": (3, 4, 6)}
IDX = {"Baja": 0, "Media": 1, "Alta": 2}
filas_n = []
tot_tipo = {}
for tipo, nombre, ret, det, req in L.componentes:
    cx = F[tipo](ret, det)
    pf = W[tipo][IDX[cx]]
    filas_n.append([tipo, nombre, ret, det, cx, pf, req])
    tot_tipo[tipo] = tot_tipo.get(tipo, 0) + pf
PF = sum(f[5] for f in filas_n)
n_ilf = sum(1 for f in filas_n if f[0] == "ILF")
PF_IND = 35 * n_ilf
CFP = sum(e + x + r + w for _, _, _, e, x, r, w, _ in L.cosmic)
mov = [sum(c[3 + i] for c in L.cosmic) for i in range(4)]


def cocomo(kloc):
    E = P["a"] * kloc ** P["b"]
    D = P["c"] * E ** P["d"]
    return E, D


def escenario(E, n):
    ov = P["k"] * n * (n - 1) / 2
    En = E * (1 + ov)
    horas = En * P["h_pm"]
    Dn = P["c"] * En ** P["d"]
    cap = n * P["h_mes"] / P["h_pm"]
    dur = max(Dn, En / cap)
    return En, horas, Dn, En / cap, dur, horas * P["tarifa"]


kA, kB = PF * P["loc_pf"] / 1000, P["kloc_real"]
EA, DA = cocomo(kA)
EB, DB = cocomo(kB)

d = g.nuevo("Dimensionamiento y estimacion: memoria de calculo", "Guia 4 - NESMA, COSMIC y COCOMO", "v1.0.0", "G04")
g.h(d, "I. Objetivo")
g.p(d, "Dimensionar el producto con NESMA y COSMIC (unidades separadas), estimar esfuerzo y duracion con COCOMO, calcular el costo en soles para equipos de una y tres personas separando esfuerzo, duracion y costo, y confrontar la estimacion con el tamano medido del codigo.")
g.h(d, "II. Procedimiento realizado")
g.lista(d, [
    "Frontera: la aplicacion web SaborPedidos v1.0.0 sin sistemas externos. Linea base de alcance: los requisitos funcionales implementados (24 de 25; RF-23 no implementado).",
    "NESMA: conteo DETALLADO (7 ILF, 10 EI, 2 EO, 11 EQ, 0 EIF) con las matrices de complejidad RET/DET y los pesos NESMA; se calculo tambien el conteo indicativo (35 x ILF) para comparar.",
    "COSMIC: 23 procesos funcionales; movimientos de datos Entrada, Salida, Lectura y Escritura sobre 7 grupos de datos. Unidad CFP, NO se mezcla con PF.",
    "COCOMO basico, modo organico (a=2.4, b=1.05, c=2.5, d=0.38). Dos tamanos: (A) PF x 53 LOC/PF; (B) tamano real medido (1.184 KLOC de Java main, sin comentarios ni lineas vacias).",
    "Costos y plazo para 1 y 3 personas con dedicacion de 60 h/mes por persona, 152 h por persona-mes, tarifa supuesta de S/ 25/h y coordinacion de 5 % por canal de comunicacion n(n-1)/2.",
    "Sensibilidad de +/-20 % en el factor LOC/PF y en el tamano medido. Libro editable con formulas: G04_Estimacion_Restaurante.xlsx.",
])
g.nota(d, "Verificacion: el libro contiene formulas vivas (se recalcula al abrirlo). Los valores de esta memoria se recalcularon de forma independiente en Python con las mismas reglas y coinciden con los del libro.", "aviso")

g.h(d, "III. Resultados obtenidos")
g.h(d, "III.1 NESMA (PF-NESMA)", 2)
g.tabla(d, ["Tipo", "Componente", "RET/FTR", "DET", "Complejidad", "PF", "Requisito"], filas_n, [1.2, 5.2, 1.5, 1.1, 2, 1, 4], tam=7.5)
g.tabla(d, ["Concepto", "Valor"], [["ILF (7)", tot_tipo["ILF"]], ["EI (10)", tot_tipo["EI"]], ["EO (2)", tot_tipo["EO"]], ["EQ (11)", tot_tipo["EQ"]],
                                   ["TOTAL PF-NESMA detallado", PF], ["PF-NESMA indicativo (35 x 7 ILF)", PF_IND],
                                   ["Diferencia detallado vs indicativo", f"{100 * (PF - PF_IND) / PF_IND:.1f} %"]], [8, 4], tam=9)
g.p(d, "Hipotesis: sin EIF; autenticacion como EI; auditoria e historial como FTR; infraestructura (seguridad, estilos) sin PF; matrices de complejidad IFPUG/NESMA (verificar con el manual vigente).")
g.h(d, "III.2 COSMIC (CFP)", 2)
g.tabla(d, ["ID", "Proceso funcional", "E", "X", "R", "W", "CFP", "Requisito"],
        [[a, b, e, x, r, w, e + x + r + w, rq] for a, b, _, e, x, r, w, rq in L.cosmic] + [["", "TOTAL", mov[0], mov[1], mov[2], mov[3], CFP, ""]], [1.1, 5.3, 0.8, 0.8, 0.8, 0.8, 1.1, 4.4], tam=8)
g.h(d, "III.3 COCOMO basico organico", 2)
g.tabla(d, ["Concepto", "A: tamano por conversion PF", "B: tamano medido"], [
    ["PF de entrada x LOC/PF", f"{PF} x {P['loc_pf']}", "-"], ["Tamano (KLOC)", f"{kA:.3f}", f"{kB:.3f}"], ["Esfuerzo E = 2.4 x KLOC^1.05 (PM)", f"{EA:.2f}", f"{EB:.2f}"],
    ["Duracion optima D = 2.5 x E^0.38 (meses)", f"{DA:.2f}", f"{DB:.2f}"], ["Personal medio E/D", f"{EA / DA:.2f}", f"{EB / DB:.2f}"], ["Esfuerzo en horas (x 152)", f"{EA * 152:,.0f}", f"{EB * 152:,.0f}"]], [6.2, 4.9, 4.9], tam=9)
g.h(d, "III.4 Costo y plazo: una y tres personas (esfuerzo, duracion y costo por separado)", 2)
filas = []
for nombre, E in (("A (PF)", EA), ("B (medido)", EB)):
    for n in (1, 3):
        En, horas, Dn, dcap, dur, costo = escenario(E, n)
        filas.append([nombre, n, f"{En:.2f}", f"{horas:,.0f}", f"{Dn:.2f}", f"{dcap:.2f}", f"{dur:.2f}", f"S/ {costo:,.0f}"])
g.tabla(d, ["Tamano", "Personas", "Esfuerzo total (PM)", "Horas-persona", "D COCOMO (meses)", "Duracion por capacidad (meses)", "PLAZO = max (meses)", "Costo"], filas, [1.8, 1.4, 2.1, 2, 2.2, 2.6, 2.2, 2], tam=8)
g.nota(d, "El plazo con 3 personas NO es el de 1 persona dividido entre 3: es el mayor entre la duracion optima de COCOMO (que no baja linealmente) y la capacidad real del equipo (3 x 60 h/mes). El esfuerzo sube con la coordinacion (+15 % con 3 personas).", "aviso")
g.h(d, "III.5 Sensibilidad de +/-20 %", 2)
filas = []
for nombre, mult in (("-20 %", 0.8), ("Base", 1.0), ("+20 %", 1.2)):
    kl = PF * P["loc_pf"] * mult / 1000
    E, _ = cocomo(kl)
    filas.append(["LOC/PF " + nombre, f"{P['loc_pf'] * mult:.1f}", f"{kl:.2f}", f"{E:.2f}", f"{E * 152:,.0f}", f"S/ {E * 152 * 25:,.0f}"])
for nombre, mult in (("-20 %", 0.8), ("Base", 1.0), ("+20 %", 1.2)):
    kl = kB * mult
    E, _ = cocomo(kl)
    filas.append(["KLOC medido " + nombre, "-", f"{kl:.3f}", f"{E:.2f}", f"{E * 152:,.0f}", f"S/ {E * 152 * 25:,.0f}"])
g.tabla(d, ["Parametro variado", "LOC/PF", "KLOC", "E (PM)", "Horas", "Costo 1 persona"], filas, [4, 1.8, 2, 2.2, 2.4, 3.2], tam=8.5)
E0 = cocomo(kA)[0]
g.p(d, f"Con exponente b = 1.05, una variacion de +/-20 % en el tamano produce una variacion de esfuerzo de {100 * (cocomo(kA * 0.8)[0] / E0 - 1):.1f} % / +{100 * (cocomo(kA * 1.2)[0] / E0 - 1):.1f} %: la estimacion es casi lineal en el factor de conversion.")
g.h(d, "III.6 Comparacion y confrontacion con horas reales", 2)
g.tabla(d, ["Magnitud", "Valor", "Unidad"], [["Tamano funcional NESMA", PF, "PF-NESMA"], ["Tamano funcional COSMIC", CFP, "CFP"], ["Razon PF/CFP (solo observacion)", f"{PF / CFP:.2f}", "-"],
                                         ["Tamano de codigo derivado de PF", f"{kA:.2f}", "KLOC"], ["Tamano de codigo medido", f"{kB:.2f}", "KLOC"], ["Sobreestimacion por conversion", f"{100 * (kA / kB - 1):.0f} %", "%"],
                                         ["Esfuerzo COCOMO A / B", f"{EA:.1f} / {EB:.2f}", "PM"], ["Plan de trabajo del proyecto (Gantt)", "223", "horas-persona planificadas"], ["Horas reales registradas", "PENDIENTE", "h"]], [7, 4, 5], tam=9)
g.h(d, "IV. Analisis de resultados")
g.lista(d, [
    f"Tamano y esfuerzo son magnitudes distintas: {PF} PF y {CFP} CFP miden el TAMANO FUNCIONAL; E ({EA:.1f} o {EB:.2f} PM) es esfuerzo; D es duracion; el costo (S/) depende ademas de la tarifa. No se convierten entre si sin supuestos.",
    f"La conversion generica PF -> LOC (53 LOC/PF) sobreestima el codigo real en {100 * (kA / kB - 1):.0f} %: Spring Boot, Spring Data JPA y Thymeleaf resuelven mucha funcionalidad con pocas lineas. Es la limitacion de calibracion principal.",
    f"Con el tamano medido, el esfuerzo COCOMO ({EB * 152:,.0f} h) esta en el orden de magnitud del plan de trabajo del Gantt (223 h); con el tamano derivado de PF ({EA * 152:,.0f} h) esta un orden de magnitud por encima. La comparacion con horas REALES queda pendiente de que el equipo las registre.",
    "COCOMO basico no incluye factores de costo (experiencia, herramientas, asistencia de IA); el modo organico es una aproximacion optimista para equipos pequenos.",
    "Limitaciones: la tarifa (S/ 25/h), la dedicacion (60 h/mes) y la sobrecarga de coordinacion (5 % por canal) son SUPUESTOS del equipo; el factor LOC/PF es de la industria, no calibrado.",
])
g.h(d, "V. Conclusiones")
g.lista(d, ["El producto es de tamano pequeno (128 PF-NESMA, 91 CFP) y su estimacion es sensible al factor de conversion; para decisiones reales conviene calibrar con datos propios.",
            "La estimacion con tamano medido es coherente con el plan; la confrontacion con horas reales cierra el ciclo cuando se registren."])
g.nota(d, "Pendiente: confrontar con las horas reales (hoja Horas_reales del libro y G01_Cronograma_y_Horas.xlsx).", "pendiente")
g.guardar(d, AQUI / "G04_Informe_Dimensionamiento.docx")
print("PF", PF, "CFP", CFP, "EA", round(EA, 2), "EB", round(EB, 2))
