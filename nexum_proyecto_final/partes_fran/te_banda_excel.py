"""Excel: justificación de la banda de tracking error de 3% a 6% (fórmulas).
Uso: python3 te_banda_excel.py BT.pkl SALIDA.xlsx   (BT.pkl lo genera backtest_te_series.py)"""
import sys, pickle, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter as L
bt = pickle.load(open(sys.argv[1], "rb"))
NAVY = "193C50"; H = Font(bold=True, color="FFFFFF", name="Cambria"); B = Font(bold=True, name="Cambria"); N = Font(name="Cambria")
FH = PatternFill("solid", fgColor=NAVY); FI = PatternFill("solid", fgColor="FFF2CC"); FR = PatternFill("solid", fgColor="D7CBAE")
GOOD = PatternFill("solid", fgColor="CFE5DA"); BAD = PatternFill("solid", fgColor="F2D4D1"); GRAYF = PatternFill("solid", fgColor="E7E6E6")
wb = Workbook()
def head(ws, r, vals, c0=1):
    for j, v in enumerate(vals, c0):
        c = ws.cell(r, j, v); c.font = H; c.fill = FH; c.alignment = Alignment(wrap_text=True, vertical="center")
def title(ws, t, sub=None):
    ws["A1"] = t; ws["A1"].font = Font(bold=True, size=13, name="Cambria")
    if sub: ws["A2"] = sub; ws["A2"].font = Font(italic=True, name="Cambria", color="5F6B73")

# ---------- Aversion_GL ----------
g = wb.create_sheet("Aversion_GL"); title(g, "Aversión al riesgo desde las preguntas de apuestas de Grable y Lytton (P2 y P8)",
    "Utilidad CARA u(w) = −e^(−a·w). Equivalente cierto: EC = mín − ln(Σ p·e^(−a·(x − mín)))/a. La opción elegida debe tener el mayor EC.")
g["A4"] = "Riqueza de referencia (USD)"; g["B4"] = 150000; g["B4"].fill = FI; g["C4"] = "A (aversión relativa) = a × riqueza"
opts = {"P2": [("1.000 seguro", [(1000, 1)]), ("50% de 5.000 (elegida)", [(5000, .5), (0, .5)]), ("25% de 10.000", [(10000, .25), (0, .75)]), ("5% de 100.000", [(100000, .05), (0, .95)])],
        "P8": [("+200 / 0", [(200, .5), (0, .5)]), ("+800 / −200", [(800, .5), (-200, .5)]), ("+2.600 / −800 (elegida)", [(2600, .5), (-800, .5)]), ("+4.800 / −2.400", [(4800, .5), (-2400, .5)])]}
hdr = ["a (por USD)", "A = a × riqueza"] + [f"P2: {n}" for n, _ in opts["P2"]] + ["P2 consistente"] + [f"P8: {n}" for n, _ in opts["P8"]] + ["P8 consistente", "Ambas"]
head(g, 6, hdr); g.row_dimensions[6].height = 45
grid = np.logspace(-5, -3, 401)
def ec(pairs, cell):
    m = min(x for x, _ in pairs); s = "+".join(f"{p}*EXP(-{cell}*({x}-({m})))" for x, p in pairs)
    return f"={m}-LN({s})/{cell}"
for i, a in enumerate(grid):
    r = 7 + i; g.cell(r, 1, float(a)).number_format = "0.000000"; g.cell(r, 2, f"=A{r}*$B$4").number_format = "0.0"
    for j, (_, pr) in enumerate(opts["P2"]): g.cell(r, 3 + j, ec(pr, f"$A{r}")).number_format = "#,##0"
    g.cell(r, 7, f"=IF(D{r}>=MAX(C{r}:F{r})-0.000001,1,0)")
    for j, (_, pr) in enumerate(opts["P8"]): g.cell(r, 8 + j, ec(pr, f"$A{r}")).number_format = "#,##0"
    g.cell(r, 12, f"=IF(J{r}>=MAX(H{r}:K{r})-0.000001,1,0)"); g.cell(r, 13, f"=G{r}*L{r}")
last = 7 + len(grid) - 1
g.conditional_formatting.add(f"M7:M{last}", CellIsRule(operator="equal", formula=["1"], fill=GOOD))
g["O6"], g["P6"] = "Resultado", ""; g["O6"].font = H; g["O6"].fill = FH; g["P6"].fill = FH
for k, (lab, f) in enumerate([("A mínima (ambas preguntas)", f"=_xlfn.MINIFS(B7:B{last},M7:M{last},1)"), ("A máxima (ambas preguntas)", f"=_xlfn.MAXIFS(B7:B{last},M7:M{last},1)")]):
    g.cell(7 + k, 15, lab).font = B; c = g.cell(7 + k, 16, f); c.number_format = "0.0"; c.fill = FR; c.font = Font(bold=True, color="A44F47", name="Cambria")
g["O10"] = "P9 (500 seguro vs 50% de 1.000): compatible con cualquier A > 0."
g["O11"] = "P10 (prefiere arriesgar perder 1.000 a perder 500 seguro): ninguna A > 0 lo explica; efecto de encuadre (Kahneman y Tversky, 1979)."
g["O12"] = "Grilla de 401 valores de a; la búsqueda fina en Python da A entre 9,0 y 76,9."
g.column_dimensions["A"].width = 12; g.column_dimensions["O"].width = 30
for j in range(2, 14): g.column_dimensions[L(j)].width = 11
g.freeze_panes = "C7"

# ---------- TE_optimo ----------
t = wb.create_sheet("TE_optimo"); title(t, "Tracking error óptimo de Grinold y Kahn: TE* = IR / A",
    "Maximiza U = α − ½·A·TE², con α = IR × TE. Verde: dentro de la banda de 3% a 6%; rojo: sobre 6%.")
IRs = [0.2, 0.35, 0.5]; As = [("Mínimo Grable y Lytton", "=Aversion_GL!P7"), ("Intermedio", 20), ("Intermedio", 40), ("Máximo Grable y Lytton", "=Aversion_GL!P8")]
head(t, 4, ["A", "Origen"] + [f"IR = {x}".replace(".", ",") for x in IRs])
for j, x in enumerate(IRs): t.cell(5, 3 + j, x).fill = FI
t["A5"], t["B5"] = "IR →", "(IR objetivo del IPS = 0,5)"
for i, (lab, v) in enumerate(As):
    r = 6 + i; c = t.cell(r, 1, v); c.number_format = "0.0"
    if not isinstance(v, str): c.fill = FI
    t.cell(r, 2, lab)
    for j in range(3): t.cell(r, 3 + j, f"={L(3+j)}$5/$A{r}").number_format = "0.00%"
t.conditional_formatting.add("C6:E9", CellIsRule(operator="greaterThan", formula=["0.06"], fill=BAD))
t.conditional_formatting.add("C6:E9", CellIsRule(operator="between", formula=["0.03", "0.06"], fill=GOOD))
t["A11"] = "Lectura"; t["A11"].font = B
t["A12"] = "Con la aversión de los clientes (A ≥ 9) y el IR objetivo de 0,5, el TE óptimo es a lo más 5,6%: un techo de 6% lo contiene; uno de 7% excede lo que la aversión justifica."
t["A13"] = "El IR histórico del backtest fue negativo; el 0,5 es el objetivo del IPS (alfa 1,5% ÷ TE 3%), un supuesto y no un resultado."
t["A14"] = "No se usa la A implícita de la cartera (7,7): se calcula con el retorno y volatilidad de la propia cartera, por lo que sería circular."
t.column_dimensions["A"].width = 12; t.column_dimensions["B"].width = 26
for c in "CDE": t.column_dimensions[c].width = 12

# ---------- Backtest_TE ----------
b = wb.create_sheet("Backtest_TE"); title(b, "Backtest mensual (ene-2013 a ago-2026): retorno activo y TE móvil de 12 meses",
    "Comisión de USD 10 por orden sobre el capital de cada mes. Benchmark oficial por clase de activo (62,4 / 31,5 / 6,1).")
pol, n16 = bt["pol"], bt["n16"]; idx = pol.index
head(b, 4, ["Mes", "Benchmark", "Política IPS", "Activo política", "TE móvil 12m política", "Pesos 16-nov (mensual)", "Activo 16-nov", "TE móvil 12m 16-nov"])
b.row_dimensions[4].height = 32
for i, d in enumerate(idx):
    r = 5 + i
    b.cell(r, 1, d.to_pydatetime()).number_format = "mmm-yyyy"
    b.cell(r, 2, float(pol.loc[d, "benchmark"])); b.cell(r, 3, float(pol.loc[d, "cartera"])); b.cell(r, 6, float(n16.loc[d, "cartera"]))
    b.cell(r, 4, f"=C{r}-B{r}"); b.cell(r, 7, f"=F{r}-B{r}")
    if i >= 11:
        b.cell(r, 5, f"=_xlfn.STDEV.S(D{r-11}:D{r})*SQRT(12)"); b.cell(r, 8, f"=_xlfn.STDEV.S(G{r-11}:G{r})*SQRT(12)")
    for j in (2, 3, 4, 6, 7): b.cell(r, j).number_format = "0.00%"
    for j in (5, 8): b.cell(r, j).number_format = "0.00%"
    for j in (2, 3, 6): b.cell(r, j).fill = GRAYF
bl = 5 + len(idx) - 1
for col in "EH":
    b.conditional_formatting.add(f"{col}16:{col}{bl}", CellIsRule(operator="greaterThan", formula=["0.06"], fill=BAD))
# resumen
head(b, 4, ["Medida", "Política IPS", "Pesos 16-nov"], c0=10)
rows = [("Retorno anual neto", "=EXP(SUMPRODUCT(LN(1+C5:C{0}))*12/COUNT(C5:C{0}))-1", "=EXP(SUMPRODUCT(LN(1+F5:F{0}))*12/COUNT(F5:F{0}))-1"),
        ("Retorno anual benchmark", "=EXP(SUMPRODUCT(LN(1+B5:B{0}))*12/COUNT(B5:B{0}))-1", "=EXP(SUMPRODUCT(LN(1+B5:B{0}))*12/COUNT(B5:B{0}))-1"),
        ("TE del período completo", "=_xlfn.STDEV.S(D5:D{0})*SQRT(12)", "=_xlfn.STDEV.S(G5:G{0})*SQRT(12)"),
        ("TE móvil 12m máximo", "=MAX(E16:E{0})", "=MAX(H16:H{0})"),
        ("N° de ventanas de 12 meses", "=COUNT(E16:E{0})", "=COUNT(H16:H{0})"),
        ("% ventanas bajo 3%", '=COUNTIF(E16:E{0},"<0.03")/COUNT(E16:E{0})', '=COUNTIF(H16:H{0},"<0.03")/COUNT(H16:H{0})'),
        ("% ventanas sobre 4%", '=COUNTIF(E16:E{0},">0.04")/COUNT(E16:E{0})', '=COUNTIF(H16:H{0},">0.04")/COUNT(H16:H{0})'),
        ("% ventanas sobre 6%", '=COUNTIF(E16:E{0},">0.06")/COUNT(E16:E{0})', '=COUNTIF(H16:H{0},">0.06")/COUNT(H16:H{0})'),
        ("% ventanas sobre 7%", '=COUNTIF(E16:E{0},">0.07")/COUNT(E16:E{0})', '=COUNTIF(H16:H{0},">0.07")/COUNT(H16:H{0})'),
        ("Information ratio histórico", "=AVERAGE(D5:D{0})*12/(_xlfn.STDEV.S(D5:D{0})*SQRT(12))", "=AVERAGE(G5:G{0})*12/(_xlfn.STDEV.S(G5:G{0})*SQRT(12))")]
for i, (lab, f1, f2) in enumerate(rows):
    r = 5 + i; b.cell(r, 10, lab).font = B
    for j, f in ((11, f1), (12, f2)):
        c = b.cell(r, j, f.format(bl)); c.number_format = "0" if "N°" in lab else ("0.00" if "ratio" in lab else "0.00%"); c.fill = FR
b["J17"] = "Nota: el informe (modelo de Matías, hoja Metricas) reporta para los pesos del 16-nov un TE de 3,41%, máximo móvil de 6,76% y 1,3% de ventanas sobre 6%."
b["J18"] = "Esta reproducción da cifras muy cercanas; la diferencia viene de detalles de la regla de Momentum (7 acciones). La conclusión no cambia: superar 6% es raro."
for j, w in zip(range(1, 13), [10, 11, 11, 11, 12, 12, 11, 12, 3, 30, 13, 13]): b.column_dimensions[L(j)].width = w
b.freeze_panes = "B5"

# ---------- Presupuesto_TE ----------
p = wb.create_sheet("Presupuesto_TE"); title(p, "Presupuesto de riesgo: cuánto TE cabe dentro de los límites del perfil (volatilidad ≤ 12%, caída ≥ −25%)",
    "Se escalan las apuestas activas de la política: retorno = benchmark + k × activo. k = 1 es la política del IPS.")
ks = [1, 2, 2.25, 3, 4]
head(p, 4, ["k →"] + [str(k).replace(".", ",") for k in ks]); 
for j, k in enumerate(ks): p.cell(5, 2 + j, k).fill = FI
p["A5"] = "Escala k"
labs = ["TE", "Volatilidad anual", "Caída máxima", "¿Volatilidad ≤ 12%?", "¿Caída ≥ −25%?"]
for i, lab in enumerate(labs): p.cell(6 + i, 1, lab).font = B
# columnas auxiliares por k: retorno y riqueza
c0 = 10
p.cell(12, 1, "Detalle mensual (columnas auxiliares desde la columna J)").font = Font(italic=True, name="Cambria", color="5F6B73")
for j, k in enumerate(ks):
    cr, cw, cp = c0 + 3 * j, c0 + 3 * j + 1, c0 + 3 * j + 2
    head(p, 14, [f"Retorno k={k}", "Riqueza", "Caída"], c0=cr)
    K = f"{L(2+j)}$5"
    for i in range(len(idx)):
        r = 15 + i; br = 5 + i
        p.cell(r, cr, f"=Backtest_TE!B{br}+{K}*Backtest_TE!D{br}").number_format = "0.00%"
        p.cell(r, cw, f"={L(cw)}{r-1}*(1+{L(cr)}{r})" if i else f"=1+{L(cr)}{r}").number_format = "0.000"
        p.cell(r, cp, f"={L(cw)}{r}/MAX({L(cw)}$15:{L(cw)}{r})-1").number_format = "0.0%"
    pl = 15 + len(idx) - 1; col = L(2 + j)
    p[f"{col}6"] = f"={K}*Backtest_TE!K7"; p[f"{col}7"] = f"=_xlfn.STDEV.S({L(cr)}15:{L(cr)}{pl})*SQRT(12)"; p[f"{col}8"] = f"=MIN({L(cp)}15:{L(cp)}{pl})"
    p[f"{col}9"] = f'=IF({col}7<=0.12,"Sí","No")'; p[f"{col}10"] = f'=IF({col}8>=-0.25,"Sí","No")'
    for r in (6, 7, 8): p[f"{col}{r}"].number_format = "0.0%"
p.conditional_formatting.add("B9:F10", CellIsRule(operator="equal", formula=['"No"'], fill=BAD))
p.conditional_formatting.add("B9:F10", CellIsRule(operator="equal", formula=['"Sí"'], fill=GOOD))
p["A11"] = "Lectura: con k = 2,25 (TE ≈ 6%) la cartera sigue dentro de ambos límites; el perfil admite hasta ≈10,7% de TE, de modo que 6% es una banda holgada para el riesgo total."
p.column_dimensions["A"].width = 22
p.freeze_panes = "B6"

# ---------- Momentum_TE ----------
m = wb.create_sheet("Momentum_TE"); title(m, "TE ex ante al 27-nov según el peso de Momentum (% de lo invertido)",
    "Valores del modelo de Matías (hoja TE_propuesta, Figura 5.8). Posiciones del 27-nov y covarianzas de 252 días.")
head(m, 4, ["Momentum", "TE ex ante", "¿Dentro de 3%-6%?", "Margen al techo de 6%"])
for i, (w, te) in enumerate([(0.178, 0.0664), (0.15, 0.0579), (0.12, 0.0478), (0.10, 0.0424), (0.08, 0.0369)]):
    r = 5 + i; m.cell(r, 1, w).number_format = "0.0%"; m.cell(r, 2, te).number_format = "0.00%"; m.cell(r, 2).fill = GRAYF
    m.cell(r, 3, f'=IF(AND(B{r}>=0.03,B{r}<=0.06),"Sí","No")'); m.cell(r, 4, f"=0.06-B{r}").number_format = "0.00%"
m.conditional_formatting.add("C5:C9", CellIsRule(operator="equal", formula=['"No"'], fill=BAD))
m.conditional_formatting.add("C5:C9", CellIsRule(operator="equal", formula=['"Sí"'], fill=GOOD))
m["A11"] = "17,8% fue el peso al cierre (TE 6,64%, sobre el techo). Con 12% el TE queda en 4,78%, con 1,22 pp de margen y 8 órdenes (USD 80)."
for c, w in zip("ABCD", [14, 12, 18, 20]): m.column_dimensions[c].width = w

# ---------- Resumen ----------
s = wb["Sheet"]; s.title = "Resumen"; wb.move_sheet("Resumen", -10)
title(s, "Nexum · Banda de tracking error de 3% a 6%: justificación con cálculos", "Celdas amarillas = supuestos; grises = datos del modelo; el resto son fórmulas.")
head(s, 4, ["Argumento", "Cifra", "Hoja"])
items = [("Aversión de los clientes (Grable y Lytton, P2 y P8): A mínima", "=Aversion_GL!P7", "0.0", "Aversion_GL"),
         ("TE óptimo de Grinold y Kahn con A mínima e IR 0,5", "=TE_optimo!E6", "0.00%", "TE_optimo"),
         ("TE histórico de la política del IPS", "=Backtest_TE!K7", "0.00%", "Backtest_TE"),
         ("% de ventanas de 12 meses de la política bajo el piso de 3%", "=Backtest_TE!K10", "0.0%", "Backtest_TE"),
         ("TE histórico con los pesos del 16-nov", "=Backtest_TE!L7", "0.00%", "Backtest_TE"),
         ("TE móvil máximo con los pesos del 16-nov", "=Backtest_TE!L8", "0.00%", "Backtest_TE"),
         ("% de ventanas sobre 6% con los pesos del 16-nov", "=Backtest_TE!L12", "0.0%", "Backtest_TE"),
         ("% de ventanas sobre 7% con los pesos del 16-nov", "=Backtest_TE!L13", "0.0%", "Backtest_TE"),
         ("TE máximo dentro de vol. 12% y caída 25% (cálculo de la defensa)", 0.107, "0.0%", "Presupuesto_TE"),
         ("TE ex ante al 27-nov (Momentum 17,8%)", "=Momentum_TE!B5", "0.00%", "Momentum_TE"),
         ("TE ex ante con Momentum en 12%", "=Momentum_TE!B7", "0.00%", "Momentum_TE")]
for i, (a, f, nf, h) in enumerate(items):
    r = 5 + i; s.cell(r, 1, a); c = s.cell(r, 2, f); c.number_format = nf; c.fill = FR; c.font = B; s.cell(r, 3, h)
s["A17"] = "Conclusión"; s["A17"].font = B
s["A18"] = "1. El piso de 3% exige una gestión activa real: con el TE original la política estaba bajo 3% la mayor parte del tiempo."
s["A19"] = "2. El techo de 6% contiene el TE óptimo que se desprende de la aversión de los clientes (≤ 5,6%) y deja la cartera holgadamente dentro de los límites del perfil."
s["A20"] = "3. Los pesos del 16-nov superan 6% solo en un ~1% de las ventanas históricas; un techo de 7% tampoco elimina esos excesos y quedaría sobre lo que justifica la aversión."
s["A21"] = "4. Al cierre, el TE ex ante (6,64%) superó el techo: se reconoce y se corrige bajando Momentum a 12% (4,78%)."
s.column_dimensions["A"].width = 70; s.column_dimensions["B"].width = 12; s.column_dimensions["C"].width = 16
wb.save(sys.argv[2]); print("ok")
