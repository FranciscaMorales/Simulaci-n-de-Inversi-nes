import sys, os, inspect, pickle, json; sys.path.insert(0, sys.argv[1]); os.chdir(sys.argv[1])
import m12_montecarlo as M
from m12_config import *
pros, o = pickle.load(open(sys.argv[2], "rb"))
src = inspect.getsource(M.simular).replace("villarrica_f=1.0, herencia_f=1.0,", "villarrica_f=1.0, herencia_f=1.0, casa_uf=0.0,")
src = src.replace("ok_h = bal >= HERENCIA_USD * herencia_f - 1e-6", "ok_h = bal + casa_uf * USD_UF0 / rer >= HERENCIA_USD * herencia_f - 1e-6")
exec(src, M.__dict__); sim = M.simular
base = dict(INV=INV, APORTE=APORTE, ANO_VILLARRICA=ANO_VILLARRICA)
def run(extra=0, ap=APORTE, ano=ANO_VILLARRICA, **k):
    M.INV = INV + extra; M.APORTE = ap; M.ANO_VILLARRICA = ano
    r = sim(pros, "META", ordenes_ano=o, cobertura=M.COB, **k)
    return round(r["P(3 objetivos)"]*100, 1), round(r["P(Villarrica)"]*100, 1), round(r["P(Educación)"]*100, 1)
esc = [("Plan actual", {}), ("Herencia USD 250 mil", dict(herencia_f=.5)), ("Herencia 20% menor", dict(herencia_f=.8)),
       ("Villarrica 25% menor", dict(villarrica_f=.75)), ("Villarrica 20% menor", dict(villarrica_f=.8)),
       ("Villarrica en el año 30", dict(ano=30)), ("Ambos: herencia 250 mil + Villarrica -25%", dict(herencia_f=.5, villarrica_f=.75)),
       ("Aporte USD 15 mil", dict(ap=15000)), ("Aporte USD 20 mil", dict(ap=20000)),
       ("Aporte 15 mil + Villarrica -10% + herencia -20%", dict(ap=15000, villarrica_f=.9, herencia_f=.8)),
       ("Casa en herencia (UF 25.500)", dict(casa_uf=25500)),
       ("Casa en herencia + Villarrica -25% (casa UF 22.875)", dict(villarrica_f=.75, casa_uf=22875)),
       ("Casa en herencia + Villarrica -25% (casa UF 19.125)", dict(villarrica_f=.75, casa_uf=19125)),
       ("Casa en herencia + Villarrica -25% (casa UF 25.500)", dict(villarrica_f=.75, casa_uf=25500))]
out = {}
for n, k in esc:
    a = run(**k); b = run(extra=28800, **k); out[n] = (a, b); print(f"{n:55s} sin aporte {a}  con aporte {b}", flush=True)
json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False)
