import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
NAVY, SLATE, TAN, BEIGE, GREEN, GRAY = "#193C50", "#527C91", "#B6A477", "#D7CBAE", "#367E68", "#5F6B73"
plt.rcParams.update({"font.family": "Caladea", "font.size": 11, "savefig.dpi": 220, "hatch.color": "white", "hatch.linewidth": 1.4})
f = lambda v: f"{v:.1f}".replace(".", ",") + "%"
G = [[("Plan actual", 40.8, BEIGE, None)],
     [("Herencia 20% menor", 44.1, "#C9DAE6", None), ("Herencia de USD 250 mil", 50.1, "#A9C3D5", None),
      ("Villarrica 20% más barata", 50.8, "#8FB0C6", None), ("Villarrica en el año 30", 51.2, "#6F95AE", None),
      ("Villarrica 25% más barata", 53.5, SLATE, None), ("Herencia USD 250 mil + Villarrica −25%", 64.2, NAVY, None)],
     [("Aporte de USD 15 mil al año", 59.7, "#7FB39E", None), ("Aporte de USD 20 mil al año", 73.9, GREEN, None)],
     [("Aporte 15 mil + Villarrica −10% + herencia −20%", 68.1, TAN, None)],
     [("Contar la casa en la herencia*", 59.8, "#8A7B55", "//"), ("Casa en la herencia + Villarrica −25%*", 74.4, "#6B5E3E", "//")]]
fig, ax = plt.subplots(figsize=(8.8, 7.2)); fig.subplots_adjust(left=0.42, right=0.94, top=0.89, bottom=0.13)
fig.text(0.02, 0.975, "PROBABILIDAD DE CUMPLIR LAS TRES METAS · PALANCAS", fontsize=11.5, fontweight="bold", color=GRAY, va="top")
fig.text(0.02, 0.938, "Pesos del 16-nov, con el aporte de noviembre y la cobertura a su costo real · 20.000 escenarios", fontsize=9.5, color=GRAY, style="italic", va="top")
y, ys, labs = 0, [], []
for g in G:
    for n, v, c, h in g:
        ax.barh(y, v, height=0.64, color=c, hatch=h, edgecolor="white" if h else None, lw=0)
        ax.text(v + 0.8, y, f(v), va="center", fontsize=11, fontweight="bold", color=NAVY); ys.append(y); labs.append(n); y -= 1
    y -= 0.5
ax.axvline(40.8, color=GRAY, lw=0.8, ls=(0, (3, 3)))
ax.set_yticks(ys, labs, fontsize=10.3); ax.set_xlim(0, 85); ax.set_ylim(ys[-1] - 0.7, 0.6); ax.set_xticks([])
[ax.spines[s].set_visible(False) for s in ax.spines]; ax.tick_params(length=0)
hs = [Patch(color=BEIGE, label="Hoy"), Patch(color=SLATE, label="Reducir o postergar metas"), Patch(color=GREEN, label="Aportar más"),
      Patch(color=TAN, label="Combinar"), Patch(facecolor="#8A7B55", hatch="//", edgecolor="white", label="Usar la casa*")]
fig.legend(handles=hs, loc="lower center", ncol=5, frameon=False, fontsize=9.3, bbox_to_anchor=(0.5, 0.055))
fig.text(0.02, 0.025, "* Opciones por validar con la familia: suponen dejar parte de la herencia en un inmueble. Educación se cumple sobre 99% en todos los casos.\nFuente: modelo Excel, hoja MC_palancas, y recálculo con el mismo modelo (palancas_modelo.py).", fontsize=8.3, color=GRAY)
fig.savefig("fig_6D_palancas.png"); print("ok")
