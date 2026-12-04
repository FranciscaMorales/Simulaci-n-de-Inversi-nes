"""Genera Partes_Fran_IPS_y_Perspectivas.docx (texto listo para pegar + figuras + notas de revisión)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

NAVY = RGBColor(0x19, 0x3C, 0x50); GRAY = RGBColor(0x5F, 0x6B, 0x73); RED = RGBColor(0xA4, 0x4F, 0x47)
d = Document()
st = d.styles["Normal"]; st.font.name = "Cambria"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
for s in d.sections: s.left_margin = s.right_margin = Cm(2.5)

def h(t, lvl=1):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.color.rgb = NAVY
    r.font.size = Pt({0: 18, 1: 15, 2: 12.5, 3: 11.5}[lvl]); p.paragraph_format.space_before = Pt(14 if lvl < 2 else 10)
    return p

def par(t, italic=False, color=None, size=None, align=None):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if align is None else align
    # **negrita** simple
    parts = t.split("**")
    for i, seg in enumerate(parts):
        r = p.add_run(seg); r.bold = i % 2 == 1; r.italic = italic
        if color: r.font.color.rgb = color
        if size: r.font.size = Pt(size)
    return p

import re as _re
def rich(p, t, italic=False, size=None, font=None):
    for tok in _re.split(r"(_\{[^}]*\}|\^\{[^}]*\})", t):
        if not tok: continue
        if tok.startswith("_{"): r = p.add_run(tok[2:-1]); r.font.subscript = True
        elif tok.startswith("^{"): r = p.add_run(tok[2:-1]); r.font.superscript = True
        else: r = p.add_run(tok)
        r.italic = italic
        if size: r.font.size = Pt(size)
        if font: r.font.name = font

def formula(t):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rich(p, t, italic=True, size=12, font="Cambria Math")
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(8)

def donde(items):
    par("Donde,")
    for a, b in items:
        p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(1.2); p.paragraph_format.space_after = Pt(1)
        rich(p, a, italic=True); p.add_run(": " + b)

def fig(path, cap, src):
    d.add_picture(path, width=Cm(16)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = par(cap, italic=True, size=10); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    par(src, color=GRAY, size=9, align=WD_ALIGN_PARAGRAPH.LEFT)

def nota(t):
    par(t, italic=True, color=RED, size=10)

def tabla(head, rows, widths=None):
    t = d.add_table(rows=1, cols=len(head)); t.style = "Light Grid Accent 1"
    for i, x in enumerate(head):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(x); r.bold = True; r.font.size = Pt(9.5)
    for row in rows:
        cs = t.add_row().cells
        for i, x in enumerate(row):
            cs[i].text = ""; r = cs[i].paragraphs[0].add_run(x); r.font.size = Pt(9.5)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    d.add_paragraph()

# =====================================================================
p = d.add_paragraph(); r = p.add_run("Nexum · Partes de Fran: IPS (A, F, G, J) y Perspectivas futuras (A, B, C, D)"); r.bold = True; r.font.size = Pt(17); r.font.color.rgb = NAVY
par("Texto listo para pegar, en tercera persona y en párrafos. Las figuras están también como archivos PNG en la misma carpeta, y el cálculo de la TIR está en VP_objetivos_UF.xlsx (todo con fórmulas). Las notas en rojo son solo para ti y no van en el informe. Al final hay un anexo con el mapeo que pediste (6.B ↔ sección 5 y 6.C ↔ sección 4) y una lista de cosas para revisar.", color=GRAY, size=10)

# =====================================================================
h("1. Investment Policy Statement", 1)
h("A. Resumen de la Declaración de Política de Inversión", 2)
par("El Investment Policy Statement (de ahora en adelante, “IPS”) es el marco y la guía que orienta la administración y gestión de las inversiones de la familia Allende-Cunich. En él se establecen las reglas que Nexum debe seguir antes, durante y después de invertir, de modo que cada decisión pueda justificarse frente a los objetivos, el horizonte y la tolerancia al riesgo de los clientes. A continuación, se resume lo que contiene cada uno de sus apartados.")
par("En primer lugar, se describe a los clientes (B) y se determina su perfil de inversión (C) mediante el cuestionario de Grable y Lytton (1999). Con un puntaje de 30 puntos dentro de un rango de 13 a 47, y considerando sus antecedentes, se establece un perfil moderado, pero con admisión de riesgo. Luego se plantean los tres objetivos de inversión y sus horizontes (D): (i) la Educación de Vicente y Emilia, por UF 3.183 entre los años 14 y 20, que es la prioridad y debe cumplirse bajo cualquier escenario; (ii) la casa en Villarrica, a la que la cartera aporta UF 10.500 en el año 25 y a la que se suman UF 15.000 de la venta de la casa de Santiago; y (iii) la herencia de USD 500.000 reales en el año 50, que es la meta de menor prioridad y la primera en ajustarse. A ellos se suman las restricciones de liquidez, legales y normativas que rigen la gestión (E), entre ellas una reserva de 4% del capital en un fondo de alta liquidez y la comisión de USD 10 por orden de la plataforma.")
par("A partir de lo anterior, se calcula el retorno requerido (F). Al traer a valor presente las metas a una tasa real libre de riesgo de 2,5%, los recursos de la familia solo alcanzan para cubrir el 60% de ellas, por lo que es necesario tomar riesgo. La rentabilidad mínima que financia las tres metas, es decir, la TIR del flujo de caja de la familia, es de 4,65% real anual en UF, considerando USD 144.000 invertidos y 19 aportes de USD 10.000; con el aporte extraordinario de USD 30.000 de noviembre, esta baja a 4,22%.")
par("Asimismo, se definen las métricas con que se mide la cartera (G), agrupadas en retorno, riesgo y eficiencia; la asignación estratégica orientada al cumplimiento de metas bajo un enfoque Core-Satellite (H); y las reglas de selección, seguimiento y rebalanceo de los instrumentos (I), con un rango de 60% a 65% en renta variable, una volatilidad anual de 10% a 12% y una caída máxima de 25%, ambas medidas en UF, que es la moneda funcional de la familia.")
par("Por último, se detallan los cambios realizados al IPS durante el período de inversión y su justificación (J). La asignación inicial fue de 69,4% en el núcleo pasivo y 30,6% en los satélites activos y, desde el 16 de noviembre, de 64% y 36%, respectivamente (sin considerar el 4% de la reserva). Además, se incorporaron nuevas métricas, los límites de riesgo pasaron a medirse en UF, se adoptó un benchmark por clase de activo y el tracking error pasó de un objetivo de 3% a una banda de 3% a 7%.")

# ---------------------------------------------------------------------
h("F. Riesgo y retorno esperado", 2)
par("El riesgo, para fines de este informe, no fue entendido solo como la variabilidad de los retornos, sino como la posibilidad de que una pérdida patrimonial afecte la capacidad del portafolio para financiar oportunamente los compromisos financieros de la familia.")
par("A partir de ello, se diferencian dos retornos. Por una parte, el **Retorno Requerido** es la rentabilidad real anual mínima que la cartera necesita para financiar los objetivos del cliente (Educación, Villarrica y herencia), considerando el capital invertido y los aportes de USD 10.000 anuales. Dada la diversidad de monedas (CLP, UF y USD), este se calcula sobre el valor presente de cada objetivo expresado en UF de hoy, ajustado por el horizonte de cada uno. Por otra parte, el **Retorno Esperado** es la rentabilidad que se proyecta obtener con la asignación estratégica vigente, a partir de los retornos esperados de cada activo y las ponderaciones resultantes de Black-Litterman (sección 3.2). La cartera es idónea para el cliente en la medida en que el segundo se acerque al primero sin salir de los límites de riesgo de su perfil.")
par("**Paso 1: ¿se pueden cumplir las metas sin tomar riesgo?** Para responderlo, se calculó el valor presente de todos los flujos de la familia, expresados en UF, a una tasa real libre de riesgo de 2,5% (rendimiento del Tesoro a 10 años menos la inflación esperada). Las cifras en dólares se convirtieron con el dólar observado (CLP 911,77) y la UF (CLP 40.846) del 11 de agosto de 2026. Los recursos corresponden al capital invertido de USD 144.000 (USD 150.000 menos el 4% de la reserva de liquidez) y a los 19 aportes anuales, que se valorizan como una anualidad:")
formula("VP recursos = C_{0} + A · [1 − (1 + r)^{−n}] / r")
donde([("C_{0}", "capital invertido, USD 144.000 (UF 3.214)"), ("A", "aporte anual, USD 10.000 (UF 223,2)"), ("r", "tasa real libre de riesgo, 2,5%"), ("n", "número de aportes, 19")])
par("Las metas, en cambio, se descuentan una a una según el año en que se pagan:")
formula("VP metas = Σ M_{t} / (1 + r)^{t}")
donde([("M_{t}", "pago de las metas en el año t: UF 318,3 por hijo al año entre los años 14 y 18 (Vicente) y entre los años 16 y 20 (Emilia); UF 10.500 en el año 25 (Villarrica); y USD 500.000 en el año 50 (herencia, equivalentes a UF 11.161)"),
       ("t", "año en que se realiza cada pago")])
par("Con estos datos, el valor presente de los recursos es de UF 6.558, mientras que el de las metas suma UF 11.004: Educación UF 2.094, Villarrica UF 5.664 y herencia UF 3.247 (Figura 1F.1). Es decir, invirtiendo sin riesgo, la familia solo cubriría el 60% de sus objetivos y le faltarían UF 4.446, por lo que es necesario tomar riesgo.")
fig("fig_1F_vp_metas.png", "Figura 1F.1. A la tasa libre de riesgo, los recursos de la familia cubren solo el 60% del valor presente de sus metas.", "Fuente: elaboración propia, VP_objetivos_UF.xlsx, hoja Resumen.")
par("**Paso 2: la TIR o retorno requerido.** Luego se busca la tasa que hace que los recursos alcancen exactamente para las metas, es decir, la tasa interna de retorno (TIR) del flujo de caja de la familia, aquella que hace que su valor presente neto sea cero:")
formula("Σ_{t=0}^{50} F_{t} / (1 + TIR)^{t} = 0")
donde([("F_{t}", "flujo neto del año t en UF: el capital invertido en t = 0 y los aportes entre los años 1 y 19 (con signo positivo), menos los pagos de Educación, Villarrica y herencia (con signo negativo)"),
       ("TIR", "rentabilidad real anual requerida, en UF")])
par("El resultado es una TIR real de **4,65% anual en UF**. A esa tasa, el valor presente de las metas (UF 5.990, igual al de los recursos) se reparte en 56% para Villarrica, 25% para Educación y 19% para la herencia. Esto confirma que Villarrica es la meta que más pesa y que la herencia, por estar a 50 años, es la que tiene más espacio para ajustarse. El detalle año por año se encuentra en el Excel adjunto (VP_objetivos_UF.xlsx), donde todas las cifras son fórmulas y la TIR se calcula con la función TIR (IRR).")
par("**Paso 3: retorno requerido frente al esperado.** Con los supuestos prudentes de la sección 3, el retorno real esperado de la cartera es de 4,33% con los pesos iniciales y de 4,43% con los del 16 de noviembre, es decir, levemente bajo el 4,65% requerido. Por lo tanto, la cartera por sí sola no asegura las tres metas, y los aportes, el control de costos y las palancas de la sección 6.D son parte del plan y no un complemento.")
par("**Paso 4: sensibilidad.** La TIR depende sobre todo de los aportes (Figura 1F.2). Si Tomás dejara de aportar después de 14 años, el retorno requerido subiría a 5,03%, y sin ningún aporte llegaría a 7,15%, fuera del alcance de un perfil moderado. En sentido contrario, el aporte extraordinario de USD 30.000 del 13 de noviembre (USD 172.800 invertidos en total) lo baja a 4,22%, un aporte anual de USD 15.000 lo baja a 3,72%, y con una herencia de USD 250.000 y una Villarrica 25% menor llega a 3,38%. El cálculo supone, además, un dólar estable en términos reales frente a la UF: si el dólar se apreciara 1% real al año, la TIR subiría a 4,96%, y si se depreciara 1%, bajaría a 4,47%, razón por la cual se incorpora la cobertura cambiaria de la sección 2.g.")
fig("fig_1F_tir_escenarios.png", "Figura 1F.2. Los aportes son la variable que más mueve el retorno requerido; las palancas lo dejan bajo el retorno esperado de la cartera.", "Fuente: elaboración propia, VP_objetivos_UF.xlsx, hoja Escenarios_TIR. Retorno esperado: sección 3.5.")
nota("Nota para ti: reemplaza la fórmula de tu borrador (usaba C0 = USD 150.000; lo correcto es USD 144.000, porque el 4% de reserva no financia metas). Con 150.000 la TIR sería 4,56%, no 4,65%.")

# ---------------------------------------------------------------------
h("G. Métricas (párrafos para agregar al final de lo que ya está escrito)", 2)
par("Ahora bien, no todas estas métricas cumplen la misma función, por lo que Nexum las distingue según el momento y el propósito con que se utilizan. Por una parte, están las **métricas propias de la estrategia de inversión propuesta**, que se calculan antes de invertir (ex ante), con datos históricos y simulaciones, para diseñar y validar la cartera: (i) el retorno requerido (TIR) y el retorno esperado; (ii) el CAGR bruto y neto de comisiones del backtest; (iii) el ratio de Sharpe; (iv) la volatilidad y la caída máxima medidas en UF, que se comparan con los límites del perfil (10% a 12% y 25%); (v) el tracking error histórico y móvil de 12 meses del backtest; y (vi) la probabilidad de cumplir cada meta en la simulación de Montecarlo. Estas métricas responden a la pregunta de si la estrategia es adecuada para la familia.")
par("Por otra parte, están las **métricas propias de la gestión de la cartera**, que se calculan durante y después del período de inversión (ex post), con las posiciones reales de StockTrak, para controlar la ejecución y evaluar el desempeño: (i) el TWR y su complemento, el retorno ponderado por capital (MWR); (ii) el retorno activo frente al benchmark; (iii) la volatilidad y la caída máxima observadas; (iv) el tracking error realizado y el tracking error ex ante semanal, junto con la volatilidad ex ante; (v) el VaR y el Expected Shortfall semanales; (vi) el information ratio; y (vii) la atribución de Brinson-Fachler y la conciliación de ganancias, pérdidas y comisiones por posición. Estas métricas responden a la pregunta de si la cartera se gestionó según lo planificado y si superó a su referencia.")
par("Algunas métricas, como el tracking error y la volatilidad, aparecen en ambos grupos, pero con un uso distinto: en la estrategia sirven para elegir y validar los pesos, mientras que en la gestión sirven para verificar que se respeten los límites del IPS.")

# ---------------------------------------------------------------------
h("J. Cambios realizados al IPS y su justificación", 2)
par("El IPS se aprobó antes de invertir y se mantiene como fue escrito; los cambios posteriores se informan en este apartado con su fecha y su motivo. Los cambios a las reglas de cada estrategia (Momentum, Low-Volatility y commodities) se detallan en la sección 2.j, por lo que aquí se presentan solo aquellos que modificaron el marco del IPS: (i) las métricas, (ii) la moneda en que se miden los límites, (iii) el benchmark y (iv) el tracking error.")
par("**(i) Métricas.** Al plantear el IPS se definieron cinco métricas: el ratio de Sharpe, la volatilidad anualizada, el Value at Risk, el Expected Shortfall y el tracking error. Durante la ejecución, Nexum incorporó otras, pues las originales medían el riesgo, pero no permitían responder tres preguntas relevantes para el cliente. La primera es cuánto rindió realmente la gestión: para ello se agregaron el CAGR neto de comisiones, ya que con un costo de USD 10 por orden el número de transacciones es una decisión de rentabilidad; el TWR, para que el aporte de USD 30.000 no se contara como ganancia (complementado con el MWR en la sección 5.1); y el retorno activo frente al benchmark. La segunda es si el riesgo se controlaba antes de operar y no solo después: para ello se agregaron la volatilidad ex ante, el tracking error ex ante semanal con la contribución de cada estrategia y la caída máxima. La tercera es si la gestión activa agregaba valor y de dónde venía la diferencia: para ello se agregaron el information ratio y la atribución de Brinson-Fachler. Además, el VaR y el Expected Shortfall pasaron a calcularse en forma semanal (5 días), con las posiciones de cada viernes, y el ratio de Sharpe se mantuvo para el backtest, pero no se reporta en vivo, porque no se incorporó una serie diaria de tasa libre de riesgo.")
par("**(ii) Moneda de medición.** El IPS definió límites de volatilidad y de caída máxima, pero estos se medían en dólares, mientras que las metas de la familia están en UF. A raíz de la predefensa del 23 de octubre, desde la revisión del 12 de noviembre la volatilidad (10% a 12%) y la caída máxima (25%) se miden en UF, la moneda funcional, y el modelo incorpora la comisión real de USD 10 por orden. Este cambio no buscó mejorar los resultados: medida en UF, la caída máxima del backtest supera el 25% en el episodio de 2022-2023, y así se informa.")
par("**(iii) Benchmark.** El 16 de octubre, con la inversión ya iniciada, se adoptó como oficial el benchmark por clase de activo (62,4% S&P 500, 31,5% en renta fija de largo plazo mediante TLH y VCLT, y 6,1% en commodities mediante DJP, más 4% en SGOV) en reemplazo de la referencia por componente. Se adoptó porque permite medir si la selección dentro de cada clase de activo agrega valor, aun cuando el cambio no favoreció a la cartera. Nexum reconoce que un benchmark debe fijarse antes de invertir.")
par("**(iv) Tracking error.** El IPS original fijó un tracking error objetivo de 3% (con un máximo de 4%), a partir de un presupuesto de riesgo activo: un alfa objetivo de 1,5% dividido por un information ratio objetivo de 0,5. Sin embargo, ese nivel resultó bajo para clientes que buscaban una gestión activa: en el backtest, la política tenía un tracking error de 2,68% y estuvo bajo el piso de 3% en el 71% de las ventanas de 12 meses, es decir, la cartera era casi pasiva. Por ello, el 12 de noviembre se propuso reemplazar el objetivo fijo por una banda, que se aplicó el 16 de noviembre junto con los nuevos pesos (64% en el núcleo y 36% en los satélites, manteniendo la renta variable dentro del rango de 60% a 65%), estableciéndose finalmente una **banda de tracking error de 3% a 7%**.")
par("El techo de 7% se justifica por dos razones: (i) con los pesos del 16 de noviembre y la revisión mensual que se operó, el tracking error móvil máximo del backtest fue de 6,76%, por lo que un techo menor se habría superado por diseño; y (ii) según Grinold y Kahn, el tracking error óptimo es igual al information ratio dividido por la aversión al riesgo (TE* = IR / A); con un IR de 0,5, este se ubica en 6,5% con la aversión implícita en la cartera (A = 7,7) y en 5,6% con el mínimo que se desprende de las preguntas de apuestas del cuestionario de Grable y Lytton (A = 9), ambos dentro de la banda. Aun así, al cierre del 27 de noviembre el tracking error ex ante (6,64%) quedó cerca del techo, y el realizado en las últimas ocho observaciones fue de 9,13%, por lo que se propone reducir temporalmente la ponderación de Momentum (sección 6.B).")
nota("Nota para ti: el argumento de Grinold y Kahn depende de qué aversión usen. Si el grupo no presenta el cálculo de A en la sección C, deja solo la razón (i). Ojo también con la sección I de tu borrador: dice “TE objetivo de 3%, sin máximo definido”, pero aquí (y en el informe de Matías) el máximo original era 4%. Hay que dejar uno solo.")

# =====================================================================
h("6. Perspectivas futuras", 1)
h("A. Contexto económico global (figura para agregar)", 2)
par("Sugerencia: insertar esta figura después del segundo párrafo de 6.A (proyecciones de la Fed), con esta frase de entrada:", color=GRAY, size=10)
par("La Figura 6A.1 resume la trayectoria que proyecta el comité: la tasa se mantiene alta durante 2026 y 2027 y luego baja de forma gradual hasta 3,2% en el largo plazo.")
fig("fig_6A_fed.png", "Figura 6A.1. La Fed proyecta mantener tasas altas uno a dos años más y luego bajarlas gradualmente.", "Fuente: Federal Reserve, Summary of Economic Projections, 16 de septiembre de 2026.")

# ---------------------------------------------------------------------
h("B. Ajustes estratégicos", 2)
par("Los ajustes que Nexum propone para los próximos años nacen de lo observado durante el período de inversión (sección 5) y apuntan a un mismo objetivo: restablecer el cumplimiento del IPS antes de buscar mayor rentabilidad, sin tomar riesgos excesivos con el fin de recuperar pérdidas rápidamente. Se agrupan en cuatro frentes.")
par("**(i) Riesgo activo y gestión con plazo.** Al cierre, Momentum explicaba la mayor parte del tracking error ex ante de 6,64%, por lo que se propone reducirlo temporalmente de 17,8% a 12% de lo invertido, con lo que el tracking error ex ante bajaría a 4,78%, con ocho órdenes y un costo de USD 80 (sección 5.4). El costo simulado de esta corrección es acotado, pues el retorno neto del backtest baja de 10,06% a 9,99% y la probabilidad de cumplir las tres metas, de 40,8% a 38,7%. Además, el tracking error ex ante y el VaR se calcularán cada semana y antes de cada rebalanceo, y no después de operar, como ocurrió durante el período; si la cartera objetivo supera los límites, la propuesta se ajusta antes de enviar las órdenes (secciones 5.4 y 5.5). Una vez restablecido el cumplimiento, los pesos del 16 de noviembre (64% en el núcleo y 36% en los satélites) se mantendrían durante 12 meses y se evaluarían con criterios fijados de antemano: (i) un retorno activo neto no negativo frente al benchmark y frente a la cartera pasiva por clase, (ii) un tracking error dentro de la banda de 3% a 7% y (iii) un costo en órdenes acotado. Si no se cumplen, la cartera pasaría gradualmente a la pasiva por clase, que en la simulación tiene una probabilidad de cumplir las metas equivalente con muchas menos órdenes.")
par("**(ii) Costos y selección.** Las 155 órdenes del período costaron USD 1.550, y Momentum en acciones concentró 79 de ellas (sección 5.3), mientras que la selección de instrumentos explicó la mayor parte del rezago frente al benchmark (−0,70 pp), sobre todo en commodities (sección 5.2). Por ello, cada operación deberá tener una finalidad identificable y un beneficio esperado que justifique su comisión; se evaluará pasar la revisión de Momentum de mensual a trimestral, y en commodities se mantendrá DJP como posición por defecto, entrando a un ETF específico solo cuando su regla de tendencia lo confirme. Ante las caídas se mantendrá el criterio aplicado en noviembre: no promediar a la baja y tratar una caída de 15% como una alerta de revisión, no como una orden automática de venta (sección 5.4).")
par("**(iii) Cobertura y moneda funcional.** Al cierre, la compensación hipotética del forward (USD 7.498) superaba levemente los recursos líquidos (USD 7.488), por lo que se propone una reserva de dos niveles: SGOV y caja deben cubrir la compensación calculada con el dólar del día, y se identifican de antemano los bonos que se venderían ante un escenario cambiario adverso (sección 5.4). Como el efecto del forward no pudo valorizarse al cierre por falta de una cotización de mercado (sección 5.1), se solicitará una cotización cada mes para informar el resultado de la cartera cubierta en UF, y se incorporará una serie de tasa libre de riesgo para reportar el ratio de Sharpe en vivo (sección 5.5). El forward se renovará en septiembre de 2027 comparando cotizaciones de distintos bancos, ya que con el dólar sobre CLP 1.000 se fija un valor alto en UF para las metas. Dado que el forward no cubre la inflación chilena, en 2037 se contrataría el swap UF/USD para los pagos de Educación (sección 2.g).")
par("**(iv) Renta fija y diversificación.** Con las tasas largas de EE.UU. sobre 5%, se mantendrá la duración larga del núcleo, pero desde 2037, tres años antes del primer pago, se comenzará a acortar la de los recursos destinados a Educación, para que su valor no dependa del nivel de tasas cuando se acerquen los pagos. En renta variable, y de acuerdo con el contexto descrito en el punto A, se evaluará en la revisión anual incorporar de forma gradual entre 5% y 10% de acciones de países desarrollados fuera de EE.UU., lo que requiere modificar el IPS y medir ese tramo contra una referencia global. Los mercados emergentes quedarían para una etapa posterior y con un peso menor, ya que tienden a caer junto con el peso chileno y la economía local, que es donde la familia ya concentra su riesgo por su empleo, su vivienda y sus metas en UF.")
nota("Nota para ti: cambié 2036 por 2037 para que calce con la sección 2.g (swap en 2037, tres años antes del primer pago). En tu borrador dice “(64/38)”: es 64/36.")

# ---------------------------------------------------------------------
h("C. Capacidad de adaptación y revisión de la estrategia", 2)
par("La estrategia de Nexum fue diseñada para ajustarse a los cambios del mercado y de la situación de los clientes sin perder su disciplina, y esa capacidad se puso a prueba durante las once semanas de inversión (sección 4). De las 155 órdenes, 61 respondieron a las reglas establecidas, 31 a rebalanceos, 43 a la implementación (el armado inicial y el cambio del 16 de noviembre) y 20 fueron decisiones discrecionales, concentradas principalmente en las primeras semanas (sección 4.d). Es decir, la cartera evolucionó desde una gestión con varias decisiones caso a caso hacia una gestión cada vez más regida por reglas.")
par("Cada ajuste respondió a un problema concreto observado en el mercado y quedó registrado con su fecha y su motivo (sección 4.c): (i) el 22 de septiembre se compró cobre (CPER) para no depender solo del petróleo, y el 2 de octubre se vendieron VLO, MPC y USO, que en conjunto concentraban cerca de 5% de la cartera en un mismo riesgo; (ii) el 30 de septiembre, con el Tesoro a 10 años sobre 5%, se fijó un tope conjunto de 30% para utilities y REIT dentro de Low-Volatility, para que el satélite defensivo no duplicara la apuesta de tasas del núcleo; (iii) el 6 de octubre, al constatar que las comisiones absorbían parte del retorno, Momentum se redujo de 10 a 7 acciones, con un máximo de dos por sector y una regla de ejecución que evita comprar en días de alta volatilidad; (iv) entre el 8 y el 16 de octubre los commodities se concentraron en DJP, el 16 de octubre se adoptó el benchmark por clase de activo y el 30 de octubre se pasó a una regla de tendencia por ETF; y (v) el aporte de USD 30.000 del 13 de noviembre permitió aplicar los nuevos pesos del 16 de noviembre comprando, en vez de vender posiciones.")
par("Las reglas fijadas de antemano también se aplicaron cuando no favorecían. USO se recompró a comienzos de noviembre, al volver a cumplir la regla de tendencia, y se vendió el 16 de noviembre, cuando su volatilidad a 12 meses (50,9%) superó el máximo de 50%; asimismo, las acciones de Momentum que dejaron de cumplir los filtros se vendieron aunque tuvieran pérdidas (sección 4.c, semanas 8 a 11). Cuando hubo excepciones, como la compra de CPAY y de una tercera tecnológica (MU) en octubre o la de RVTY en noviembre, estas se documentaron con su fundamento y con el compromiso de volver a la regla en el rebalanceo siguiente.")
par("El mismo seguimiento permitió al equipo reconocer sus errores: (i) el stop-loss utilizado en septiembre resultó demasiado ajustado y se descartó (sección 4.d); (ii) un integrante compró PSX cuando ya se había retirado del plan, lo que quedó registrado como orden discrecional; (iii) las ventas de la última semana se hicieron con precios diarios en una semana muy volátil, al punto de que PANW entró y salió en la misma semana; y (iv) al cierre, Momentum explicaba 4,70 de los 6,64 puntos del tracking error ex ante (sección 4.a), cerca del techo de la banda, mientras que el tracking error realizado en las últimas ocho observaciones llegó a 9,13%. A esto se sumó que la compensación del forward llegó a superar la reserva en SGOV que la respaldaba. En cada caso se propuso una corrección explícita (punto B): reducir Momentum a 12%, calcular el riesgo antes de cada rebalanceo, ejecutar las órdenes a partir de un plan único del equipo y aplicar la reserva de dos niveles.")
par("Hacia adelante, la revisión de la estrategia se formaliza en tres niveles: (i) **control continuo**, en que cada semana se calculan el tracking error ex ante y el VaR de la cartera, y las bandas de rebalanceo (±5 puntos en el núcleo y ±2 en los satélites) se controlan en forma permanente; (ii) **revisión anual**, en que, al renovar el forward, se evalúan los pesos, el benchmark, la regla de cada satélite y las palancas con los resultados reales; y (iii) **gatillos de revisión del IPS**, que obligan a revisarlo de inmediato si Tomás pierde el empleo, si la familia cambia sus metas (por ejemplo, con un tercer hijo), si la probabilidad de cumplir la Educación cae bajo 90%, si la caída medida en UF supera el 25% o si cambia la regulación aplicable. De esta forma, la estrategia puede adaptarse a cambios en las tasas, en el dólar o en la situación de la familia sin perder lo esencial: la Educación siempre primero, decisiones basadas en reglas fijadas antes de cualquier crisis y cada cambio justificado y registrado.")
nota("Nota para ti: tu borrador decía “superó la banda de 3% a 6%”. Con la banda final de 3% a 7%, el TE ex ante de 6,64% queda dentro, pero cerca del techo; lo que sí la superó fue el TE realizado de las últimas 8 observaciones (9,13%). Lo redacté así.")

# ---------------------------------------------------------------------
h("D. Palancas y/o sugerencias (figura y párrafo para agregar)", 2)
par("Sugerencia: insertar después de “…la probabilidad de cumplir las tres metas parte en 40,8%”, antes de tu lista numerada:", color=GRAY, size=10)
par("La Figura 6D.1 muestra cuánto mueve cada palanca la probabilidad de cumplir las tres metas a la vez. Las palancas que reducen o postergan Villarrica tienen más efecto que las que reducen la herencia, porque Villarrica es la meta que más pesa en valor presente; sin embargo, la palanca más potente es aportar más, ya que cada dólar adicional rinde durante décadas.")
fig("fig_6D_palancas.png", "Figura 6D.1. Aportar más es la palanca más potente; reducir solo la herencia mueve poco la probabilidad.", "Fuente: modelo Excel, hoja MC_palancas. Pesos del 16 de noviembre, con el aporte de noviembre y la cobertura a su costo real; 20.000 escenarios.")
par("Sugerencia: agregar al final de 6.D, para que calce con la sección 2.i:", color=GRAY, size=10)
par("Por último, en la sección 2.i se presenta una alternativa que no reduce ninguna meta: considerar la propiedad de Villarrica como parte de la herencia, ya que su valor supera con creces el monto previsto para ella. Combinada con una Villarrica más económica, la probabilidad de cumplir las metas llega a 69,9% (sin el aporte de noviembre). Esta opción debe validarse con la familia, porque supone que la herencia puede dejarse en un inmueble y no en activos financieros.")
nota("Nota para ti: la imagen que me mandaste tenía cifras (46,5%, 57,6%, 74,8%, 87,0%) que no coinciden con ninguna del informe, por eso el gráfico usa las del modelo final (las mismas de tu lista). Los escenarios “con la casa” no están calculados con el aporte de noviembre; si los quieren en el gráfico, hay que correr el modelo.")

# =====================================================================
d.add_page_break()
h("Anexo para ti (no va en el informe)", 1)
h("1. De dónde sale cada ajuste de 6.B (sección 5)", 2)
tabla(["Ajuste en 6.B", "Origen"], [
    ("Reducir Momentum a 12% (TE 6,64% → 4,78%; 8 órdenes, USD 80; backtest 10,06% → 9,99%; probabilidad 40,8% → 38,7%)", "5.4 · Medidas propuestas después del cierre"),
    ("Control previo y posterior a cada rebalanceo; ajustar la propuesta si excede el límite", "5.4 · último párrafo de medidas propuestas"),
    ("TE ex ante y VaR calculados cada semana (se calcularon después de operar)", "5.5 · Riesgo relativo y Riesgo de cola"),
    ("Condicionar la gestión activa a criterios de riesgo, desempeño neto y costos; no tomar riesgos para recuperar pérdidas", "5.5 · párrafo final"),
    ("Criterios concretos de los 12 meses y paso gradual a la pasiva por clase", "Tu texto + informe de Matías (v7); la pasiva por clase está en 2.h"),
    ("Cada operación con finalidad identificable; menos rotación (155 órdenes, USD 1.550; Momentum 79)", "5.3 · Conciliación y costo de ejecución"),
    ("Revisar la selección; DJP como posición por defecto en commodities", "5.2 · Atribución (selección −0,70 pp; commodities −0,61 pp)"),
    ("Revisión trimestral de Momentum (evaluar)", "Informe de Matías (v7); no está en la sección 5"),
    ("No promediar a la baja; caída de 15% como alerta", "5.4 · Medidas efectivamente ejecutadas"),
    ("Reserva de dos niveles para el forward (USD 7.498 vs USD 7.488)", "5.4 · último bloque"),
    ("Cotización mensual del forward y resultado de la cartera cubierta en UF", "5.1 · Resultado en la moneda funcional"),
    ("Serie de tasa libre de riesgo para el Sharpe en vivo", "5.5 · Riesgo de cola"),
    ("Renovar el forward en 2027 comparando bancos; swap UF/USD en 2037", "Tu texto + 2.g"),
    ("Acortar la duración de Educación desde 2037; diversificación fuera de EE.UU.", "Tu texto + 6.A (no está en la sección 5)"),
], widths=[10.5, 5.5])
h("2. De dónde sale cada punto de 6.C (sección 4)", 2)
tabla(["Punto en 6.C", "Origen"], [
    ("155 órdenes: 61 regla, 31 rebalanceo, 43 implementación, 20 discrecionales; evolución hacia reglas", "4.d"),
    ("CPER el 22-sep para no depender del petróleo", "4.c · Semana 2"),
    ("Tope de 30% a utilities y REIT (30-sep); venta de VLO, MPC y USO por concentración (2-oct)", "4.c · Semana 3"),
    ("Momentum de 10 a 7, máximo 2 por sector, regla de ejecución; excepciones CPAY y MU; caja a DJP", "4.c · Semana 4"),
    ("Benchmark por clase (16-oct)", "4.c · Semana 5"),
    ("Regla de tendencia por ETF de commodities (30-oct)", "4.c · Semana 7"),
    ("USO recomprada al volver a cumplir la regla", "4.c · Semana 8"),
    ("Aporte de USD 30.000; RVTY como excepción; PSX comprada por otro integrante", "4.c · Semana 9"),
    ("Cambio de pesos del 16-nov; venta de USO por volatilidad de 50,9%", "4.c · Semana 10"),
    ("Ventas por filtro de 3 meses en semana volátil (PANW) como algo por mejorar", "4.c · Semana 11"),
    ("Stop-loss demasiado ajustado, descartado", "4.d"),
    ("Momentum explica 4,70 de 6,64 puntos del TE ex ante", "4.a"),
    ("Tres niveles de revisión; gatillos (tercer hijo, caída en UF > 25%, regulación)", "Tu texto + informe de Matías (v7)"),
], widths=[10.5, 5.5])

h("3. Cosas para revisar (no las cambié)", 2)
rev = [
    ("Banda de TE (lo más importante, afecta a otras secciones)", "2.j dice que se aplicó una banda de 3% a 7%, pero 4.a (“límite de 6% del IPS”), 5.4 (“techo de 6%”, “margen de 1,22 pp”) y 5.5 (“máximo vigente de 6%”) dicen 6%. El grupo tiene que dejar una sola cifra. Si es 7%, el margen de la propuesta de Momentum 12% es 2,22 pp y el TE ex ante del cierre no es un exceso."),
    ("IPS · C (Perfil)", "Falta declarar que las respuestas del cuestionario las generó una IA a partir del perfil del caso (Matías lo declara en el anexo). El profesor pidió además que la aversión se calcule desde Grable y Lytton; si lo incluyen, el argumento de Grinold y Kahn de J queda respaldado."),
    ("IPS · E (Restricciones)", "Dice “comisiones arbitrarias que establece la plataforma”. Debería decir “comisión de USD 10 por orden”."),
    ("IPS · G (Métricas)", "Errores de definición: en el TE “σ: es la varianza” debe decir “desviación estándar”; en el ES “σ: nivel de confianza” debe decir “α”. Hay un error de tipeo en “Compound Annual Growth Ratedel”. El TE aparece como métrica de eficiencia, pero es de riesgo relativo. Faltan la caída máxima y el MWR, que sí se usan en la sección 5."),
    ("IPS · I (Selección y seguimiento)", "Dice volatilidad de 10% a 15% y caída de 20% a 25%; 2.a y J dicen 10% a 12% y 25% en UF. Dice “TE objetivo de 3%, sin máximo”; J dice máximo de 4%. Dice perfil “moderado, moderado-agresivo”; en el resto es “moderado”."),
    ("Resumen ejecutivo", "Dice Montecarlo de 50.000 iteraciones con datos de 2016 a 2026; el modelo usa 20.000 escenarios y datos de 2013 a 2026. Además, sigue pendiente el párrafo “poner ahora lo que fallamos”."),
    ("6.A (FMI)", "Los riesgos quedaron invertidos: dice “culminación de conflictos… menores tensiones comerciales y menor fragilidad fiscal”, que serían buenas noticias. Debe decir que los riesgos son los conflictos, una revisión de las expectativas sobre la IA, las tensiones comerciales y la fragilidad fiscal."),
    ("6.A (retornos esperados)", "Dice “tal como se comentó en la sección 3.3, J.P. Morgan 6,7% y Vanguard 4%-5%”, pero 3.3 usa J.P. Morgan 7,5% nominal (≈5,4% real) y Vanguard 4,8%-6,8% nominal. Además, 6.A llama “optimista” al supuesto de 5% y 3.3 lo llama prudente. Hay que alinearlos."),
    ("6.A (forward)", "“Saldría más caro endeudarse con el forward”: un forward no es deuda. Mejor: “cubrirse con el forward sería más caro”."),
    ("Figuras", "Las figuras de esta parte siguen la numeración de cada sección (1F.1, 1F.2, 6A.1, 6D.1). Si el grupo numera de otra forma, solo hay que cambiar el pie."),
]
for a, b in rev:
    p = d.add_paragraph(style="List Bullet"); r = p.add_run(a + ": "); r.bold = True; p.add_run(b)
    p.paragraph_format.space_after = Pt(4)

d.save("Partes_Fran_IPS_y_Perspectivas.docx"); print("ok")
