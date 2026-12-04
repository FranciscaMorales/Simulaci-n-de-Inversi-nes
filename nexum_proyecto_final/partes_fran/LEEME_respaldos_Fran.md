# Respaldos agregados por Francisca Morales (4-dic-2026)

Complementan la carpeta de Matías. Respaldan cifras del informe final que no tenían archivo de cálculo en la carpeta. Mismas convenciones: comisión de USD 10 por orden, moneda funcional UF, pesos del 16-nov, 20.000 escenarios, semilla del modelo.

| Archivo | Carpeta | Qué respalda | Sección del informe |
|---|---|---|---|
| `VP_objetivos_UF.xlsx` | `01_Excel_del_modelo/` | Valor presente de recursos y metas en UF a la tasa libre de riesgo de 2,5% (recursos UF 6.558; metas UF 11.004; cobertura 60%; faltante UF 4.446), TIR de 4,65% con la función TIR y TIR por escenario (aporte de noviembre 4,22%; palancas 3,38%). Todo con fórmulas. Complementa la hoja TIR_UF de Modelo_Nexum.xlsx, que no trae la cobertura a 2,5%. | IPS F, Anexo 3 |
| `Banda_TE_3a6.xlsx` | `01_Excel_del_modelo/` | Justificación de la banda de tracking error de 3% a 6%: aversión al riesgo desde las preguntas P2 y P8 de Grable y Lytton con utilidad CARA (A entre 9,0 y 76,9), TE óptimo de Grinold y Kahn (TE* = IR / A = 5,5% con A = 9,0), TE móvil de 12 meses del backtest (% de ventanas bajo 3% y sobre 6%), presupuesto de riesgo dentro de volatilidad 12% y caída 25%, y sensibilidad del TE ex ante al peso de Momentum. | IPS J, 2.j, 6.B |
| `mc_palancas_casa_tipo_de_cambio.csv` | `03_Datos_y_resultados/resultados/` | Palancas "casa en la herencia" con el valor de la casa convertido a USD con el tipo de cambio real del año 50 de cada escenario (con aporte y cobertura: 59,8% y 74,4%). Complementa `mc_palancas_con_y_sin_aporte.csv`, que supone que la casa cubre siempre la herencia (62,7% y 77,5%). Las demás palancas se toman de ese archivo. | 6.C (tabla y Figura 6C.1) |
| `fig_1F_vp_metas.png`, `fig_1F_tir_escenarios.png`, `fig_6A_fed.png`, `fig_6D_palancas.png` | `03_Datos_y_resultados/figuras/` | Figuras del IPS (valor presente y TIR por escenario), de la tasa proyectada por la Fed (Figura 6A.1) y de las palancas (Figura 6C.1). | IPS F, 6.A, 6.C |
| Scripts | `02_Codigo/8_Respaldos_Fran/` | `vp_objetivos_excel.py` (genera VP_objetivos_UF.xlsx), `backtest_te_series.py` y `te_banda_excel.py` (generan Banda_TE_3a6.xlsx), `palancas_casa_tipo_de_cambio.py` (genera el CSV de la casa), `graficos.py` y `grafico_palancas_v2.py` (figuras). Usan el código del modelo de 12-nov (m12_*.py). | — |

Fuente de la sección 5.1 (rentabilidad de la gestión y del cliente): Bodie, Kane y Marcus (2018), *Investments*, 11.ª ed., cap. 24, pp. 811–813.
