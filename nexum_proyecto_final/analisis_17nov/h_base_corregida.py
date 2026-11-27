"""27-nov · Cifras base corregidas para el informe final (decisiones del grupo, 27-nov):
- Backtest: comisión de USD 10 por orden sobre el capital de CADA MES (la cartera crece); Momentum con la regla del IPS (10 acciones).
  La versión de Matías (capital fijo de USD 144.000) queda como versión conservadora.
- AGF: sensibilidad de la probabilidad de cumplir las 3 metas a su comisión (TAC) y TAC de equilibrio frente a Nexum.
Uso: python3 h_base_corregida.py RUTA_CODIGO_M12"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1])
import montecarlo as MC0
import m12_cartera as K
import m12_montecarlo as M
from m12_config import *

def capital_variable(w, mom=MOM_BASE):
    bruto, _, ordenes = K.sleeves(w, mom); W = pd.Series(w)[ACTIVOS]
    V = INV; port, sle = [], []
    for t in K.IDX:
        Vs = W * V                                                            # capital de cada componente al inicio del mes
        fee_s = COMISION * ordenes.loc[t] / Vs                               # comisión de cada componente como % de su capital
        r_s = bruto.loc[t] - fee_s.reindex(bruto.columns).fillna(0)
        r = float((r_s * W).sum()) - COMISION * ORD_NUCLEO_ANUAL / 12 / V
        port.append(r); sle.append(r_s); V *= 1 + r
    return pd.Series(port, index=K.IDX), pd.DataFrame(sle, index=K.IDX)

R = {}
for lab, w in [("A", W_A), ("B", W_B)]:
    r, s = capital_variable(w); b = K.benchmark(w)
    R[f"metricas_{lab}"] = K.metricas(r, b); R[f"serie_{lab}"] = r; R[f"sleeves_{lab}"] = s
    R[f"metricas_{lab}_2016"] = K.metricas(r, b, per=("2016-01-31", FIN_DATOS))
    R[f"metricas_glob_{lab}"] = K.metricas(r, K.benchmark(w, "GL"))
rA = R["serie_A"]; sA = R["sleeves_A"]
cg = lambda x: (1 + x.loc[INICIO_EVAL:]).prod() ** (12 / len(x.loc[INICIO_EVAL:])) - 1
bruto, netofijo, _ = K.sleeves(W_A)
R["estrategias"] = pd.DataFrame({"Bruto": bruto.apply(cg), "Neto capital fijo (Matías)": netofijo.apply(cg), "Neto capital de cada mes": sA.apply(cg)})
R["benchmark_metricas"] = K.metricas(K.benchmark(W_A).dropna(), None)
mA = R["metricas_A"]
for k in ["Retorno anual", "Retorno benchmark", "Retorno activo", "Volatilidad", "Sharpe", "Máx. caída", "Tracking error", "Information ratio",
          "TE móvil 12m promedio", "TE móvil 12m máximo", "TE últimos 36m", "VaR 95% mensual", "CVaR 95% mensual", "Beta"]:
    print(f"{k:28s} vigente {mA[k]: .4f} | 60%: {R['metricas_B'][k]: .4f}")
print("2016-2026:", {k: round(R['metricas_A_2016'][k], 4) for k in ['Retorno anual', 'Retorno benchmark', 'Tracking error', 'Information ratio']})
print("vs global:", {k: round(R['metricas_glob_A'][k], 4) for k in ['Retorno benchmark', 'Retorno activo', 'Tracking error']})
print(R["estrategias"].round(4))
print("benchmark:", {k: round(v, 4) for k, v in R["benchmark_metricas"].items() if k in ["Retorno anual", "Volatilidad", "Sharpe", "Máx. caída"]})

# ---------- AGF: TAC ----------
c, x = K.C, K.X; agfb = 0.5 * x.AGG + 0.5 * x.BNDX
ar = {"SPY": MC0.deflactar(c.SPY).reindex(K.IDX), "EFA": MC0.deflactar(x.EFA).reindex(K.IDX), "BONOS_GLOBAL": MC0.deflactar(agfb).reindex(K.IDX)}
agf = sum(AGF[k] * MC0.ajustar_media(ar[k].dropna(), CMA[k]).reindex(K.IDX) for k in AGF)
_, nex, o = M.series_cartera(W_A); cols = ["P(Educación)", "P(Villarrica)", "P(Herencia)", "P(3 objetivos)"]
base = M.simular(nex, "META", ordenes_ano=o); print("Nexum base:", {k: round(base[k], 4) for k in cols})
filas = []
for tac in [0, 0.0005, 0.001, 0.0015, 0.002, 0.0025, 0.005, 0.0075, 0.01, 0.0125, 0.0147, 0.015, 0.0167, 0.0175, 0.021, 0.025, 0.027, 0.03]:
    rr = M.simular(agf, "META", dr=-tac); filas.append({"TAC AGF": tac, **{k: rr[k] for k in cols}})
T = pd.DataFrame(filas); R["agf_tac"] = T; R["nexum_base_mc"] = {k: base[k] for k in cols}
y = T["P(3 objetivos)"].values; xs = T["TAC AGF"].values; nb = base["P(3 objetivos)"]
i = np.where(y <= nb)[0][0]; R["tac_equilibrio"] = xs[i - 1] + (xs[i] - xs[i - 1]) * (y[i - 1] - nb) / (y[i - 1] - y[i])
print(T.round(4).to_string(index=False)); print("TAC de equilibrio (AGF = Nexum):", round(R["tac_equilibrio"], 5))
pd.to_pickle(R, os.path.join(BASE, "resultados", "h_base_corregida.pkl"))
