"""Gráficos de las partes de Fran (IPS y Perspectivas), con la paleta de la sección 5."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
NAVY, SLATE, MID, TAN, BEIGE, RED, GREEN, GRAY = "#193C50", "#527C91", "#315D78", "#B6A477", "#D7CBAE", "#A44F47", "#367E68", "#5F6B73"
plt.rcParams.update({"font.family": "Caladea", "font.size": 11, "axes.edgecolor": "#BBBBBB", "savefig.dpi": 220})
fmt = lambda v, d=1: f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def titulo(fig, t, sub=None):
    fig.text(0.02, 0.965, t.upper(), fontsize=11.5, fontweight="bold", color=GRAY, va="top")
    if sub: fig.text(0.02, 0.915, sub, fontsize=9.5, color=GRAY, va="top", style="italic")

def barras_redondeadas(ax, y, w, colors, h=0.62):
    for yi, wi, c in zip(y, w, colors):
        ax.add_patch(FancyBboxPatch((0, yi - h / 2), wi, h, boxstyle="round,pad=0,rounding_size=0.18", fc=c, ec="none",
                                    mutation_aspect=1 / max(ax.get_xlim()[1], 1) * 8))

# ---------- 6.D Palancas ----------
def palancas():
    filas = [("Plan actual", 40.8, BEIGE, "Hoy"), None,
             ("Herencia 20% menor", 44.1, "#C9DAE6", "Ajustar metas"), ("Villarrica 20% más barata", 50.8, "#8FB0C6", "Ajustar metas"),
             ("Villarrica en el año 30", 51.2, SLATE, "Ajustar metas"), ("Herencia USD 250 mil + Villarrica −25%", 64.2, NAVY, "Ajustar metas"), None,
             ("Aporte de USD 15 mil al año", 59.7, "#7FB39E", "Aportar más"), ("Aporte de USD 20 mil al año", 73.9, GREEN, "Aportar más"), None,
             ("Aporte 15 mil + Villarrica −10%\n+ herencia −20%", 68.1, TAN, "Combinar")]
    fig, ax = plt.subplots(figsize=(8.6, 5.6)); fig.subplots_adjust(left=0.36, right=0.93, top=0.86, bottom=0.14)
    titulo(fig, "Probabilidad de cumplir las tres metas · palancas", "Pesos del 16-nov, con el aporte de noviembre y la cobertura a su costo real · 20.000 escenarios")
    y, ys, labs = 0, [], []
    for f in filas:
        if f is None: y -= 0.55; continue
        n, v, c, g = f
        ax.barh(y, v, height=0.62, color=c)
        ax.text(v + 0.8, y, fmt(v) + "%", va="center", fontsize=11.5, fontweight="bold", color=NAVY)
        ys.append(y); labs.append(n); y -= 1
    ax.axvline(40.8, color=GRAY, lw=0.8, ls=(0, (3, 3))); ax.text(40.8, ys[-1] - 0.62, "hoy: 40,8%", ha="center", fontsize=8.5, color=GRAY)
    ax.set_yticks(ys, labs, fontsize=10.5); ax.set_ylim(ys[-1] - 0.9, ys[0] + 0.5); ax.set_xlim(0, 85); ax.set_xticks([])
    for s in ("top", "right", "bottom", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    hs = [Patch(color=BEIGE, label="Hoy"), Patch(color=SLATE, label="Ajustar metas"), Patch(color=GREEN, label="Aportar más"), Patch(color=TAN, label="Combinar")]
    fig.legend(handles=hs, loc="lower center", ncol=4, frameon=False, fontsize=10, bbox_to_anchor=(0.6, 0.045))
    fig.text(0.02, 0.012, "Educación se cumple sobre 99% en todos los escenarios. Fuente: modelo Excel, hoja MC_palancas.", fontsize=8.5, color=GRAY)
    fig.savefig("fig_6D_palancas.png"); plt.close(fig)

# ---------- 1.F VP de metas vs recursos ----------
def vp():
    fig, ax = plt.subplots(figsize=(8.6, 3.6)); fig.subplots_adjust(left=0.2, right=0.96, top=0.74, bottom=0.2)
    titulo(fig, "Valor presente a la tasa libre de riesgo (2,5% real) · UF", "Capital invertido de USD 144.000 y 19 aportes de USD 10.000, frente a las tres metas")
    rec = [("Capital", 3214, NAVY), ("Aportes", 3344, SLATE)]
    met = [("Educación", 2094, GREEN), ("Villarrica", 5664, TAN), ("Herencia", 3247, BEIGE)]
    for yy, parts in ((1, rec), (0, met)):
        x = 0
        for n, v, c in parts:
            ax.barh(yy, v, left=x, height=0.55, color=c, edgecolor="white", lw=1.2)
            ax.text(x + v / 2, yy, f"{n}\nUF {fmt(v, 0)}", ha="center", va="center", fontsize=9.5, color="white" if c in (NAVY, SLATE, GREEN) else NAVY)
            x += v
        ax.text(x + 120, yy, f"UF {fmt(6558 if yy else 11004, 0)}", va="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.annotate("", xy=(11004, 1.42), xytext=(6558, 1.42), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.3))
    ax.text(8781, 1.5, "Faltan UF 4.446: los recursos cubren solo 60% de las metas", ha="center", fontsize=9.5, color=RED)
    ax.set_yticks([1, 0], ["Recursos", "Metas"], fontsize=11); ax.set_xlim(0, 12600); ax.set_ylim(-0.5, 1.75); ax.set_xticks([])
    for s in ("top", "right", "bottom", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    fig.text(0.02, 0.03, "Fuente: VP_objetivos_UF.xlsx, hoja Resumen. Dólar CLP 911,77 y UF CLP 40.846 (11-ago-2026).", fontsize=8.5, color=GRAY)
    fig.savefig("fig_1F_vp_metas.png"); plt.close(fig)

# ---------- 1.F TIR por escenario ----------
def tir():
    esc = [("Sin aportes", 7.15), ("14 aportes (pérdida de empleo)", 5.03), ("Plan del IPS (base)", 4.65), ("Con el aporte de noviembre", 4.22),
           ("Herencia USD 250 mil", 4.17), ("Villarrica 25% menor", 4.01), ("Aporte de USD 15 mil al año", 3.72),
           ("Herencia 250 mil + Villarrica −25%", 3.38), ("Aporte de USD 20 mil al año", 2.95)]
    fig, ax = plt.subplots(figsize=(8.6, 4.8)); fig.subplots_adjust(left=0.34, right=0.95, top=0.84, bottom=0.12)
    titulo(fig, "TIR real requerida en UF según el escenario", "Rentabilidad real anual mínima para financiar las tres metas")
    esp = 4.43
    for i, (n, v) in enumerate(esc):
        c = NAVY if "base" in n else (RED if v > esp else GREEN)
        ax.barh(-i, v, height=0.62, color=c)
        ax.text(v - 0.08, -i, fmt(v, 2) + "%", va="center", ha="right", fontsize=10.5, fontweight="bold", color="white")
    ax.axvline(esp, color=GRAY, lw=1, ls=(0, (4, 3)))
    ax.text(esp + 0.05, 0.62, "Retorno real esperado de la cartera: 4,43%", fontsize=9, color=GRAY)
    ax.set_yticks([-i for i in range(len(esc))], [n for n, _ in esc], fontsize=10.5); ax.set_xlim(0, 8.2); ax.set_ylim(-len(esc) + 0.4, 1.0)
    ax.set_xticks([]); [ax.spines[s].set_visible(False) for s in ("top", "right", "bottom", "left")]; ax.tick_params(length=0)
    hs = [Patch(color=RED, label="Exige más que el retorno esperado"), Patch(color=GREEN, label="Exige menos que el retorno esperado")]
    fig.legend(handles=hs, loc="lower center", ncol=2, frameon=False, fontsize=9.5, bbox_to_anchor=(0.6, 0.02))
    fig.savefig("fig_1F_tir_escenarios.png"); plt.close(fig)

# ---------- 6.A Fed ----------
def fed():
    xs = ["Sep-2026\n(actual)", "Fin 2026", "Fin 2027", "Fin 2028", "Fin 2029", "Largo\nplazo"]
    vs = [3.875, 4.1, 4.1, 3.9, 3.6, 3.2]
    fig, ax = plt.subplots(figsize=(8.6, 3.8)); fig.subplots_adjust(left=0.08, right=0.97, top=0.78, bottom=0.2)
    titulo(fig, "Tasa de la Reserva Federal: proyección mediana del comité (%)", "Summary of Economic Projections, 16 de septiembre de 2026. Actual: punto medio del rango 3,75%–4,00%")
    ax.plot(range(6), vs, color=NAVY, lw=2.2, marker="o", ms=7, mfc="white", mew=2)
    for i, v in enumerate(vs): ax.text(i, v + 0.09, fmt(v, 2 if i == 0 else 1) + "%", ha="center", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.axhspan(4.0, 4.25, xmin=0.18, xmax=0.5, color=TAN, alpha=0.25, lw=0)
    ax.text(1.5, 3.42, "Tasas altas 1 a 2 años más", ha="center", fontsize=9.5, color=GRAY, style="italic")
    ax.text(4.0, 4.05, "Baja gradual", ha="center", fontsize=9.5, color=GRAY, style="italic")
    ax.set_xticks(range(6), xs, fontsize=10); ax.set_ylim(2.9, 4.5); ax.set_yticks([3.0, 3.5, 4.0, 4.5], ["3,0", "3,5", "4,0", "4,5"], fontsize=9.5, color=GRAY)
    ax.grid(axis="y", color="#E6E6E6", lw=0.8); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; ax.tick_params(length=0)
    fig.text(0.02, 0.03, "Fuente: Federal Reserve, SEP sep-2026.", fontsize=8.5, color=GRAY)
    fig.savefig("fig_6A_fed.png"); plt.close(fig)

palancas(); vp(); tir(); fed(); print("ok")
