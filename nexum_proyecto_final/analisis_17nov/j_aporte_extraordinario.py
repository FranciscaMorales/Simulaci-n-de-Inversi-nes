"""27-nov · Efecto del aporte extraordinario de Tomás (bono de USD 30.000, depositado el 13-nov-2026) en la TIR requerida
y en la probabilidad de cumplir las metas. Se invierte 96% (la reserva de 4% no financia metas), igual que el capital inicial.
Uso: python3 j_aporte_extraordinario.py RUTA_CODIGO_M12"""
import os, sys
import pandas as pd
sys.path.insert(0, sys.argv[1])
import m12_montecarlo as M
from m12_config import *
from objetivos import flujos, tir
EXTRA = 30000 * (1 - RESERVA)
cols = ["P(Educación)", "P(Villarrica)", "P(Herencia)", "P(3 objetivos)"]
_, p, o = M.series_cartera(W_A)
filas = []
for lab, inv in [("Sin el aporte (capital invertido USD 144.000)", INV), ("Con el aporte (USD 172.800 invertidos)", INV + EXTRA)]:
    M.INV = inv; r = M.simular(p, "META", ordenes_ano=o)
    cf = flujos(); cf[0] = inv
    filas.append({"Escenario": lab, "TIR requerida": tir(cf), **{k: r[k] for k in cols}})
for lab, vf, hf in [("Con el aporte + ambas palancas", .75, .5)]:
    r = M.simular(p, "META", ordenes_ano=o, villarrica_f=vf, herencia_f=hf); filas.append({"Escenario": lab, **{k: r[k] for k in cols}})
M.INV = INV
T = pd.DataFrame(filas); print(T.round(4).to_string(index=False))
pd.to_pickle(T, os.path.join(BASE, "resultados", "j_aporte_extraordinario.pkl"))
