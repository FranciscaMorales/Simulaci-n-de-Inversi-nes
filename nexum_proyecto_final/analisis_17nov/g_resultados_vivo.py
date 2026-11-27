"""27-nov · Resultados de la inversión en StockTrak (14-sep a la fecha del export): rentabilidad, ganancias/pérdidas por
posición y por clase, comisiones, dividendos, benchmark del período y resultado en UF.
Uso: python3 g_resultados_vivo.py CARPETA_EXPORT [VALOR_12NOV=148351.56]
- El historial de StockTrak no incluye la comisión: se resta USD 10 por operación (Buy/Sell/Stop).
- El 'Cash Correction' es un flujo externo: se excluye de la rentabilidad (retorno ponderado por tiempo, TWR)."""
import os, sys, re
import numpy as np, pandas as pd
CARP = sys.argv[1]; V12 = float(sys.argv[2]) if len(sys.argv) > 2 else 148351.56
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
num = lambda s: float(str(s).replace("$", "").replace(",", "")) if str(s) not in ("nan", "") else 0.0
tx = pd.read_csv(os.path.join(CARP, "TransactionHistory.csv")); tx["fecha"] = pd.to_datetime(tx.CreateDate.str[:10], format="%m/%d/%Y")
tx["monto"] = tx.Amount.map(num); tx["qty"] = tx.Quantity.map(num); tx["px"] = tx.Price.map(num)
tx["orden"] = tx.TransactionType.str.contains("Buy|Sell", na=False); tx = tx.sort_values("fecha", kind="stable")
op = pd.read_csv(os.path.join(CARP, "OpenPosition.csv")); op["mv"] = op.MarketValue.map(num); op["last"] = op.LastPrice.map(num)
txt = open(os.path.join(CARP, "PortfolioSummary.csv")).read()
grab = lambda k: num(re.search(k + r':?,"?([\$\d,\.\-]+)"?', txt).group(1))
caja_rep, valor_rep = grab("Cash Balance"), grab("Portfolio Value")
fecha_fin = tx.fecha.max()
COM = 10.0; n_ord = int(tx.orden.sum()); flujos = tx.loc[tx.TransactionType == "Cash Correction", ["fecha", "monto"]]
caja0 = caja_rep - (tx.monto.sum() - COM * n_ord)          # caja inicial implícita
# ---------- clases ----------
NUCLEO = {"SPY": "RV núcleo (S&P 500)", "TLH": "Renta fija (TLH)", "VCLT": "Renta fija (VCLT)"}
CMD = {"USO", "CPER", "DJP", "GLD", "SLV", "DBA"}
MOM = {"BK", "DELL", "MRNA", "HPE", "VLO", "MPC", "STT", "TGT", "EXPD", "CNC", "NUE", "HUM", "AMD", "MU", "CRWD", "PSX", "SWK", "RVTY",
       "TRGP", "PANW", "APA", "CPAY", "DLTR"}                 # a confirmar con el grupo: el historial no rotula el sleeve
def clase(s):
    if s in NUCLEO: return "Núcleo"
    if s == "SGOV": return "Reserva (SGOV)"
    if s in CMD: return "Commodities"
    if s in MOM: return "Momentum (acciones)"
    return "Low-Volatility (acciones)"
# ---------- ganancias y pérdidas por posición (costo promedio) ----------
filas = []
for s, g in tx[tx.Symbol.notna()].groupby("Symbol"):
    q = costo = realizado = 0.0
    for _, r in g.iterrows():
        if r.TransactionType == "Dividends": continue
        if "Buy" in r.TransactionType: q += r.qty; costo += -r.monto
        elif "Sell" in r.TransactionType:
            pm = costo / q if q else 0.0; venta = r.monto; realizado += venta - pm * (-r.qty); costo -= pm * (-r.qty); q += r.qty
    div = g.loc[g.TransactionType == "Dividends", "monto"].sum(); ords = int(g.orden.sum())
    mv = float(op.loc[op.Symbol == s, "mv"].sum())
    filas.append({"Símbolo": s, "Clase": clase(s), "Órdenes": ords, "Cantidad final": q, "Valor de mercado": mv, "Costo restante": costo,
                  "G/P realizada": realizado, "G/P no realizada": mv - costo, "Dividendos": div, "Comisiones": -COM * ords})
P = pd.DataFrame(filas); P["G/P total"] = P[["G/P realizada", "G/P no realizada", "Dividendos", "Comisiones"]].sum(axis=1)
P = P.sort_values("G/P total")
C = P.groupby("Clase")[["Órdenes", "Valor de mercado", "G/P realizada", "G/P no realizada", "Dividendos", "Comisiones", "G/P total"]].sum()
gp_total = P["G/P total"].sum(); flujo = flujos.monto.sum()
check = valor_rep - caja0 - flujo
# ---------- rentabilidad ponderada por tiempo ----------
r1 = V12 / caja0 - 1                                   # 14-sep → 12-nov (valor reportado por StockTrak)
r2 = valor_rep / (V12 + flujo) - 1                     # 13-nov (aporte) → fecha del export
twr = (1 + r1) * (1 + r2) - 1
dias = (fecha_fin - pd.Timestamp("2026-09-14")).days
md = (valor_rep - caja0 - flujo) / (caja0 + flujo * (fecha_fin - flujos.fecha.iloc[0]).days / dias) if len(flujos) else np.nan
# ---------- benchmark oficial del período (precio de compra del 14-sep → último precio, con dividendos por cuota) ----------
p0 = {"SPY": 762.07, "TLH": 95.26, "VCLT": 70.89, "SGOV": 100.53, "DJP": 52.84}   # 14-sep: compras en StockTrak; DJP cierre Nasdaq
p1 = {s: float(op.loc[op.Symbol == s, "last"].iloc[0]) for s in p0}
dps = {s: tx.loc[(tx.Symbol == s) & (tx.TransactionType == "Dividends"), "px"].sum() for s in p0}   # dividendo por cuota del período
rb = {s: (p1[s] + dps[s]) / p0[s] - 1 for s in p0}
W = {"RV": 0.6241 * .96, "RF": 0.3147 * .96, "CMD": 0.0611 * .96, "SGOV": 0.04}
bench = W["RV"] * rb["SPY"] + W["RF"] * (0.5 * rb["TLH"] + 0.5 * rb["VCLT"]) + W["CMD"] * rb["DJP"] + W["SGOV"] * rb["SGOV"]
res = {"Fecha del export": str(fecha_fin.date()), "Caja inicial implícita (USD)": caja0, "Flujo externo (Cash Correction, USD)": flujo,
       "Valor reportado (USD)": valor_rep, "Caja reportada (USD)": caja_rep, "Rentabilidad que muestra StockTrak": valor_rep / caja0 - 1,
       "Rentabilidad ponderada por tiempo (TWR)": twr, "Rentabilidad Dietz modificado": md, "TWR 14-sep→12-nov": r1, "TWR 13-nov→export": r2,
       "Benchmark oficial del período (comprar y mantener)": bench, "Retorno activo del período": twr - bench,
       "Ganancia/pérdida total (USD)": gp_total, "Control: valor − caja inicial − flujo (USD)": check,
       "Órdenes ejecutadas": n_ord, "Comisiones (USD)": COM * n_ord, "Dividendos (USD)": tx.loc[tx.TransactionType == "Dividends", "monto"].sum(),
       **{f"Benchmark {s}": v for s, v in rb.items()}}
out = os.path.join(BASE, "resultados"); os.makedirs(out, exist_ok=True)
pd.to_pickle({"resumen": res, "posiciones": P, "clases": C}, os.path.join(out, "resultados_vivo.pkl"))
P.to_csv(os.path.join(out, "gp_por_posicion.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 100)
for k, v in res.items(): print(f"{k}: {v:,.4f}" if isinstance(v, float) else f"{k}: {v}")
print(C.round(2).to_string()); print(P.round(2).to_string(index=False))
