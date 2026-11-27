"""27-nov · Excel final: parte del modelo 12-nov de Matías (sus 19 hojas intactas) y agrega hojas con las correcciones y
los cálculos nuevos del informe final, un índice y ejemplos de 30 observaciones de los cálculos hechos en Python.
Uso: python3 i_excel_final.py RUTA_CODIGO_M12 MODELO_12NOV.xlsx SALIDA.xlsx"""
import os, sys
import numpy as np, pandas as pd, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L
M12, ENTRADA, SALIDA = sys.argv[1:4]
sys.path.insert(0, M12)
import datos as D
import m12_cartera as K
from m12_config import *
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
RES_M12 = os.path.join(M12, "..", "resultados")
H = pd.read_pickle(os.path.join(RES_M12, "h_base_corregida.pkl")); CD = pd.read_pickle(os.path.join(RES_M12, "c_defensa.pkl"))
AT = pd.read_pickle(os.path.join(RES_M12, "a_tir_uf_moneda.pkl")); AV = pd.read_pickle(os.path.join(RES_M12, "b_aversion.pkl"))
VV = pd.read_pickle(os.path.join(RAIZ, "resultados", "resultados_vivo.pkl"))
AGF_DP = pd.read_excel(os.path.join(RAIZ, "..", "entregables", "AGF_desempleo_y_palancas.xlsx"), sheet_name=None)

NAVY = "1F3864"; F_T = Font(name="Arial", size=14, bold=True, color=NAVY); F_S = Font(name="Arial", size=9, color="595959")
F_H = Font(name="Arial", size=10, bold=True, color="FFFFFF"); FILL_H = PatternFill("solid", fgColor=NAVY)
F_N = Font(name="Arial", size=10); F_B = Font(name="Arial", size=10, bold=True); F_IN = Font(name="Arial", size=10, color="0000FF")
F_LK = Font(name="Arial", size=10, color="008000"); FILL_PY = PatternFill("solid", fgColor="EDEDED"); FILL_KEY = PatternFill("solid", fgColor="FFF2CC")
F_SEC = Font(name="Arial", size=11, bold=True, color=NAVY)
PCT, PCT1, NUM, INT, USD = "0.00%", "0.0%", "#,##0.00", "#,##0", "#,##0.00"
wb = openpyxl.load_workbook(ENTRADA)

def hoja(nombre, titulo, sub, anchos=None):
    ws = wb.create_sheet(nombre); ws["A1"] = titulo; ws["A1"].font = F_T; ws["A2"] = sub; ws["A2"].font = F_S
    for i, w in enumerate(anchos or [], 1): ws.column_dimensions[L(i)].width = w
    return ws
def cab(ws, fila, col, textos):
    for j, t in enumerate(textos):
        c = ws.cell(fila, col + j, t); c.font = F_H; c.fill = FILL_H; c.alignment = Alignment(wrap_text=True, vertical="center")
def put(ws, ref, v, font=F_N, fmt=None, fill=None):
    c = ws[ref] if isinstance(ref, str) else ws.cell(*ref); c.value = v; c.font = font
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    return c
def sec(ws, ref, t): put(ws, ref, t, F_SEC)
def tabla_py(ws, fila, col, df, fmts=None, idx=False):
    d = df.reset_index() if idx else df
    cab(ws, fila, col, [str(c) for c in d.columns])
    for i, row in enumerate(d.itertuples(index=False), 1):
        for j, v in enumerate(row):
            v = v.item() if hasattr(v, "item") else v
            c = ws.cell(fila + i, col + j, v); c.font = F_N
            if isinstance(v, (float, int)) and not isinstance(v, bool):
                c.fill = FILL_PY; c.number_format = (fmts or {}).get(d.columns[j], PCT)
    return fila + len(d) + 1
R0, R1 = 5, 168                                                     # filas de datos mensuales (ene-2013 a ago-2026)

# ===================== 1. Backtest con comisión sobre el capital de cada mes =====================
ws = hoja("BT_capital_variable", "Backtest corregido: comisión de USD 10 por orden sobre el capital de cada mes",
          "Base del informe final (decisión del grupo, 27-nov). Momentum con la regla del IPS (10 acciones, banda top 25). La versión de Matías (Cartera_69) divide la comisión por el capital inicial (USD 144.000) todos los meses: queda como versión conservadora.",
          [12, 14, 12, 10, 12, 12, 12, 14, 12, 12, 11, 11, 11, 12, 10, 3, 44, 14])
cab(ws, 4, 1, ["Fecha", "Valor al inicio del mes (USD)", "Retorno bruto", "Órdenes del mes", "Comisión (USD)", "Comisión (% del valor)", "Retorno neto",
               "Valor al cierre (USD)", "Benchmark oficial", "Retorno activo", "Índice Nexum", "Índice benchmark", "Caída desde el máximo",
               "Comisión % con capital fijo (Matías)", "T-Bills"])
for r in range(R0, R1 + 1):
    put(ws, f"A{r}", f"=Cartera_69!A{r}", F_LK, "mmm-yyyy")
    put(ws, f"B{r}", "=Supuestos!$B$7" if r == R0 else f"=H{r-1}", F_N if r > R0 else F_LK, USD)
    put(ws, f"C{r}", f"=Cartera_69!H{r}", F_LK, PCT); put(ws, f"D{r}", f"=Cartera_69!I{r}", F_LK, NUM)
    put(ws, f"E{r}", f"=D{r}*Supuestos!$B$8", fmt=USD); put(ws, f"F{r}", f"=E{r}/B{r}", fmt="0.000%"); put(ws, f"G{r}", f"=C{r}-F{r}", fmt=PCT)
    put(ws, f"H{r}", f"=B{r}*(1+G{r})", fmt=USD); put(ws, f"I{r}", f"=Cartera_69!L{r}", F_LK, PCT); put(ws, f"J{r}", f"=G{r}-I{r}", fmt=PCT)
    put(ws, f"K{r}", f"=100*(1+G{r})" if r == R0 else f"=K{r-1}*(1+G{r})", fmt=NUM)
    put(ws, f"L{r}", f"=100*(1+I{r})" if r == R0 else f"=L{r-1}*(1+I{r})", fmt=NUM)
    put(ws, f"M{r}", f"=K{r}/MAX(K${R0}:K{r})-1", fmt=PCT); put(ws, f"N{r}", f"=E{r}/Supuestos!$B$7", fmt="0.000%"); put(ws, f"O{r}", f"=Datos!N{r}", F_LK, PCT)
ws.freeze_panes = "B5"
met = [("Retorno anual neto (capital de cada mes)", f"=(K{R1}/100)^(12/164)-1", PCT), ("Retorno anual del benchmark oficial", f"=(L{R1}/100)^(12/164)-1", PCT),
       ("Retorno activo (promedio mensual × 12)", f"=AVERAGE(J{R0}:J{R1})*12", PCT), ("Volatilidad anual", f"=_xlfn.STDEV.S(G{R0}:G{R1})*SQRT(12)", PCT),
       ("Sharpe (exceso sobre T-Bills)", f"=(AVERAGE(G{R0}:G{R1})-AVERAGE(O{R0}:O{R1}))*12/(_xlfn.STDEV.S(G{R0}:G{R1})*SQRT(12))", NUM),
       ("Máxima caída", f"=MIN(M{R0}:M{R1})", PCT), ("Tracking error", f"=_xlfn.STDEV.S(J{R0}:J{R1})*SQRT(12)", PCT), ("Information ratio", "=R7/R11", NUM),
       ("Beta frente al S&P 500", f"=_xlfn.COVARIANCE.S(G{R0}:G{R1},Datos!B{R0}:B{R1})/_xlfn.VAR.S(Datos!B{R0}:B{R1})", NUM),
       ("VaR 95% mensual (histórico)", f"=-_xlfn.PERCENTILE.INC(G{R0}:G{R1},0.05)", PCT),
       ("Costo de la comisión, % anual (capital de cada mes)", f"=AVERAGE(F{R0}:F{R1})*12", PCT), ("Costo de la comisión, % anual (capital fijo, Matías)", f"=AVERAGE(N{R0}:N{R1})*12", PCT),
       ("Valor final de USD 144.000 (sin aportes)", f"=H{R1}", USD), ("Retorno neto de Matías (capital fijo), para comparar", "=Metricas!B7", PCT)]
cab(ws, 4, 17, ["Métrica (ene-2013 a ago-2026)", "Valor"])
for i, (a, f, fm) in enumerate(met, 5):
    put(ws, f"Q{i}", a); put(ws, f"R{i}", f, F_B, fm, FILL_KEY if i in (5, 7, 11, 12) else None)
put(ws, "Q21", "Por qué: una comisión fija en dólares pesa menos a medida que la cuenta crece. Dividir siempre por USD 144.000 sobrestima su costo en los años en que la cartera vale más.", F_S)

# ===================== 2. Auditoría de la comisión =====================
ws = hoja("Auditoria_comision", "Auditoría del modelo 12-nov: tratamiento de la comisión", "Gris: resultado de analisis_17nov/f_auditoria_comision.py y h_base_corregida.py. Decisiones del grupo del 27-nov en la última columna.", [58, 13, 13, 13, 13, 13, 13, 50])
mA = H["metricas_A"]
aud = pd.DataFrame([
    ["Matías: comisión sobre capital fijo de USD 144.000", 0.0891, 0.1011, -0.0119, 0.0269, -0.4420, "Versión conservadora"],
    ["Sin comisión (bruto)", 0.0999, 0.1011, -0.0019, 0.0267, -0.0721, "Referencia"],
    ["Comisión sobre el capital de cada mes (sin aportes)", mA["Retorno anual"], mA["Retorno benchmark"], mA["Retorno activo"], mA["Tracking error"], mA["Information ratio"], "BASE DEL INFORME"],
    ["Comisión sobre el capital de cada mes (con aportes de USD 10.000)", 0.0952, 0.1011, -0.0062, 0.0267, -0.2327, "Sensibilidad"],
    ["Regla operada desde el 6-oct: Momentum 7 (capital fijo)", 0.0915, 0.1011, -0.0096, 0.0270, -0.3557, "Análisis posterior (cambio operado documentado)"]],
    columns=["Variante del backtest", "Retorno anual", "Benchmark", "Retorno activo", "Tracking error", "Information ratio", "Uso en el informe"])
f = tabla_py(ws, 4, 1, aud, {"Information ratio": NUM})
mc = pd.DataFrame([["Regla del IPS (Momentum 10), USD 10 por orden", 143.1, 0.997, 0.571, 0.351, 0.351, "BASE DEL INFORME"],
                   ["Regla operada (Momentum 7), USD 10 por orden", 117.4, 0.997, 0.586, 0.370, 0.370, "Análisis posterior"],
                   ["Regla operada, broker real (USD 1 por orden)", 117.4, 0.998, 0.631, 0.436, 0.436, "Sensibilidad: costo fuera de StockTrak"],
                   ["Sin comisión", 0, 0.998, 0.635, 0.444, 0.444, "Referencia"]],
                  columns=["Montecarlo prospectivo (metas en su moneda)", "Órdenes/año", "P(Educación)", "P(Villarrica)", "P(Herencia)", "P(3 metas)", "Uso en el informe"])
sec(ws, f"A{f+1}", "Montecarlo: la comisión ya se descuenta como monto fijo en dólares (correcto); cambia solo el número de órdenes")
tabla_py(ws, f + 2, 1, mc, {"Órdenes/año": NUM})

# ===================== 3. AGF con su comisión (TAC) =====================
ws = hoja("AGF_TAC", "AGF con su comisión: probabilidad de cumplir las metas según la TAC", "La simulación del 12-nov usaba retornos de índices (sin comisión del fondo): 37,2%. Aquí la TAC se resta del retorno real anual. Gris: h_base_corregida.py, 20.000 escenarios.", [16, 14, 14, 14, 14, 3, 52, 14])
T = H["agf_tac"].rename(columns={"P(3 objetivos)": "P(3 metas)"})
f = tabla_py(ws, 4, 1, T, {"TAC AGF": "0.00%"})
put(ws, "G4", "Nexum (USD 10 por orden, regla del IPS): P(3 metas)", F_B); put(ws, "H4", H["nexum_base_mc"]["P(3 objetivos)"], F_B, PCT1, FILL_PY)
put(ws, "G5", "TAC de equilibrio (AGF = Nexum)", F_B); put(ws, "H5", H["tac_equilibrio"], F_B, "0.00%", FILL_KEY)
put(ws, "G6", "TAC base: mediana retail, Balanceado Agresivo (CMF 2023, Tabla 2; la AGF tiene 85% en renta variable)", F_N); put(ws, "H6", 0.027, F_IN, "0.00%", FILL_KEY)
put(ws, "G7", "P(3 metas) de la AGF con la TAC base (interpolada)", F_N)
put(ws, "H7", "=FORECAST(H6,INDEX(E5:E22,MATCH(H6,A5:A22,1)):INDEX(E5:E22,MATCH(H6,A5:A22,1)+1),INDEX(A5:A22,MATCH(H6,A5:A22,1)):INDEX(A5:A22,MATCH(H6,A5:A22,1)+1))", F_B, PCT1)
for i, t in enumerate(["Lectura: con cualquier TAC sobre ~0,11% anual, la AGF cumple las 3 metas en igual o menor proporción que Nexum.",
                       "El costo de Nexum incluye solo las transacciones (USD 10 por orden); no incluye un honorario de asesoría.",
                       "Fuentes: CMF, Informe de Costos de Inversión en Fondos Mutuos 2023, Tabla 2 (retail, sep-2023): Balanceado Agresivo p20 1,5%, mediana 2,7%, p80 3,7%. AAFM, TAC ago-2025, Cuadro 3: Balanceado Agresivo mediana 1,67%; Cuadro 1: Balanceado mediana 1,47%."], 9):
    put(ws, f"G{i}", t, F_S)

# ===================== 4. AGF vs Nexum: desempleo y palancas =====================
ws = hoja("AGF_desempleo_palancas", "AGF vs Nexum: desempleo de Tomás y palancas", "Gris: e_agf_desempleo_palancas.py (10.000 escenarios). AGF con y sin su TAC.", [30, 62, 14, 14, 14, 14])
f = tabla_py(ws, 4, 1, AGF_DP["Desempleo_AGF_vs_Nexum"])
tabla_py(ws, f + 2, 1, AGF_DP["Palancas_AGF_vs_Nexum"])

# ===================== 5. Estrés =====================
ws = hoja("Estres", "Estrés del Montecarlo: año tipo 2022 y prueba de estrés inversa", "El año 2022 (acciones y bonos largos caen juntos; −19% real para la cartera) se fuerza en años clave; el estrés inverso resta o suma retorno real a todos los meses. Gris: c_defensa_calculos.py.", [46, 14, 14, 14, 14])
e22 = CD["estres_2022"].dropna(subset=["P(Educación)"]).rename(columns={"P(3 objetivos)": "P(3 metas)"})
f = tabla_py(ws, 4, 1, e22)
tabla_py(ws, f + 2, 1, CD["estres_inverso"].rename(columns={"P(3 objetivos)": "P(3 metas)"}), {"Ajuste retorno real anual": "+0.0%;-0.0%"})

# ===================== 6. Aversión al riesgo y tracking error =====================
ws = hoja("Aversion_TE", "Aversión al riesgo del cliente y tracking error", "Grable y Lytton (1999), 13 preguntas; rangos de clasificación de la versión de Rutgers (el paper no trae cortes). A despejada de las preguntas de apuestas con utilidad CARA. TE óptimo = IR / A (Grinold y Kahn).", [44, 34, 9, 3, 30, 12, 12, 12, 12])
grable = [("1. Cómo te describiría un amigo", "Toma riesgos tras investigar", 3), ("2. Programa de TV", "50% de ganar USD 5.000", 2),
          ("3. Pierdes el empleo antes de vacaciones", "Vacaciones más modestas", 2), ("5. Recibes USD 20.000", "Acciones o fondos de acciones", 3),
          ("6. Comodidad invirtiendo en acciones", "Algo cómodo", 2), ("8. Palabra asociada a riesgo", "Oportunidad", 3),
          ("12. Bonos del gobierno vs activos reales", "Mitad a activos reales", 2), ("14. Mejor y peor caso", "+2.600 / −800", 3),
          ("16. Ganancia segura vs apuesta", "Ganancia segura de 500", 1), ("17. Pérdida segura vs apuesta", "50% de perder 1.000", 3),
          ("18. Herencia en un solo instrumento", "Fondo mixto acciones y bonos", 2), ("19. Distribución de USD 20.000", "30/40/30 bajo/medio/alto", 2),
          ("20. Mina de oro (20% de éxito)", "Un mes de sueldo", 2)]
cab(ws, 4, 1, ["Pregunta (número del paper)", "Respuesta", "Puntos"])
for i, (q, a, p) in enumerate(grable, 5): put(ws, f"A{i}", q); put(ws, f"B{i}", a); put(ws, f"C{i}", p, F_IN)
put(ws, "A18", "Puntaje total (13 a 47)", F_B); put(ws, "C18", "=SUM(C5:C17)", F_B, INT, FILL_KEY)
cab(ws, 4, 5, ["Rango (Rutgers)", "Desde", "Hasta"])
for i, (n, a, b) in enumerate([("Baja", 0, 18), ("Bajo el promedio", 19, 22), ("Promedio (moderada)", 23, 28), ("Sobre el promedio", 29, 32), ("Alta", 33, 47)], 5):
    put(ws, f"E{i}", n); put(ws, f"F{i}", a, F_IN); put(ws, f"G{i}", b, F_IN)
put(ws, "E11", "Clasificación de la familia", F_B); put(ws, "F11", "=LOOKUP(C18,F5:F9,E5:E9)", F_B, None, FILL_KEY)
sec(ws, "A21", "A despejada de las apuestas (utilidad CARA: u(x) = −e^(−a·x); equivalente cierto CE = −ln(Σ p·e^(−a·x)) / a)")
put(ws, "A22", "a (aversión absoluta, por dólar): pruebe valores"); put(ws, "B22", 0.0001, F_IN, "0.000000", FILL_KEY)
put(ws, "A23", "Riqueza de referencia W (USD)"); put(ws, "B23", 150000, F_IN, INT); put(ws, "A24", "A = a × W (aversión relativa)"); put(ws, "B24", "=B22*B23", F_B, NUM)
cab(ws, 26, 1, ["P2 programa de TV: opción", "Pago si gana (USD)", "Prob."]); put(ws, "E26", "CE (USD)", F_H, fill=FILL_H)
for i, (o, x, p) in enumerate([("a) 1.000 seguro", 1000, 1), ("b) 50% de 5.000 (ELEGIDA)", 5000, .5), ("c) 25% de 10.000", 10000, .25), ("d) 5% de 100.000", 100000, .05)], 27):
    put(ws, f"A{i}", o); put(ws, f"B{i}", x, F_IN, INT); put(ws, f"C{i}", p, F_IN, "0%")
    put(ws, f"E{i}", f"=-LN(C{i}*EXP(-$B$22*B{i})+(1-C{i}))/$B$22", fmt=USD)
put(ws, "A31", "Opción con mayor CE"); put(ws, "B31", "=INDEX(A27:A30,MATCH(MAX(E27:E30),E27:E30,0))", F_B)
cab(ws, 33, 1, ["P14 mejor/peor caso (50/50): opción", "Mejor caso (USD)", "Peor caso"]); put(ws, "E33", "CE (USD)", F_H, fill=FILL_H)
for i, (o, x, y) in enumerate([("a) +200 / 0", 200, 0), ("b) +800 / −200", 800, -200), ("c) +2.600 / −800 (ELEGIDA)", 2600, -800), ("d) +4.800 / −2.400", 4800, -2400)], 34):
    put(ws, f"A{i}", o); put(ws, f"B{i}", x, F_IN, INT); put(ws, f"C{i}", y, F_IN, INT)
    put(ws, f"E{i}", f"=-LN(0.5*EXP(-$B$22*B{i})+0.5*EXP(-$B$22*C{i}))/$B$22", fmt=USD)
put(ws, "A38", "Opción con mayor CE"); put(ws, "B38", "=INDEX(A34:A37,MATCH(MAX(E34:E37),E34:E37,0))", F_B)
put(ws, "A40", "Rango de A consistente con P2 y P14 a la vez (Python)", F_B); put(ws, "B40", f"{AV['A_rango'][0]:.1f} a {AV['A_rango'][1]:.1f}", F_B, None, FILL_PY)
put(ws, "A41", "P16 (500 seguro): consistente con cualquier A > 0. P17 (arriesgar en pérdidas): ninguna A > 0 la explica (efecto de encuadre, Kahneman y Tversky, 1979).", F_S)
sec(ws, "A43", "Tracking error óptimo: TE* = IR / A   (maximiza U = α − ½·A·TE², con α = IR·TE)")
cab(ws, 44, 1, ["A del cliente", "IR esperado 0,20", "IR esperado 0,35", "IR esperado 0,50"])
for i, a in enumerate([2.5, 5.5, 7.7, 9.0], 45):
    put(ws, f"A{i}", a, F_IN, NUM)
    for j, ir in enumerate([0.2, 0.35, 0.5]): put(ws, (i, 2 + j), f"=IFERROR({ir}/$A{i},\"\")", fmt=PCT1)
put(ws, "A49", "7,7 = A implícita de la cartera (exceso de retorno histórico ÷ varianza). 9 = cota inferior de las apuestas de Grable-Lytton.", F_S)
sec(ws, "A51", "Presupuesto de tracking error: escalar las apuestas activas (k) respetando los techos del IPS (volatilidad ≤ 12%, caída ≥ −25%)")
cab(ws, 52, 1, ["k (escala de apuestas)", "Tracking error", "Volatilidad (fórmula)", "Máx. caída (Python)"])
rA = H["serie_A"]; bA = K.benchmark(W_A).reindex(rA.index); aA = rA - bA
for i, k in enumerate(np.arange(0, 6.01, 0.5), 53):
    put(ws, f"A{i}", float(k), F_IN, NUM); put(ws, f"B{i}", f"=A{i}*BT_capital_variable!$R$11", fmt=PCT1)
    put(ws, f"C{i}", f"=SQRT(_xlfn.VAR.S(BT_capital_variable!$I${R0}:$I${R1})+A{i}^2*_xlfn.VAR.S(BT_capital_variable!$J${R0}:$J${R1})+2*A{i}*_xlfn.COVARIANCE.S(BT_capital_variable!$I${R0}:$I${R1},BT_capital_variable!$J${R0}:$J${R1}))*SQRT(12)", fmt=PCT1)
    w_ = (1 + bA + k * aA).cumprod(); put(ws, f"D{i}", float((w_ / w_.cummax() - 1).min()), fmt=PCT1, fill=FILL_PY)
put(ws, "A66", "Lectura: la correlación entre el retorno activo y el benchmark es negativa (−0,43), por eso más apuesta activa no sube la volatilidad hasta k ≈ 4 (TE ≈ 10%).", F_S)

# ===================== 7. Asignación táctica (sobre la base corregida) =====================
ws = hoja("Tactica", "Asignación táctica por tendencia de 10 meses (prueba)", "Señal del mes anterior (sin anticipación): si el precio está bajo su media de 10 meses, esa clase baja y el peso va a caja (o a la otra clase). Base: backtest con comisión sobre el capital de cada mes. Faber (2007); Moskowitz, Ooi y Pedersen (2012).", [60, 12, 12, 12, 12, 10, 10, 12, 12])
px = D.etf_nucleo()[["SPY", "TLH"]].resample("ME").last()
sig = lambda s: (px[s] > px[s].rolling(10).mean()).shift(1).reindex(K.IDX).fillna(True).astype(bool)
sS, sT = sig("SPY"), sig("TLH"); n_ = K.C[["SPY", "TLH", "VCLT", "BIL"]].reindex(K.IDX); bon = 0.5 * n_.TLH + 0.5 * n_.VCLT
V = INV * (1 + rA).cumprod().shift(1).fillna(1.0); V.iloc[0] = INV
def regla(lab, dS, dB, dC):
    d = pd.DataFrame({"S": dS, "B": dB, "C": dC}, index=K.IDX).astype(float)
    ords = (d.S.diff().abs() > 1e-9).astype(int) + 2 * (d.B.diff().abs() > 1e-9).astype(int) + (d.C.diff().abs() > 1e-9).astype(int)
    r = rA + d.S * n_.SPY + d.B * bon + d.C * n_.BIL - COMISION * ords / V
    m = K.metricas(r, K.benchmark(W_A))
    return {"Regla": lab, "Retorno anual": m["Retorno anual"], "Volatilidad": m["Volatilidad"], "Máx. caída": m["Máx. caída"], "Tracking error": m["Tracking error"],
            "Information ratio": m["Information ratio"], "Sharpe": m["Sharpe"], "Órdenes extra/año": ords.sum() / (len(K.IDX) / 12), "Retorno 2022": (1 + r.loc["2022"]).prod() - 1}
z = np.zeros(len(K.IDX)); filas = [regla("Sin táctica (base)", z, z, z)]
for t in [0.05, 0.10]:
    d = np.where(sS, t, -t); filas.append(regla(f"A · acciones ↔ bonos ±{t:.0%}", d, -d, z))
    filas.append(regla(f"B · acciones → caja si su tendencia es negativa (−{t:.0%})", np.where(sS, 0, -t), z, np.where(sS, 0, t)))
    dS_, dB_ = np.where(sS, 0, -t), np.where(sT, 0, -t); filas.append(regla(f"C · cada clase a caja si su tendencia es negativa (−{t:.0%} c/u)", dS_, dB_, -(dS_ + dB_)))
TAC_T = pd.DataFrame(filas); tabla_py(ws, 4, 1, TAC_T, {"Information ratio": NUM, "Sharpe": NUM, "Órdenes extra/año": NUM})
put(ws, "A15", f"Meses con tendencia negativa 2013-2026: S&P 500 {(~sS).mean():.0%}, Tesoro largo {(~sT).mean():.0%}. Decisión pendiente del grupo; no aplicada a la cartera operada.", F_S)

# ===================== 8. TIR en UF =====================
ws = hoja("TIR_UF", "TIR requerida en UF", "Flujos del cliente en UF. El capital y los aportes son dólares que se convierten a UF al tipo de cambio real de cada año; g = tendencia real del dólar frente a la UF (0 = paridad de poder de compra, supuesto del modelo).", [10, 16, 16, 16, 16, 16, 3, 48, 14])
put(ws, "H4", "Capital invertido (USD)"); put(ws, "I4", "=Supuestos!B7", F_LK, INT)
put(ws, "H5", "USD por UF (11-ago-2026)"); put(ws, "I5", "=Supuestos!B16", F_LK, NUM)
put(ws, "H6", "Aporte anual (USD) · años 1 a 19"); put(ws, "I6", 10000, F_IN, INT); put(ws, "H7", "Número de aportes"); put(ws, "I7", 19, F_IN, INT)
put(ws, "H8", "Villarrica (UF, año 25)"); put(ws, "I8", 10500, F_IN, INT); put(ws, "H9", "Herencia (USD reales, año 50)"); put(ws, "I9", 500000, F_IN, INT)
put(ws, "H10", "g: tendencia real anual del dólar vs UF"); put(ws, "I10", 0, F_IN, "0.0%", FILL_KEY)
put(ws, "H12", "TIR requerida en UF", F_B); put(ws, "I12", "=IRR(F5:F55,0.04)", F_B, PCT, FILL_KEY)
put(ws, "H13", "Tasa libre de riesgo real en UF (swap cámara UF 10 años)"); put(ws, "I13", 0.026, F_IN, PCT)
put(ws, "H14", "Prima de riesgo requerida", F_B); put(ws, "I14", "=I12-I13", F_B, PCT)
put(ws, "H15", "Fuente tasa UF: Banco Central de Chile, informe diario de operaciones (sep-oct 2026: 2,52%-2,74%).", F_S)
from objetivos import pagos_educacion
edu = pagos_educacion()
cab(ws, 4, 1, ["Año", "Factor USD→UF", "Entradas (UF)", "Educación (UF)", "Otras metas (UF)", "Flujo neto (UF)"])
for t in range(0, 51):
    r = 5 + t; put(ws, f"A{r}", t, fmt=INT); put(ws, f"B{r}", f"=(1+$I$10)^A{r}/$I$5", fmt="0.00000")
    put(ws, f"C{r}", f"=IF(A{r}=0,$I$4,IF(A{r}<=$I$7,$I$6,0))*B{r}", fmt=NUM)
    put(ws, f"D{r}", edu.get(t, 0.0) / USD_UF0 if t in edu else 0, F_IN, NUM)
    put(ws, f"E{r}", f"=IF(A{r}=25,$I$8,0)+IF(A{r}=50,$I$9*B{r},0)", fmt=NUM); put(ws, f"F{r}", f"=C{r}-D{r}-E{r}", fmt=NUM)
f = tabla_py(ws, 18, 8, AT["tir_uf"].rename(columns={"Supuesto dólar real vs UF": "Supuesto"}))

# ===================== 9. Riesgo cambiario medido en UF =====================
ws = hoja("Moneda_UF", "Riesgo de invertir fuera de EE.UU., medido en UF (2013-2026)", "Retornos en UF = (1 + retorno en USD) × (1 + variación USD/CLP) ÷ (1 + variación UF) − 1. Gris: a_tir_uf_y_moneda.py.", [40, 13, 13, 16, 16, 16])
f = tabla_py(ws, 4, 1, AT["moneda"])
for i, (k, v) in enumerate(AT["efa_vs_spy"].items(), f + 2): put(ws, f"A{i}", k); put(ws, f"B{i}", float(v), fmt=NUM, fill=FILL_PY)
put(ws, f"A{f+6}", "Lectura: en UF, EFA no fue más riesgoso que el S&P 500; el peso chileno domina el riesgo y amortigua las caídas. El argumento del benchmark es el universo invertido y la cobertura USD/CLP, no un supuesto menor riesgo.", F_S)

# ===================== 10. Supuestos de mercado frente a gestoras =====================
ws = hoja("CMA_comparacion", "Supuestos de retorno (CMA) frente a J.P. Morgan y Vanguard", "Cifras de las gestoras: nominales en USD; reales = (1 + nominal) ÷ (1 + inflación EE.UU. de Supuestos!B17) − 1.", [36, 14, 16, 16, 16, 16, 16, 16])
cab(ws, 4, 1, ["Activo", "Nexum (real)", "J.P. Morgan 2026 (nominal)", "J.P. Morgan (real)", "Vanguard mín. (nominal)", "Vanguard máx. (nominal)", "Vanguard mín. (real)", "Vanguard máx. (real)"])
for i, (a, nx, jp, vl, vh) in enumerate([("Acciones EE.UU. (S&P 500)", 0.05, 0.067, 0.04, 0.05), ("Tesoro largo (TLH)", 0.026, 0.049, 0.038, 0.048), ("Corporativos grado de inversión (VCLT)", 0.032, 0.052, None, None)], 5):
    put(ws, f"A{i}", a); put(ws, f"B{i}", nx, F_IN, PCT1); put(ws, f"C{i}", jp, F_IN, PCT1); put(ws, f"D{i}", f"=(1+C{i})/(1+Supuestos!$B$17)-1", fmt=PCT1)
    if vl is not None:
        put(ws, f"E{i}", vl, F_IN, PCT1); put(ws, f"F{i}", vh, F_IN, PCT1)
        put(ws, f"G{i}", f"=(1+E{i})/(1+Supuestos!$B$17)-1", fmt=PCT1); put(ws, f"H{i}", f"=(1+F{i})/(1+Supuestos!$B$17)-1", fmt=PCT1)
put(ws, "A9", "Fuentes: J.P. Morgan Asset Management, 2026 Long-Term Capital Market Assumptions (U.S. large cap 6,7%; Treasuries largos 4,9%; IG credit 5,2%). Vanguard, VEMO 2026 (acciones EE.UU. 4%-5%; bonos EE.UU. 3,8%-4,8%).", F_S)
put(ws, "A10", "Lectura: en renta fija coincidimos con ambas gestoras; en acciones de EE.UU. somos más optimistas (5% real vs 4,6% y 2%-3%). Un punto menos de retorno real baja las 3 metas de 35% a ~18% (hoja Estres).", F_S)

# ===================== 11-12. Resultados en vivo (StockTrak) =====================
CARP = os.path.join(RAIZ, "datos", "stocktrak_2026-11-25")
num = lambda s: float(str(s).replace("$", "").replace(",", "")) if str(s) not in ("nan", "") else 0.0
tx = pd.read_csv(os.path.join(CARP, "TransactionHistory.csv")); tx["fecha"] = pd.to_datetime(tx.CreateDate.str[:10], format="%m/%d/%Y")
tx = tx.sort_values("fecha", kind="stable").reset_index(drop=True)
P = VV["posiciones"]; clase = dict(zip(P["Símbolo"], P["Clase"]))
ws = hoja("Vivo_transacciones", "StockTrak: historial de transacciones (14-sep a 25-nov-2026)", "Export TransactionHistory del 25-nov. El historial no incluye la comisión: columna G = 1 si es orden (compra o venta) y H = USD 10 por orden. 'Cash Correction' = bono de USD 30.000 que depositó Tomás el 13-nov (aporte del cliente, no rentabilidad).", [12, 10, 16, 10, 11, 14, 8, 11, 26, 14])
cab(ws, 4, 1, ["Fecha", "Símbolo", "Tipo", "Cantidad", "Precio (USD)", "Monto (USD)", "¿Orden?", "Comisión (USD)", "Clase", "Monto neto (USD)"])
for i, r in tx.iterrows():
    f_ = 5 + i; s = r.Symbol if isinstance(r.Symbol, str) else ""
    put(ws, f"A{f_}", r.fecha.to_pydatetime(), F_IN, "dd-mm-yyyy"); put(ws, f"B{f_}", s, F_IN); put(ws, f"C{f_}", r.TransactionType, F_IN)
    put(ws, f"D{f_}", num(r.Quantity), F_IN, NUM); put(ws, f"E{f_}", num(r.Price), F_IN, "#,##0.0000"); put(ws, f"F{f_}", num(r.Amount), F_IN, USD)
    put(ws, f"G{f_}", f'=IF(OR(ISNUMBER(SEARCH("Buy",C{f_})),ISNUMBER(SEARCH("Sell",C{f_}))),1,0)', fmt=INT)
    put(ws, f"H{f_}", f"=G{f_}*Supuestos!$B$8", fmt=USD); put(ws, f"I{f_}", clase.get(s, "Aporte de Tomás (bono)" if not s else ""), F_IN); put(ws, f"J{f_}", f"=F{f_}-H{f_}", fmt=USD)
NT = 5 + len(tx) - 1; ws.freeze_panes = "A5"
rng = lambda c: f"Vivo_transacciones!${c}$5:${c}${NT}"

ws = hoja("Vivo_resultados", "Resultados de la inversión: ganancias y pérdidas, rentabilidad y benchmark (al 25-nov-2026)",
          "Fórmulas sobre Vivo_transacciones. G/P total = ventas + valor de mercado + dividendos − compras − comisiones. Realizada / no realizada (costo promedio) en gris, desde g_resultados_vivo.py.",
          [10, 26, 13, 13, 12, 12, 14, 13, 13, 13, 3, 46, 15])
cab(ws, 4, 1, ["Símbolo", "Clase", "Compras (USD)", "Ventas (USD)", "Dividendos (USD)", "Comisiones (USD)", "Valor de mercado 25-nov", "G/P total (USD)", "G/P realizada", "G/P no realizada"])
Ps = P.sort_values(["Clase", "Símbolo"]).reset_index(drop=True)
for i, r in Ps.iterrows():
    f_ = 5 + i; s = r["Símbolo"]
    put(ws, f"A{f_}", s); put(ws, f"B{f_}", r["Clase"])
    put(ws, f"C{f_}", f'=-SUMIFS({rng("F")},{rng("B")},A{f_},{rng("C")},"*Buy*")', fmt=USD)
    put(ws, f"D{f_}", f'=SUMIFS({rng("F")},{rng("B")},A{f_},{rng("C")},"*Sell*")', fmt=USD)
    put(ws, f"E{f_}", f'=SUMIFS({rng("F")},{rng("B")},A{f_},{rng("C")},"Dividends")', fmt=USD)
    put(ws, f"F{f_}", f'=SUMIFS({rng("H")},{rng("B")},A{f_})', fmt=USD)
    put(ws, f"G{f_}", float(r["Valor de mercado"]), F_IN, USD); put(ws, f"H{f_}", f"=D{f_}+G{f_}+E{f_}-C{f_}-F{f_}", F_B, USD)
    put(ws, f"I{f_}", float(r["G/P realizada"]), fmt=USD, fill=FILL_PY); put(ws, f"J{f_}", float(r["G/P no realizada"]), fmt=USD, fill=FILL_PY)
NP = 5 + len(Ps) - 1; put(ws, f"A{NP+1}", "Total", F_B)
for c in "CDEFGHIJ": put(ws, f"{c}{NP+1}", f"=SUM({c}5:{c}{NP})", F_B, USD)
# resumen
fila = 4; cab(ws, fila, 12, ["Resumen de la cuenta", "Valor"])
res = [("Caja inicial (USD)", 150000, F_IN, USD), ("Aporte de Tomás: bono depositado el 13-nov (USD)", f'=SUMIFS({rng("F")},{rng("C")},"Cash Correction")', F_N, USD),
       ("Valor de la cartera reportado 25-nov (USD)", VV["resumen"]["Valor reportado (USD)"], F_IN, USD), ("Caja reportada 25-nov (USD)", VV["resumen"]["Caja reportada (USD)"], F_IN, USD),
       ("Valor reportado 12-nov, antes del flujo (USD)", 148351.56, F_IN, USD),
       ("Control: G/P total = valor − caja inicial − flujo", f"=M7-M5-M6", F_N, USD), ("Diferencia con la suma de posiciones", f"=M10-H{NP+1}", F_N, USD),
       ("Rentabilidad que muestra StockTrak (incluye el flujo)", "=M7/M5-1", F_N, PCT), ("TWR 14-sep → 12-nov", "=M9/M5-1", F_N, PCT),
       ("TWR 13-nov → 25-nov", "=M7/(M9+M6)-1", F_N, PCT), ("Rentabilidad ponderada por tiempo (TWR)", "=(1+M13)*(1+M14)-1", F_B, PCT),
       ("Órdenes ejecutadas (mínimo 150)", f"=SUM({rng('G')})", F_N, INT), ("Comisiones (USD)", f"=SUM({rng('H')})", F_N, USD),
       ("Dividendos (USD)", f'=SUMIFS({rng("F")},{rng("C")},"Dividends")', F_N, USD)]
for i, (a, v, ft, fm) in enumerate(res, 5): put(ws, f"L{i}", a); put(ws, f"M{i}", v, ft, fm, FILL_KEY if i == 15 else None)
# benchmark del período
b0 = 21; cab(ws, b0, 12, ["Benchmark oficial del período", "Valor"])
bx = [("SPY: precio 14-sep / 25-nov", 762.07, 716.70), ("TLH", 95.26, 96.36), ("VCLT", 70.89, 70.60), ("DJP (cierre 14-sep, Nasdaq)", 52.84, 46.11), ("SGOV", 100.53, 100.68)]
cab(ws, b0, 15, ["Precio inicial", "Precio final", "Dividendo por cuota", "Retorno total"]); ws.column_dimensions["O"].width = 12; ws.column_dimensions["P"].width = 12; ws.column_dimensions["Q"].width = 12; ws.column_dimensions["R"].width = 12
for i, (a, p0, p1) in enumerate(bx, b0 + 1):
    tk = a.split(":")[0].split(" ")[0]
    put(ws, f"N{i}", tk); put(ws, f"O{i}", p0, F_IN, NUM); put(ws, f"P{i}", p1, F_IN, NUM)
    put(ws, f"Q{i}", f'=SUMIFS(Vivo_transacciones!$E$5:$E${NT},Vivo_transacciones!$B$5:$B${NT},N{i},Vivo_transacciones!$C$5:$C${NT},"Dividends")', fmt="0.0000")
    put(ws, f"R{i}", f"=(P{i}+Q{i})/O{i}-1", fmt=PCT)
put(ws, f"L{b0+1}", "Peso renta variable (96% × 62,4%)"); put(ws, f"M{b0+1}", "=0.96*0.6241", fmt=PCT)
put(ws, f"L{b0+2}", "Peso renta fija (96% × 31,5%)"); put(ws, f"M{b0+2}", "=0.96*0.3147", fmt=PCT)
put(ws, f"L{b0+3}", "Peso commodities (96% × 6,1%)"); put(ws, f"M{b0+3}", "=0.96*0.0611", fmt=PCT)
put(ws, f"L{b0+4}", "Peso reserva SGOV"); put(ws, f"M{b0+4}", 0.04, F_IN, PCT)
put(ws, f"L{b0+5}", "Benchmark del período (comprar y mantener)", F_B); put(ws, f"M{b0+5}", f"=M{b0+1}*R{b0+1}+M{b0+2}*(R{b0+2}+R{b0+3})/2+M{b0+3}*R{b0+4}+M{b0+4}*R{b0+5}", F_B, PCT, FILL_KEY)
put(ws, f"L{b0+6}", "Retorno activo del período (TWR − benchmark)", F_B); put(ws, f"M{b0+6}", f"=M15-M{b0+5}", F_B, PCT)
# UF
u0 = b0 + 8; cab(ws, u0, 12, ["Medido en UF (moneda funcional)", "Valor"])
uf = [("Dólar observado 14-sep (CLP)", 940.91, F_IN, NUM), ("Dólar observado 25-nov (CLP, Banco Central)", 1025.06, F_IN, NUM),
      ("UF 14-sep (CLP)", 40926.41, F_IN, NUM), ("UF 25-nov (CLP)", 41405.45, F_IN, NUM),
      ("Variación USD/UF", f"=(M{u0+2}/M{u0+1})/(M{u0+4}/M{u0+3})-1", F_N, PCT),
      ("TWR en UF", f"=(1+M15)*(1+M{u0+5})-1", F_B, PCT), ("Benchmark en UF", f"=(1+M{b0+5})*(1+M{u0+5})-1", F_N, PCT),
      ("Forward vendido USD 104.000 a CLP 963,08: valor a la fecha (USD)", f"=Supuestos!B21*(Supuestos!B23-M{u0+2})/M{u0+2}", F_N, USD),
      ("Dólar con el que la pérdida del forward iguala la reserva en SGOV (CLP)", f'=Supuestos!B21*Supuestos!B23/(Supuestos!B21-SUMIFS($G$5:$G${NP},$A$5:$A${NP},"SGOV"))', F_N, NUM)]
for i, (a, v, ft, fm) in enumerate(uf, u0 + 1): put(ws, f"L{i}", a); put(ws, f"M{i}", v, ft, fm, FILL_KEY if "TWR en UF" in a else None)
# por clase
c0 = u0 + 12; cab(ws, c0, 12, ["G/P por clase (USD)", "G/P total"])
for i, cl in enumerate(["Núcleo", "Low-Volatility (acciones)", "Momentum (acciones)", "Commodities", "Reserva (SGOV)"], c0 + 1):
    put(ws, f"L{i}", cl); put(ws, f"M{i}", f"=SUMIFS($H$5:$H${NP},$B$5:$B${NP},L{i})", fmt=USD)
put(ws, f"L{c0+7}", "Clasificación Low-Vol / Momentum de las acciones: a confirmar con el grupo (StockTrak no rotula el sleeve).", F_S)

# ===================== 13. Ejemplos de 30 observaciones =====================
ws = hoja("Ejemplos_30obs", "Ejemplos de 30 observaciones de los cálculos hechos en Python", "Requisito del caso: cuando un cálculo corre en código externo, se ilustra con 30 observaciones. Cada bloque replica en fórmulas un paso del código.", [8, 10, 12, 12, 12, 12, 12, 12, 12, 11, 11, 11, 11, 11])
# --- E1 Montecarlo ---
sec(ws, "A4", "E1 · Montecarlo (codigo/m12_montecarlo.py, función simular): 30 meses de UN escenario")
put(ws, "A5", "Cada mes se sortea un mes histórico (remuestreo con reposición), se toma su retorno, se descuenta la inflación de EE.UU., se resta la comisión fija y se suma el aporte de abril desde el año 1. Escenario histórico, sin metas en los primeros 30 meses.", F_S)
put(ws, "A6", "Órdenes por año"); put(ws, "C6", round(float(H.get("ordenes_A", 143.1)) if isinstance(H.get("ordenes_A", None), (int, float)) else 143.1, 1), F_IN, NUM)
put(ws, "D6", "Comisión mensual (USD)"); put(ws, "F6", "=C6*Supuestos!$B$8/12", fmt=USD)
cab(ws, 8, 1, ["Mes", "Mes sorteado (1-164)", "Fecha sorteada", "Retorno bruto USD", "Retorno real", "Aporte (USD)", "Comisión (USD)", "Saldo (USD)"])
rng_ = np.random.default_rng(SEMILLA); idx = rng_.integers(1, 165, 30)
put(ws, "H8", "Saldo (USD)", F_H, fill=FILL_H); put(ws, "A9", 0); put(ws, "H9", "=Supuestos!$B$7", F_LK, USD)
for t in range(1, 31):
    r = 9 + t
    put(ws, f"A{r}", t); put(ws, f"B{r}", int(idx[t - 1]), F_IN)
    put(ws, f"C{r}", f"=INDEX(BT_capital_variable!$A${R0}:$A${R1},B{r})", fmt="mmm-yyyy")
    put(ws, f"D{r}", f"=INDEX(BT_capital_variable!$C${R0}:$C${R1},B{r})", fmt=PCT)
    put(ws, f"E{r}", f"=(1+D{r})/(1+Supuestos!$B$17)^(1/12)-1", fmt=PCT)
    put(ws, f"F{r}", f"=IF(AND(MOD(A{r},12)=4,INT(A{r}/12)>=1),10000,0)", fmt=INT)
    put(ws, f"G{r}", "=$F$6", fmt=USD); put(ws, f"H{r}", f"=MAX(H{r-1}*(1+E{r})-G{r},0)+F{r}", fmt=USD)
put(ws, "A41", "En el modelo esto se repite 20.000 veces por 600 meses; la probabilidad de una meta es la fracción de escenarios cuyo saldo alcanza el pago en su fecha.", F_S)
# --- E2 Momentum ---
sec(ws, "A43", "E2 · Selección de Momentum (codigo/m12_backtest.py, momentum_banda): 30 acciones del S&P 500 al 31-ago-2026")
pxs, vo = D.precios_sp500(); memb = D.membresia(); secmap = D.sectores()
t0 = pxs.index.max(); me = pxs.resample("ME").last(); fecha_ = me.index[-1]
uni = [c for c in me.columns if c in D.universo_en(memb, t0.strftime("%Y-%m-%d"))]
r3, r6, r12 = (me.pct_change(k, fill_method=None).iloc[-1] for k in (3, 6, 12))
mm = pxs.rolling(200, min_periods=150).mean().iloc[-1]; adv = (pxs * vo).rolling(60, min_periods=40).mean().iloc[-1]
vol = pxs.pct_change(fill_method=None).rolling(252, min_periods=180).std().iloc[-1] * np.sqrt(252)
bil = D.etf_nucleo()["BIL"].resample("ME").last().pct_change(); rf = float(bil.tail(12).mean() * 12)
E2 = pd.DataFrame({"r3": r3, "r6": r6, "r12": r12, "px": me.iloc[-1], "mm": mm, "adv": adv, "vol": vol}).loc[uni].dropna()
E2["sh"] = (E2.r12 - rf) / E2.vol
ok = (E2.r3 > 0) & (E2.r6 > .05) & (E2.r12 > .10) & (E2.px > E2.mm) & (E2.adv >= 5e6) & (E2.sh >= .5)
sc = (0.5 * E2.r6.rank(pct=True) + 0.5 * E2.r12.rank(pct=True))
top = sc[ok].sort_values(ascending=False); muestra = list(top.index[:15]) + list(sc[~ok].sort_values(ascending=False).index[:15])
put(ws, "A44", f"Umbrales del IPS: r3 > 0%, r6 > 5%, r12 > 10%, precio > media de 200 días, volumen diario ≥ USD 5 millones, Sharpe 12m ≥ 0,5. Tasa libre de riesgo 12m: {rf:.2%}. El puntaje en Python se calcula sobre todo el S&P 500; aquí, para ilustrar, sobre estas 30.", F_S)
put(ws, "A45", "rf"); put(ws, "B45", rf, F_IN, PCT)
cab(ws, 46, 1, ["Acción", "Sector", "r3", "r6", "r12", "Precio", "Media 200d", "Vol. 12m", "Volumen diario (USD mill.)", "Sharpe 12m", "¿Pasa filtros?", "Puntaje", "Puesto", "¿Seleccionada?"])
for i, tk in enumerate(muestra, 47):
    e = E2.loc[tk]
    put(ws, f"A{i}", tk, F_IN); put(ws, f"B{i}", secmap.get(tk, ""), F_IN)
    for c, v, fm in [("C", e.r3, PCT1), ("D", e.r6, PCT1), ("E", e.r12, PCT1), ("F", e.px, NUM), ("G", e.mm, NUM), ("H", e.vol, PCT1), ("I", e.adv / 1e6, NUM)]:
        put(ws, f"{c}{i}", float(v), F_IN, fm)
    put(ws, f"J{i}", f"=(E{i}-$B$45)/H{i}", fmt=NUM)
    put(ws, f"K{i}", f"=AND(C{i}>0,D{i}>0.05,E{i}>0.1,F{i}>G{i},I{i}>=5,J{i}>=0.5)")
    put(ws, f"L{i}", f"=0.5*_xlfn.PERCENTRANK.INC($D$47:$D$76,D{i})+0.5*_xlfn.PERCENTRANK.INC($E$47:$E$76,E{i})", fmt="0.000")
    put(ws, f"M{i}", f'=IF(K{i},COUNTIFS($K$47:$K$76,TRUE,$L$47:$L$76,">"&L{i})+1,"")', fmt=INT)
    put(ws, f"N{i}", f'=IF(AND(K{i},M{i}<=10),"Sí","No")', F_B)
put(ws, "A78", "La regla del IPS además limita a 2 acciones por sector y mantiene una acción mientras siga en el top 25 (banda de permanencia).", F_S)
# --- E3 métricas ---
sec(ws, "A80", "E3 · Métricas de desempeño (m12_cartera.py, metricas): últimos 30 meses del backtest corregido")
cab(ws, 81, 1, ["Mes", "Fecha", "Nexum neto", "Benchmark", "Activo", "T-Bills"])
for t in range(30):
    r = 82 + t; src = R1 - 29 + t
    put(ws, f"A{r}", t + 1); put(ws, f"B{r}", f"=BT_capital_variable!A{src}", F_LK, "mmm-yyyy"); put(ws, f"C{r}", f"=BT_capital_variable!G{src}", F_LK, PCT)
    put(ws, f"D{r}", f"=BT_capital_variable!I{src}", F_LK, PCT); put(ws, f"E{r}", f"=C{r}-D{r}", fmt=PCT); put(ws, f"F{r}", f"=BT_capital_variable!O{src}", F_LK, PCT)
m3 = [("Retorno anualizado Nexum", "=PRODUCT(1+C82:C111)^(12/30)-1", PCT), ("Retorno anualizado benchmark", "=PRODUCT(1+D82:D111)^(12/30)-1", PCT),
      ("Volatilidad anual", "=_xlfn.STDEV.S(C82:C111)*SQRT(12)", PCT), ("Sharpe", "=(AVERAGE(C82:C111)-AVERAGE(F82:F111))*12/I84", NUM),
      ("Tracking error", "=_xlfn.STDEV.S(E82:E111)*SQRT(12)", PCT), ("Retorno activo (prom. × 12)", "=AVERAGE(E82:E111)*12", PCT), ("Information ratio", "=I87/I86", NUM),
      ("Beta vs benchmark", "=_xlfn.COVARIANCE.S(C82:C111,D82:D111)/_xlfn.VAR.S(D82:D111)", NUM), ("Alfa de Jensen anual (vs benchmark)", "=(AVERAGE(C82:C111)-AVERAGE(F82:F111)-I89*(AVERAGE(D82:D111)-AVERAGE(F82:F111)))*12", PCT),
      ("Treynor", "=(AVERAGE(C82:C111)-AVERAGE(F82:F111))*12/I89", NUM)]
cab(ws, 81, 8, ["Métrica (30 meses)", "Valor"]); ws.column_dimensions["H"].width = 30
for i, (a, f_, fm) in enumerate(m3, 82): put(ws, f"H{i}", a); put(ws, f"I{i}", f_, F_B, fm)

# ===================== Índice =====================
ix = wb.create_sheet("Indice", 0)
for i, w in enumerate([26, 90, 22], 1): ix.column_dimensions[L(i)].width = w
put(ix, "A1", "Nexum Financial Advisors · Modelo del informe final", F_T)
put(ix, "A2", "Grupo 11 · ESF 2026-2 · Excel de respaldo del Informe Final (Parte III). Hojas 1-19: modelo del 12-nov de Matías (intacto). Hojas nuevas: correcciones y cálculos del informe final (27-nov).", F_S)
put(ix, "A3", "Colores: azul = dato o supuesto; negro = fórmula; verde = vínculo a otra hoja; gris = resultado de Python (no recalcula); amarillo = cifra clave.", F_S)
cab(ix, 5, 1, ["Hoja", "Qué contiene", "Sección del informe"])
idx_rows = [("Leeme", "Índice y notas del modelo del 12-nov (Matías)", "Anexo"), ("Supuestos", "Todos los parámetros: capital, comisión, pesos, tipo de cambio, forward, límites de TE", "2, 3, 7"),
    ("Datos", "164 meses (ene-2013 a ago-2026): retornos brutos, órdenes, benchmarks, USD/CLP y UF", "4"),
    ("Cartera_69", "Backtest mes a mes de la cartera vigente con comisión sobre capital fijo (versión conservadora)", "4"),
    ("Cartera_60", "Ídem para la propuesta de núcleo 60%", "11"), ("Metricas", "Retorno, riesgo y TE (versión conservadora)", "4, 7"),
    ("TE_descomposicion", "Aporte de cada tramo activo al tracking error", "7"), ("Comisiones", "Peso de la comisión fija por estrategia; reglas de Momentum", "4"),
    ("Black_Litterman", "Pesos con distintas restricciones de núcleo", "3"), ("Objetivos_UF", "Plan de desembolsos y TIR (USD reales)", "2"),
    ("Montecarlo", "Probabilidad de cada meta en su moneda; AGF sin comisión y benchmark pasivo", "5"), ("MC_sensibilidad", "Sensibilidades y palancas", "5"),
    ("Cobertura", "Forward, razón de cobertura y política por meta", "3, 9"), ("Abanico", "Percentiles del patrimonio por año", "5"),
    ("Grilla_nucleo", "Núcleo 69/65/60/55%: TE, riesgo y probabilidad", "11"), ("Atribucion", "Atribución del retorno activo por tramo y período (backtest)", "4"),
    ("Alternativas", "EFA, AGG y proxy de BLV", "6"), ("Perspectivas", "Escenarios y palancas con cobertura", "11"), ("EnVivo", "Valor diario reconstruido 14-sep a 12-nov y TE en vivo", "8, 10"),
    ("BT_capital_variable", "NUEVA · Backtest base del informe final: comisión sobre el capital de cada mes; métricas con fórmulas", "4, 7"),
    ("Auditoria_comision", "NUEVA · Comparación de variantes de la comisión (backtest y Montecarlo)", "1, 4"),
    ("AGF_TAC", "NUEVA · AGF con su comisión (TAC): sensibilidad y TAC de equilibrio", "5"), ("AGF_desempleo_palancas", "NUEVA · AGF vs Nexum con desempleo de Tomás y palancas", "5"),
    ("Estres", "NUEVA · Año tipo 2022 en momentos clave y estrés inverso", "5, 12"), ("Aversion_TE", "NUEVA · Grable-Lytton, aversión A, TE óptimo y presupuesto de TE", "2, 7, 12"),
    ("Tactica", "NUEVA · Prueba de asignación táctica por tendencia", "12"), ("TIR_UF", "NUEVA · TIR requerida en UF y prima sobre la tasa UF", "2"),
    ("Moneda_UF", "NUEVA · Volatilidad y caídas de S&P 500, EFA y ACWI medidas en UF", "6"), ("CMA_comparacion", "NUEVA · Supuestos de retorno frente a J.P. Morgan y Vanguard", "5"),
    ("Vivo_transacciones", "NUEVA · Historial completo de StockTrak al 25-nov con comisión por orden", "8, 9"),
    ("Vivo_resultados", "NUEVA · G/P por posición y clase, TWR, benchmark del período, resultado en UF y forward", "8, 9, 10"),
    ("Ejemplos_30obs", "NUEVA · Ejemplos de 30 observaciones: Montecarlo, selección de Momentum y métricas", "Anexo")]
for i, (h, d, s) in enumerate(idx_rows, 6):
    c = put(ix, f"A{i}", h, F_LK); c.hyperlink = f"#'{h}'!A1"; put(ix, f"B{i}", d); put(ix, f"C{i}", s)
put(ix, f"A{6+len(idx_rows)+1}", "Código: nexum_proyecto_final/analisis_17nov/ (a_ a i_) sobre el modelo m12 de Matías; ver LEEME.md.", F_S)
wb.calculation.fullCalcOnLoad = True
wb.save(SALIDA); print(SALIDA, len(wb.sheetnames), "hojas")
