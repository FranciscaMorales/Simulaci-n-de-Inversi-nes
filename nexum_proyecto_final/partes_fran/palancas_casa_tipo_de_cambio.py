import sys, os, inspect, pickle, csv; sys.path.insert(0, sys.argv[1]); os.chdir(sys.argv[1])
import m12_montecarlo as M
from m12_config import *
pros, o = pickle.load(open(sys.argv[2], "rb"))
src = inspect.getsource(M.simular).replace("villarrica_f=1.0, herencia_f=1.0,", "villarrica_f=1.0, herencia_f=1.0, casa_uf=0.0,")
src = src.replace("ok_h = bal >= HERENCIA_USD * herencia_f - 1e-6", "ok_h = bal + casa_uf * USD_UF0 / rer >= HERENCIA_USD * herencia_f - 1e-6")
exec(src, M.__dict__)
rows = []
for cap, extra in [("Con aporte de noviembre (USD 172.800 invertidos)", 28800), ("Sin aporte de noviembre (USD 144.000 invertidos)", 0)]:
    for lab, k in [("Casa de Villarrica cuenta en la herencia, valorizada en USD con el tipo de cambio real del año 50 (UF 25.500)", dict(casa_uf=25500)),
                   ("Casa cuenta en la herencia (valorizada en USD, año 50) y Villarrica 25% menor (casa de UF 22.875)", dict(villarrica_f=.75, casa_uf=22875))]:
        for cl, cb in [("Cobertura: costo real", M.COB), ("Sin cobertura", None)]:
            M.INV = INV + extra
            r = M.simular(pros, "META", ordenes_ano=o, cobertura=cb, **k)
            rows.append([cap, lab, cl] + [round(float(r[c]), 5) for c in ["P(Educación)", "P(Villarrica)", "P(Herencia)", "P(3 objetivos)"]]); print(rows[-1], flush=True)
pickle.dump(rows, open(sys.argv[3], "wb"))
