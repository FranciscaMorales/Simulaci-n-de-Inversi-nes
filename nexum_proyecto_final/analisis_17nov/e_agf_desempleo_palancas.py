"""25-nov · AGF 85/15 vs Nexum: desempleo de Tomás y palancas, con y sin la comisión de la AGF (TAC). Salida: Excel.
Uso: python3 e_agf_desempleo_palancas.py RUTA_CODIGO_M12 SALIDA.xlsx"""
import sys
import pandas as pd
sys.path.insert(0, sys.argv[1])
import montecarlo as MC0
import m12_cartera as K
import m12_montecarlo as M
from m12_config import *
c, x = K.C, K.X; agfb = 0.5 * x.AGG + 0.5 * x.BNDX
ar = {"SPY": MC0.deflactar(c.SPY).reindex(K.IDX), "EFA": MC0.deflactar(x.EFA).reindex(K.IDX), "BONOS_GLOBAL": MC0.deflactar(agfb).reindex(K.IDX)}
agf = sum(AGF[k] * MC0.ajustar_media(ar[k].dropna(), CMA[k]).reindex(K.IDX) for k in AGF)
_, nex, ords = M.series_cartera(W_A)
carteras = [("Nexum (USD 10 por orden)", nex, dict(ordenes_ano=ords)), ("AGF sin comisión (modelo)", agf, {}),
            ("AGF con TAC 1,47%", agf, dict(dr=-0.0147)), ("AGF con TAC 2,10%", agf, dict(dr=-0.021))]
cols = ["P(Educación)", "P(Villarrica)", "P(Herencia)", "P(3 objetivos)"]
des = [("Sin desempleo", None), ("Desempleo: 5% anual, 25% si la cartera cae >10%; reempleo ~2 años", (0.05, 0.25, -0.10, 0.5)),
       ("Desempleo permanente: 6% anual, sin reempleo", (0.06, 0.06, -9, 0.0))]
pal = [("Base", 1, 1), ("Herencia USD 250 mil", 1, .5), ("Villarrica −25%", .75, 1), ("Ambas", .75, .5)]
f1, f2 = [], []
for lab, s, kw in carteras:
    for d, p in des:
        r = M.simular(s, "META", desempleo=p, n=10000, **kw); f1.append({"Cartera": lab, "Escenario de empleo": d, **{k: r[k] for k in cols}})
    for pl, vf, hf in pal:
        r = M.simular(s, "META", villarrica_f=vf, herencia_f=hf, n=10000, **kw); f2.append({"Cartera": lab, "Palanca": pl, **{k: r[k] for k in cols}})
    print(lab, flush=True)
A, B = pd.DataFrame(f1), pd.DataFrame(f2)
nota = pd.DataFrame({"Notas": ["Montecarlo prospectivo, 10.000 escenarios de 50 años, metas en su moneda (Educación y Villarrica en UF, herencia en USD reales).",
    "AGF: 76,5% S&P 500 + 8,5% EFA + 15% bonos globales (50% AGG + 50% BNDX), según la composición del enunciado.",
    "'AGF sin comisión' es el 37% del modelo: usa retornos de índices, que no descuentan la comisión del fondo.",
    "TAC: Tasa Anual de Costos de fondos balanceados en Chile (mediana ~1,5%, AAFM ago-2025; ~2,1% según la CMF en años previos), restada del retorno real anual.",
    "Desempleo: cada abril Tomás puede perder el empleo y ese año no hay aporte."]})
with pd.ExcelWriter(sys.argv[2]) as w:
    nota.to_excel(w, sheet_name="Notas", index=False); A.to_excel(w, sheet_name="Desempleo_AGF_vs_Nexum", index=False); B.to_excel(w, sheet_name="Palancas_AGF_vs_Nexum", index=False)
pd.set_option("display.width", 220); print(A.round(3).to_string(index=False)); print(B.round(3).to_string(index=False))
