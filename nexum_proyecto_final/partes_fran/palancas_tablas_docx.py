from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
NAVY = RGBColor(0x19, 0x3C, 0x50); GRAY = RGBColor(0x5F, 0x6B, 0x73)
d = Document(); st = d.styles["Normal"]; st.font.name = "Cambria"; st.font.size = Pt(11); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria")
st.paragraph_format.space_after = Pt(6)
for s in d.sections: s.left_margin = s.right_margin = Cm(2.2)
def h(t, z=13):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = True; r.font.size = Pt(z); r.font.color.rgb = NAVY; p.paragraph_format.space_before = Pt(12)
def par(t, size=None, color=None, italic=False):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for i, seg in enumerate(t.split("**")):
        r = p.add_run(seg); r.bold = i % 2 == 1; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexc); tcPr.append(s)
def tabla(head, rows, widths, bold_rows=()):
    t = d.add_table(rows=1, cols=len(head)); t.style = "Table Grid"
    for i, x in enumerate(head):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(x); r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "193C50")
    for k, row in enumerate(rows):
        cs = t.add_row().cells
        for i, x in enumerate(row):
            cs[i].text = ""; r = cs[i].paragraphs[0].add_run(x); r.font.size = Pt(9.5); r.bold = k in bold_rows
            if k % 2 == 1: shade(cs[i], "F2EFE6")
    t.autofit = False
    for i, w in enumerate(widths): t.columns[i].width = Cm(w)
    for row in t.rows:
        for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    d.add_paragraph()
def lista(items, numbered=False):
    for n, it in enumerate(items, 1):
        p = d.add_paragraph(style="List Bullet") if not numbered else d.add_paragraph()
        if numbered:
            p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.6); p.add_run(f"{n}. ")
        for i, seg in enumerate(it.split("**")):
            r = p.add_run(seg); r.bold = i % 2 == 1

h("D. Palancas y/o sugerencias", 15)
par("Con el plan actual, la familia cumple las tres metas en **40,8%** de los escenarios; con palancas puede llegar a **74%**, sin tomar más riesgo de mercado. La Educación se cumple sobre 99% en todos los casos.")

h("1. Qué es una palanca")
par("Una palanca es un ajuste que decide la familia y que sube la probabilidad de cumplir sus metas sin tomar más riesgo de mercado. Nexum no propone subir el riesgo, porque la cartera saldría del perfil moderado y pondría en juego la Educación.")
tabla(["Tipo", "Qué significa", "Ejemplo"], [
    ("(i) Aportar más", "Invertir más dinero cada año", "Aporte anual de USD 15.000 en vez de 10.000"),
    ("(ii) Reducir una meta", "Pedirle menos a la cartera", "Herencia de USD 250.000 en vez de 500.000"),
    ("(iii) Postergar una meta", "Pagarla más tarde", "Comprar Villarrica en el año 30 en vez del 25"),
    ("(iv) Definir qué se sacrifica", "Acordar antes qué meta se ajusta si el mercado no rinde", "Orden de ajuste (punto 2)")], [4, 6, 6.5])

h("2. Orden de ajuste: primero la herencia, después Villarrica, nunca la Educación")
tabla(["Orden", "Meta", "Año", "Por qué se ajusta en este orden"], [
    ("1.º", "Herencia (USD 500.000)", "50", "Es la más lejana, está en dólares y la familia la valora menos que las otras dos"),
    ("2.º", "Villarrica (UF 10.500 + UF 15.000 de la casa)", "25", "Admite una casa algo más chica o comprarla más tarde"),
    ("Nunca", "Educación (UF 3.183)", "14 a 20", "Es la más cercana y rígida: Vicente y Emilia no pueden postergar la universidad")], [1.6, 5, 1.6, 8.3])
par("Acordar este orden desde hoy evita decidir bajo presión en medio de una crisis.")

h("3. Cuánto mueve cada palanca")
par("Probabilidad de cumplir las tres metas a la vez, con los pesos del 16 de noviembre, el aporte de noviembre y la cobertura a su costo real (20.000 escenarios).", size=10, color=GRAY)
tabla(["Palanca", "Tipo", "Probabilidad de las 3 metas", "Cambio frente a hoy"], [
    ("Plan actual", "—", "40,8%", "—"),
    ("Herencia 20% menor", "Reducir", "44,1%", "+3,3 pp"),
    ("Herencia de USD 250.000", "Reducir", "50,1%", "+9,3 pp"),
    ("Villarrica 20% más barata", "Reducir", "50,8%", "+10,0 pp"),
    ("Villarrica en el año 30", "Postergar", "51,2%", "+10,4 pp"),
    ("Villarrica 25% más barata", "Reducir", "53,5%", "+12,7 pp"),
    ("Aporte de USD 15.000 al año", "Aportar", "59,7%", "+18,9 pp"),
    ("Aporte de USD 20.000 al año", "Aportar", "73,9%", "+33,1 pp"),
    ("Herencia USD 250.000 + Villarrica −25%", "Combinar", "64,2%", "+23,4 pp"),
    ("Aporte USD 15.000 + Villarrica −10% + herencia −20%", "Combinar", "68,1%", "+27,3 pp"),
    ("Contar la casa de Villarrica en la herencia*", "Usar la casa", "59,8%", "+19,0 pp"),
    ("Casa en la herencia + Villarrica −25%*", "Usar la casa", "74,4%", "+33,6 pp")], [7.4, 2.6, 3.4, 3.1], bold_rows=(0,))
par("* Opciones por validar con la familia: suponen dejar parte de la herencia en un inmueble.", size=9.5, italic=True)
d.add_picture("fig_6D_palancas.png", width=Cm(15.5)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
par("Figura 6D.1. Probabilidad de cumplir las tres metas con cada palanca.", size=10, italic=True)
par("**Lo que muestra la tabla:**")
lista(["**Aportar más es lo más potente:** cada dólar adicional rinde durante décadas. El bono de USD 30.000 de noviembre ya subió la probabilidad de 31,9% a 40,8%.",
       "**Villarrica mueve más que la herencia:** es la meta que más pesa en valor presente (56% del total).",
       "**La herencia mueve poco si se reduce poco:** está a 50 años; solo pesa cuando se reduce a la mitad."], numbered=True)

h("4. Qué significa para la familia y cómo se le plantea")
tabla(["Palanca", "Qué implica en concreto", "Retorno real requerido (TIR)"], [
    ("Plan actual", "—", "4,65%"),
    ("Aporte de USD 15.000 al año", "USD 5.000 más al año; María Ignacia también trabaja, o se invierte cada bono", "3,72%"),
    ("Herencia de USD 250.000", "USD 125.000 reales por hijo, sigue siendo un legado relevante", "4,17%"),
    ("Villarrica 25% más barata", "La cartera aporta UF 7.875 en vez de UF 10.500; con las UF 15.000 de la casa alcanza para UF 22.875: una casa ~10% más chica", "4,01%"),
    ("Ambas (herencia + Villarrica)", "Las dos anteriores juntas", "3,38%")], [4.5, 9, 3])
par("Con ambas palancas, el retorno requerido queda bajo el retorno esperado de la cartera (4,43%).")
par("**Orden en que se le plantea a la familia:**")
lista(["**Aportar más:** es la vía que exige menos sacrificio de metas.", "**Ajustar Villarrica:** una casa algo más chica o comprada unos años después.",
       "**Reducir la herencia.**", "**Solo en último término:** contar la casa de Villarrica como parte de la herencia."], numbered=True)
par("Las palancas se revisan una vez al año con los resultados reales; si el mercado acompaña, no hace falta usarlas. Son alternativas para conversar con la familia, no decisiones tomadas.")

h("5. Notas")
lista(["**Bases de cálculo.** Sin el aporte de noviembre, el plan actual da 31,9% y ambas palancas 55,2% (sección 2.i); con los pesos originales del IPS, 24,9%. Las TIR del punto 4 son sin el aporte de noviembre; con él, la del plan actual baja a 4,22%.",
       "**Predefensa.** Las cifras de entonces (55,1% herencia, 57,6% Villarrica, 68,0% ambas) usaban un modelo sin la comisión de USD 10 por orden ni el costo real de la cobertura; por eso eran mayores. Van solo como antecedente.",
       "**Verificación.** Todas las cifras se recalcularon con el modelo final; coinciden con la hoja MC_palancas con diferencias de a lo más 0,1 punto (margen de error de ±0,7 puntos).",
       "**Casa en la herencia.** El valor de la casa se convierte a dólares con el tipo de cambio de cada escenario en el año 50; por eso da menos que el 54,2% / 69,9% de la figura 2i.2.",
       "Las probabilidades vienen de simulaciones y no son garantías."])
d.save("Palancas_6D_tablas.docx"); print("ok")
