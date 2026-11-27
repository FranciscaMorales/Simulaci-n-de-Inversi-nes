# Análisis 17-nov (dudas de la defensa)

Corren sobre el modelo 12-nov de Matías (carpeta `codigo/` de *Modelo_12_Noviembre_Defensa*, con sus `datos/`), sin modificarlo.
Antes, generar `resultados/backtests_brutos.pkl` con `python3 m12_backtest.py` (~12 min).

| Script | Qué calcula |
|---|---|
| `a_tir_uf_y_moneda.py` | TIR requerida en UF; volatilidad y caídas de S&P 500, EFA y ACWI medidas en UF |
| `b_aversion_grable.py` | Cotas de la aversión al riesgo A a partir de las apuestas del cuestionario de Grable y Lytton |
| `c_defensa_calculos.py` | AGF con TAC; presupuesto de TE y TE óptimo; estrés 2022 y estrés inverso; táctica simple |
| `d_tactica_variantes.py` | Tres reglas de asignación táctica por tendencia de 10 meses |
| `informe_grupo.py` | Genera `entregables/Dudas_y_calculos_defensa_17nov.pdf` |

Uso: `python3 <script>.py RUTA/A/codigo_m12` (excepto b e informe_grupo, que no necesitan argumentos).

## Informe final (26-27 nov)

| Script | Qué calcula |
|---|---|
| `e_agf_desempleo_palancas.py` | AGF vs Nexum con desempleo de Tomás y palancas, con y sin TAC |
| `f_auditoria_comision.py` | Auditoría de la comisión: capital fijo vs capital de cada mes; Momentum 10 vs 7; broker real |
| `g_resultados_vivo.py` | Resultados en StockTrak: TWR (excluye el Cash Correction de USD 30.000), G/P por posición y clase, benchmark del período |
| `h_base_corregida.py` | Métricas base del informe (comisión sobre el capital de cada mes) y sensibilidad de la AGF a su TAC |
| `i_excel_final.py` | `entregables/Modelo_Nexum_Final.xlsx`: modelo de Matías + 14 hojas nuevas (índice, correcciones, vivo, ejemplos de 30 obs.) |

Decisiones del grupo (27-nov): backtest con comisión sobre el capital de cada mes; Momentum 10 acciones como base (IPS), 7 acciones documentado como cambio operado desde el 6-oct; AGF comparada con su TAC.
