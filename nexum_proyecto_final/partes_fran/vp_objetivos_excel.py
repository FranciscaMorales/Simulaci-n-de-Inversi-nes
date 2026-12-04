"""Excel con el valor presente de los objetivos en UF y la TIR requerida (todo con fórmulas).
Uso: python3 vp_objetivos_excel.py SALIDA.xlsx"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

NAVY, TAN = "193C50", "D7CBAE"
H = Font(bold=True, color="FFFFFF", name="Cambria"); B = Font(bold=True, name="Cambria"); N = Font(name="Cambria")
FH = PatternFill("solid", fgColor=NAVY); FI = PatternFill("solid", fgColor="FFF2CC"); FR = PatternFill("solid", fgColor=TAN)
thin = Border(bottom=Side(style="thin", color="BBBBBB"))
wb = Workbook()

def head(ws, r, vals):
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v); c.font = H; c.fill = FH; c.alignment = Alignment(wrap_text=True, vertical="center")

# ---------- Supuestos ----------
s = wb.active; s.title = "Supuestos"
s["A1"] = "Supuestos del cálculo (celdas amarillas = datos de entrada)"; s["A1"].font = Font(bold=True, size=13, name="Cambria")
rows = [("Dólar observado 11-ago-2026 (CLP)", 911.77, "BCCh"), ("UF 11-ago-2026 (CLP)", 40846, "BCCh/SII"),
        ("USD por UF", "=B4/B3", "UF ÷ dólar"), ("Capital inicial (USD)", 150000, "Enunciado"),
        ("Reserva de liquidez (%)", 0.04, "IPS: SGOV"), ("Capital invertido (USD)", "=B6*(1-B7)", "USD 144.000"),
        ("Aporte anual (USD reales)", 10000, "Abril de cada año"), ("Número de aportes", 19, "Hasta los 65 años de Tomás"),
        ("Arancel por hijo (CLP de hoy)", 65000000, "Enunciado"), ("Años de carrera", 5, ""),
        ("Inicio Vicente (año)", 14, ""), ("Inicio Emilia (año)", 16, ""),
        ("Pago anual por hijo (UF)", "=B11/B4/B12", "UF 318,3"),
        ("Villarrica: aporte de la cartera (UF)", 10500, "UF 15.000 restantes vienen de la venta de la casa"),
        ("Año Villarrica", 25, ""), ("Herencia (USD reales)", 500000, "USD 250.000 por hijo"), ("Año herencia", 50, ""),
        ("Tasa real libre de riesgo", 0.025, "Tesoro 10 años − inflación esperada"),
        ("Aporte extraordinario 13-nov (USD)", 30000, "Bono de Tomás; se invierte el 96%")]
head(s, 2, ["Supuesto", "Valor", "Nota"])
for i, (a, b, c) in enumerate(rows, 3):
    s.cell(i, 1, a).font = N; x = s.cell(i, 2, b); x.font = N; s.cell(i, 3, c).font = N
    if not (isinstance(b, str) and b.startswith("=")): x.fill = FI
for r in (3, 4, 6, 8, 9, 11, 16, 18): s.cell(r, 2).number_format = "#,##0.00"
s["B5"].number_format = "0.0000"; s["B7"].number_format = s["B20"].number_format = "0.0%"; s["B15"].number_format = "#,##0.0"
s["B21"].number_format = "#,##0"
s.column_dimensions["A"].width = 40; s.column_dimensions["B"].width = 16; s.column_dimensions["C"].width = 48
S = lambda r: f"Supuestos!$B${r}"
USDUF, INV, AP, NAP, PAGO, VIL, AVIL, HER, AHER, RF, EXTRA = S(5), S(8), S(9), S(10), S(15), S(16), S(17), S(18), S(19), S(20), S(21)

# ---------- Flujos_UF ----------
f = wb.create_sheet("Flujos_UF")
f["A1"] = "Flujo de caja de la familia en UF de hoy (entradas +, metas −) y valor presente"; f["A1"].font = Font(bold=True, size=13, name="Cambria")
cols = ["Año", "Capital invertido", "Aportes", "Educación Vicente", "Educación Emilia", "Villarrica", "Herencia",
        "Flujo neto", "Factor desc. 2,5%", "VP neto a 2,5%", "Factor desc. TIR", "VP neto a TIR"]
head(f, 3, cols)
R0 = 4
for t in range(51):
    r = R0 + t
    f.cell(r, 1, t)
    f.cell(r, 2, f"=IF(A{r}=0,{INV}/{USDUF},0)")
    f.cell(r, 3, f"=IF(AND(A{r}>=1,A{r}<={NAP}),{AP}/{USDUF},0)")
    f.cell(r, 4, f"=-IF(AND(A{r}>={S(13)},A{r}<{S(13)}+{S(12)}),{PAGO},0)")
    f.cell(r, 5, f"=-IF(AND(A{r}>={S(14)},A{r}<{S(14)}+{S(12)}),{PAGO},0)")
    f.cell(r, 6, f"=-IF(A{r}={AVIL},{VIL},0)")
    f.cell(r, 7, f"=-IF(A{r}={AHER},{HER}/{USDUF},0)")
    f.cell(r, 8, f"=SUM(B{r}:G{r})")
    f.cell(r, 9, f"=1/(1+{RF})^A{r}"); f.cell(r, 10, f"=H{r}*I{r}")
    f.cell(r, 11, f"=1/(1+$B$58)^A{r}"); f.cell(r, 12, f"=H{r}*K{r}")
    for j in range(2, 13): f.cell(r, j).number_format = "#,##0.0;-#,##0.0;-"
    for j in (9, 11): f.cell(r, j).number_format = "0.0000"
RL = R0 + 50
f.cell(RL + 1, 1, "Total").font = B
for j in (2, 3, 4, 5, 6, 7, 8, 10, 12):
    c = f.cell(RL + 1, j, f"=SUM({L(j)}{R0}:{L(j)}{RL})"); c.font = B; c.number_format = "#,##0.0;-#,##0.0"
f["A58"] = "TIR real requerida (UF)"; f["A58"].font = B
f["B58"] = f"=IRR(H{R0}:H{RL},0.05)"; f["B58"].number_format = "0.00%"; f["B58"].font = Font(bold=True, color="A44F47", name="Cambria", size=12)
f["C58"] = "Comprobación: el VP neto a la TIR (L55) debe ser 0"
for j, w in enumerate([7, 12, 10, 12, 12, 11, 12, 12, 11, 12, 11, 12], 1): f.column_dimensions[L(j)].width = w
f.row_dimensions[3].height = 32; f.freeze_panes = "B4"
F = lambda col: f"Flujos_UF!{col}{R0}:{col}{RL}"

# ---------- Resumen ----------
r = wb.create_sheet("Resumen", 0)
r["A1"] = "Valor presente de los objetivos en UF y TIR requerida"; r["A1"].font = Font(bold=True, size=14, name="Cambria")
r["A2"] = "Moneda funcional UF. Dólar y UF del 11-ago-2026. Capital invertido USD 144.000 y 19 aportes de USD 10.000."
head(r, 4, ["Concepto", "VP a 2,5% (UF)", "% de las metas", "VP a la TIR (UF)", "% de las metas"])
items = [("Capital invertido", "B"), ("Aportes (19)", "C"), ("Recursos (capital + aportes)", None),
         ("Educación (Vicente + Emilia)", "DE"), ("Villarrica (aporte de la cartera)", "F"), ("Herencia", "G"), ("Total metas", None)]
fr = lambda col, fac: f"SUMPRODUCT({F(col)},{F(fac)})"
r["A5"], r["B5"], r["D5"] = "Capital invertido", f"={fr('B','I')}", f"={fr('B','K')}"
r["A6"], r["B6"], r["D6"] = "Aportes (19)", f"={fr('C','I')}", f"={fr('C','K')}"
r["A7"], r["B7"], r["D7"] = "Recursos (capital + aportes)", "=B5+B6", "=D5+D6"
r["A8"], r["B8"], r["D8"] = "Educación (Vicente + Emilia)", f"=-({fr('D','I')}+{fr('E','I')})", f"=-({fr('D','K')}+{fr('E','K')})"
r["A9"], r["B9"], r["D9"] = "Villarrica (aporte de la cartera)", f"=-{fr('F','I')}", f"=-{fr('F','K')}"
r["A10"], r["B10"], r["D10"] = "Herencia", f"=-{fr('G','I')}", f"=-{fr('G','K')}"
r["A11"], r["B11"], r["D11"] = "Total metas", "=SUM(B8:B10)", "=SUM(D8:D10)"
for i in (8, 9, 10, 11): r[f"C{i}"] = f"=B{i}/$B$11"; r[f"E{i}"] = f"=D{i}/$D$11"
for i in range(5, 12):
    for c in "BD": r[f"{c}{i}"].number_format = "#,##0"
    for c in "CE": r[f"{c}{i}"].number_format = "0.0%"
    r[f"A{i}"].font = B if i in (7, 11) else N
r["A13"] = "Cobertura a la tasa libre de riesgo (recursos ÷ metas)"; r["B13"] = "=B7/B11"; r["B13"].number_format = "0.0%"
r["A14"] = "Faltante a la tasa libre de riesgo (UF)"; r["B14"] = "=B11-B7"; r["B14"].number_format = "#,##0"
r["A15"] = "Comprobación con anualidad: Co + A·[1−(1+r)^−n]/r (UF)"; r["B15"] = f"={INV}/{USDUF}+{AP}/{USDUF}*(1-(1+{RF})^-{NAP})/{RF}"; r["B15"].number_format = "#,##0"
r["A16"] = "TIR real requerida en UF"; r["B16"] = "=Flujos_UF!B58"; r["B16"].number_format = "0.00%"
r["A17"] = "A la TIR, recursos = metas (diferencia, debe ser 0)"; r["B17"] = "=D7-D11"; r["B17"].number_format = "#,##0.0"
for i in (13, 16): r[f"A{i}"].font = B; r[f"B{i}"].font = Font(bold=True, color="A44F47", name="Cambria", size=12); r[f"B{i}"].fill = FR
r.column_dimensions["A"].width = 52
for c in "BCDE": r.column_dimensions[c].width = 16

# ---------- Escenarios_TIR ----------
e = wb.create_sheet("Escenarios_TIR")
e["A1"] = "TIR real requerida en UF por escenario (cada columna recalcula el flujo completo)"; e["A1"].font = Font(bold=True, size=13, name="Cambria")
esc = [("Base (IPS)", 0, None, None, 1, None), ("Con aporte de USD 30.000", f"={EXTRA}", None, None, 1, None),
       ("14 aportes (riesgo de empleo)", 0, 14, None, 1, None), ("Sin aportes", 0, 0, None, 1, None),
       ("Herencia USD 250.000", 0, None, None, 1, 250000), ("Villarrica 25% menor", 0, None, None, 0.75, None),
       ("Herencia 250.000 + Villarrica −25%", 0, None, None, 0.75, 250000), ("Aporte USD 15.000 al año", 0, None, 15000, 1, None),
       ("Aporte USD 20.000 al año", 0, None, 20000, 1, None)]
labels = ["Escenario", "Aporte extraordinario (USD)", "Número de aportes", "Aporte anual (USD)", "Factor Villarrica", "Herencia (USD)", "TIR requerida"]
for i, lab in enumerate(labels, 3):
    c = e.cell(i, 1, lab); c.font = H if i == 3 else B
    if i == 3: c.fill = FH
for j, (n, ex, nap, ap, fv, her) in enumerate(esc, 2):
    c = e.cell(3, j, n); c.font = H; c.fill = FH; c.alignment = Alignment(wrap_text=True, vertical="center")
    e.cell(4, j, ex); e.cell(5, j, nap if nap is not None else f"={NAP}"); e.cell(6, j, ap if ap is not None else f"={AP}")
    e.cell(7, j, fv); e.cell(8, j, her if her is not None else f"={HER}")
    for k in (4, 5, 6, 7, 8):
        v = e.cell(k, j).value
        if not (isinstance(v, str) and v.startswith("=")): e.cell(k, j).fill = FI
    for k in (4, 6, 8): e.cell(k, j).number_format = "#,##0"
    e.cell(7, j).number_format = "0%"
    col = L(j)
    for t in range(51):
        rr = 12 + t; fr_ = R0 + t
        e.cell(rr, j, f"=IF(Flujos_UF!$A{fr_}=0,({INV}+{col}$4*(1-{S(7)}))/{USDUF},0)"
                      f"+IF(AND(Flujos_UF!$A{fr_}>=1,Flujos_UF!$A{fr_}<={col}$5),{col}$6/{USDUF},0)"
                      f"+Flujos_UF!$D{fr_}+Flujos_UF!$E{fr_}+Flujos_UF!$F{fr_}*{col}$7"
                      f"-IF(Flujos_UF!$A{fr_}={AHER},{col}$8/{USDUF},0)").number_format = "#,##0.0;-#,##0.0;-"
    c = e.cell(9, j, f"=IRR({col}12:{col}62,0.05)"); c.number_format = "0.00%"; c.font = Font(bold=True, color="A44F47", name="Cambria"); c.fill = FR
e["A11"] = "Año / flujo neto (UF)"; e["A11"].font = B
for t in range(51): e.cell(12 + t, 1, t)
e.column_dimensions["A"].width = 28
for j in range(2, 2 + len(esc)): e.column_dimensions[L(j)].width = 15
e.row_dimensions[3].height = 45; e.freeze_panes = "B4"

# ---------- Indice ----------
ix = wb.create_sheet("Indice", 0)
ix["A1"] = "Nexum · Valor presente de los objetivos en UF y TIR requerida"; ix["A1"].font = Font(bold=True, size=14, name="Cambria")
for i, (a, b) in enumerate([("Resumen", "VP de recursos y metas a la tasa libre de riesgo (2,5%) y a la TIR; cobertura de 60%"),
                            ("Supuestos", "Datos de entrada (amarillo): dólar, UF, metas, aportes, tasa libre de riesgo"),
                            ("Flujos_UF", "Flujo año por año (0 a 50) en UF, factores de descuento y TIR con la función IRR"),
                            ("Escenarios_TIR", "TIR requerida con el aporte de noviembre, menos aportes y las palancas")], 3):
    ix.cell(i, 1, a).font = B; ix.cell(i, 2, b).font = N
ix["A8"] = "Todas las cifras son fórmulas: al cambiar un supuesto se recalcula todo. Conversión USD→UF con el dólar real constante (supuesto base)."
ix.column_dimensions["A"].width = 18; ix.column_dimensions["B"].width = 95
wb.save(sys.argv[1]); print("ok", sys.argv[1])
