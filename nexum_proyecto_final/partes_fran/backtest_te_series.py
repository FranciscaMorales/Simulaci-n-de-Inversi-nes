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

import pickle
W16 = {'SPY': .3411, 'TLH': .1602, 'VCLT': .1387, 'MOM_EQ': .18, 'LOW_VOL': .1189, 'MOM_CMD': .0611}
out = {}
for lab, w, mom in [('pol', W_A, MOM_BASE), ('n16', W16, MOM_OPERADA)]:
    r, s = capital_variable(w, mom); b = K.benchmark(W_A).reindex(r.index)
    a = (r - b).dropna(); te = a.rolling(12).std() * 12 ** .5
    print(lab, 'TE', round(a.std()*12**.5*100, 2), 'max', round(te.max()*100, 2), '>6', round((te > .06).mean()*100, 1), '>7', round((te > .07).mean()*100, 1),
          '<3', round((te < .03).mean()*100, 1), 'ret', round(((1+r).prod()**(12/len(r))-1)*100, 2), 'bret', round(((1+b).prod()**(12/len(b))-1)*100, 2))
    out[lab] = pd.DataFrame({'cartera': r, 'benchmark': b}).dropna()
pickle.dump(out, open(sys.argv[3], 'wb'))
