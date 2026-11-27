"""26-nov · Auditoría de la comisión en el modelo 12-nov.
1. Backtest: Matías divide USD 10 × órdenes por el capital INICIAL del sleeve (peso × 144.000) todos los meses.
   Variante: dividir por el capital del sleeve en ese mes (la cartera crece con los retornos), con y sin aportes de USD 10.000 cada abril.
2. Montecarlo: base con la regla del IPS (Momentum 10) vs. la regla operada desde el 6-oct (Momentum 7), y comisión de un broker real.
Uso: python3 f_auditoria_comision.py RUTA_CODIGO_M12"""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1])
import m12_cartera as K
import m12_montecarlo as M
from m12_config import *

def backtest_capital_variable(w, mom=MOM_BASE, aportes=False):
    bruto, _, ordenes = K.sleeves(w, mom)
    W = pd.Series(w)[ACTIVOS]; b = K.benchmark(w)
    V = INV; out = []
    for t in K.IDX:
        r_bruto = float((bruto.loc[t] * W).sum())
        fee = COMISION * (ordenes.loc[t].sum() + ORD_NUCLEO_ANUAL / 12)          # USD del mes
        r = r_bruto - fee / V
        V = V * (1 + r) + (APORTE if aportes and t.month == MES_APORTE else 0.0)
        out.append(r)
    return pd.Series(out, index=K.IDX), b

filas = []
p = K.cartera(W_A); m0 = K.metricas(p["neto"], K.benchmark(W_A))
filas.append({"Variante": "Matías: comisión sobre capital fijo de USD 144.000", **{k: m0[k] for k in ["Retorno anual", "Retorno benchmark", "Retorno activo", "Tracking error", "Information ratio", "Máx. caída"]}})
mb = K.metricas(p["bruto"], K.benchmark(W_A))
filas.append({"Variante": "Sin comisión (bruto)", **{k: mb[k] for k in ["Retorno anual", "Retorno benchmark", "Retorno activo", "Tracking error", "Information ratio", "Máx. caída"]}})
for lab, ap in [("Comisión sobre el capital de cada mes (sin aportes)", False), ("Comisión sobre el capital de cada mes (con aportes de USD 10.000)", True)]:
    r, b = backtest_capital_variable(W_A, aportes=ap); m = K.metricas(r, b)
    filas.append({"Variante": lab, **{k: m[k] for k in ["Retorno anual", "Retorno benchmark", "Retorno activo", "Tracking error", "Information ratio", "Máx. caída"]}})
p7 = K.cartera(W_A, MOM_OPERADA); m7 = K.metricas(p7["neto"], K.benchmark(W_A))
filas.append({"Variante": "Regla operada: Momentum 7 (capital fijo)", **{k: m7[k] for k in ["Retorno anual", "Retorno benchmark", "Retorno activo", "Tracking error", "Information ratio", "Máx. caída"]}})
T = pd.DataFrame(filas); pd.set_option("display.width", 250)
print(T.round(4).to_string(index=False))
print("Comisión USD por año (prom.):", round(p["comision_usd"].sum() / (len(K.IDX) / 12), 1), " Momentum 7:", round(p7["comision_usd"].sum() / (len(K.IDX) / 12), 1))

cols = ["P(Educación)", "P(Villarrica)", "P(Herencia)", "P(3 objetivos)"]
_, p10, o10 = M.series_cartera(W_A); _, p7s, o7 = M.series_cartera(W_A, MOM_OPERADA)
filas = []
for lab, s, o in [("Regla IPS (Momentum 10), USD 10 por orden", p10, o10), ("Regla operada (Momentum 7), USD 10 por orden", p7s, o7),
                  ("Regla operada, broker real (USD 1 por orden)", p7s, o7 / 10), ("Sin comisión", p7s, 0.0)]:
    r = M.simular(s, "META", ordenes_ano=o); filas.append({"Montecarlo (prospectivo, metas en su moneda)": lab, "Órdenes/año": o * (1 if "USD 1 " not in lab else 10), **{k: r[k] for k in cols}})
print(pd.DataFrame(filas).round(3).to_string(index=False))
