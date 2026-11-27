#!/usr/bin/env python3
"""Informe académico regenerable, construido únicamente desde resultados verificados."""

from html import escape
import hashlib
from importlib.metadata import version
from pathlib import Path
import re
import tempfile

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                               Spacer, Table, TableStyle)

from ape08.comparacion import cargar, comparar, exigir

BASE = Path(__file__).resolve().parents[1]
GUIA = BASE / "ape_guia simulacion semana 8 (Repaired).pdf"
HUELLA_GUIA = "3798c4b8f6f12fec7a2df806f612403f0430ec001fbc73de6d8e40064d678b15"
DESTINO = BASE / "APE08-CoelloAnderson-U2-Simulacion.pdf"
ANCHO = A4[0] - 102  # Márgenes de 45 y relleno interno del marco de 6 por lado.


def principal() -> None:
    exigir(hashlib.sha256(GUIA.read_bytes()).hexdigest() == HUELLA_GUIA,
           "Cambió la guía; revisa el informe antes de regenerarlo.")
    verificacion = comparar(BASE / "resultados/python", BASE / "resultados/java", BASE / "resultados/comparacion")
    meta, datos, resumen = cargar(BASE / "resultados/python", "Python")
    meta_java, _, _ = cargar(BASE / "resultados/java", "Java")
    exigir(meta["n"] == 10000 and meta["semilla"] == 123457 and meta["tasas"] == [0.5, 1.0, 2.0],
           "El informe interpreta la configuración principal; restaura sus parámetros o revisa el análisis.")
    preguntas_texto = (BASE / "docs/PREGUNTAS_CONTROL.md").read_text(encoding="utf-8")
    preguntas = re.findall(r"^## (.*?)\n\n(.*?)(?=\n## |\nFuente:)", preguntas_texto, flags=re.M | re.S)
    exigir(len(preguntas) == 7, "Se requieren las siete respuestas de control.")

    carpeta_fuentes = Path("/usr/share/fonts/truetype/dejavu")
    for alias, nombre in (("Informe", "DejaVuSerif.ttf"), ("InformeBold", "DejaVuSerif-Bold.ttf")):
        pdfmetrics.registerFont(TTFont(alias, str(carpeta_fuentes / nombre)))
    pdfmetrics.registerFontFamily("Informe", normal="Informe", bold="InformeBold")
    estilos = {
        "p": ParagraphStyle("p", fontName="Informe", fontSize=10, leading=14,
                            alignment=TA_JUSTIFY, spaceAfter=8),
        "h": ParagraphStyle("h", fontName="InformeBold", fontSize=13, leading=17,
                            spaceBefore=8, spaceAfter=10, keepWithNext=True),
        "t": ParagraphStyle("t", fontName="InformeBold", fontSize=18, leading=23,
                            alignment=TA_CENTER, spaceAfter=16),
        "celda": ParagraphStyle("celda", fontName="Informe", fontSize=8.5, leading=11),
        "nota": ParagraphStyle("nota", fontName="Informe", fontSize=9, leading=12, spaceAfter=8),
    }
    contenido = []

    def p(texto, estilo="p"):
        contenido.append(Paragraph(texto, estilos[estilo]))

    def pagina():
        contenido.append(PageBreak())

    def tabla(cabecera, filas, anchos):
        celdas = [[Paragraph(escape(str(v)), estilos["celda"]) for v in fila]
                  for fila in ([cabecera] + filas)]
        t = Table(celdas, colWidths=anchos, repeatRows=1, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9ca8b2")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e5edf3")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        contenido.extend([t, Spacer(1, 10)])

    def figura(nombre, alto):
        imagen = Image(str(BASE / "resultados/python" / nombre))
        relacion = imagen.imageWidth / imagen.imageHeight
        imagen.drawHeight = alto
        imagen.drawWidth = alto * relacion
        contenido.append(imagen)

    p("Reporte Técnico de Actividades<br/>Práctico-Experimentales Nro. 008", "t")
    p("1. Datos de identificación del estudiante y la práctica", "h")
    tabla(["Campo", "Datos verificados"], [
        ["Estudiante", "Anderson Mateo Coello Jaramillo"], ["Asignatura / ciclo", "Simulación / 5"],
        ["Unidad", "U2: Generación de números pseudoaleatorios y generación de variables aleatorias"],
        ["Resultado de aprendizaje", "R2. Interpreta los resultados de una Simulación, bajo los principios de solidaridad, transparencia, responsabilidad y honestidad."],
        ["Práctica", "08: Generación de variables aleatorias mediante el método de Transformada Inversa"],
        ["Docente", "José O. Guamán Q."], ["Fechas de la práctica", "19 y 20 de noviembre de 2026"],
        ["Horario", "Jueves 10h30 a 11h30; viernes 07h30 a 09h30"],
        ["Lugar / tiempo", "Aula / 3 horas"],
    ], [135, ANCHO - 135])
    p("2. Objetivos", "h")
    p("Implementar el método de Transformada Inversa para generar variables aleatorias con distribuciones específicas [1]. "
      "Generar variables uniformes y exponenciales; implementar la transformación; comparar las muestras con las distribuciones teóricas.")
    p("3. Materiales y herramientas", "h")
    p(f"Computador, IDE, Python {escape(meta['version'])}, JDK {escape(meta_java['version'])}, Maven y LCG MINSTD. "
      f"NumPy {version('numpy')}, Pandas {version('pandas')} y Matplotlib {version('matplotlib')}; "
      f"ReportLab {version('reportlab')} para este documento. Java utiliza Java2D para sus PNG y JUnit para las pruebas.")

    pagina()
    p("4. Procedimiento y fundamento matemático", "h")
    p("4.1. De la acumulada a la variable", "h")
    p("Para una acumulada continua invertible F y U uniforme en (0,1), X = F⁻¹(U). "
      "Entonces P(X ≤ x) = P(U ≤ F(x)) = F(x). Para la uniforme, la inversa es la identidad; "
      "E[U] = 0.5 y Var[U] = 1/12.")
    p("La exponencial de tasa λ &gt; 0 tiene densidad f(x) = λ exp(−λx) y acumulada "
      "F(x) = 1 − exp(−λx), para x ≥ 0. Ambas son cero si x &lt; 0. Despejando:")
    p("U = 1 − exp(−λX)<br/>ln(1 − U) = −λX<br/><b>X = −ln(1 − U)/λ</b><br/>"
      "E[X] = 1/λ; Var[X] = 1/λ².")
    p("4.2. Generación, cálculo y convenciones", "h")
    p("Se conservaron de APE 07 el LCG MINSTD y la semilla: S₀ = 123457, "
      "Sₖ₊₁ = 16807 Sₖ mod 2147483647; Uₖ₊₁ = Sₖ₊₁/2147483647 [2]. "
      "La guía 08 no fija ese generador ni su semilla. Se generaron 10 000 U y se transformó "
      "la misma muestra con λ = 0.5, 1 y 2: 30 000 X en total, sin consumir más estados.")
    p("Se implementó −log1p(−U)/λ para mejorar la precisión cerca de U = 0. Se rechazaron U "
      "fuera de (0,1), λ no positivos o no finitos y valores no representables. No se usaron "
      "generadores exponenciales de biblioteca. Media y varianza se calcularon con Welford; "
      "la varianza descriptiva usa divisor N, equivalente a ddof=0. La guía no especifica el divisor.")
    p("El error porcentual se calculó como 100 |experimental/teórico − 1| para cada medida. "
      "Los histogramas usan 40 intervalos y densidad normalizada. La comparación de tasas comparte "
      "las escalas horizontal y vertical. Estos detalles son decisiones de implementación.")
    p("4.3. MVC, POO y Strategy", "h")
    tabla(["Capa", "Responsabilidad en Python y Java"], [
        ["Modelo", "LCG, estrategias Uniforme/Exponencial, experimento, parámetros y resultados; sin archivos ni gráficas."],
        ["Vista", "Consola, CSV, JSON y gráficas; Matplotlib en Python, Java2D en Java."],
        ["Controlador", "Recibe modelo y vista por constructor y coordina la ejecución."],
        ["Composición", "La CLI construye e inyecta fuente y estrategias. Distribucion y FuenteUniforme son contratos sustituibles."],
    ], [100, ANCHO - 100])

    pagina()
    p("5. Resultados experimentales verificados", "h")
    u = resumen.iloc[0]
    p(f"Uniformes: N = 10 000; media {u.media_experimental:.9f} frente a 0.5 "
      f"(error {u.error_media_pct:.6f}%); varianza {u.varianza_experimental:.9f} frente a 0.083333333 "
      f"(error {u.error_varianza_pct:.6f}%).")
    p("5.1. Tabla de la guía completada", "h")
    filas = []
    for _, s in resumen.iloc[1:].iterrows():
        filas.append([f"{s['lambda']:g}", f"{s.media_teorica:.2f}", f"{s.media_experimental:.6f}",
                      f"{s.error_media_pct:.6f}", f"{s.varianza_teorica:.2f}",
                      f"{s.varianza_experimental:.6f}", f"{s.error_varianza_pct:.6f}"])
    tabla(["λ", "Media teórica", "Media exp.", "Error media %", "Varianza teórica", "Varianza exp.", "Error var. %"],
          filas, [30, 65, 85, 75, 65, 85, ANCHO - 405])
    p("La tabla corresponde a ambos lenguajes: sus resúmenes coinciden. "
      "Los CSV conservan más decimales y los resultados de cada ejecutable por separado.", "nota")
    p("5.2. Primeras diez observaciones", "h")
    filas = [[int(s.i), int(s.estado), f"{s.u:.8f}", f"{s.x_0:.8f}", f"{s.x_1:.8f}", f"{s.x_2:.8f}"]
             for s in datos.head(10).itertuples()]
    tabla(["i", "Estado LCG", "U", "X (λ=0.5)", "X (λ=1)", "X (λ=2)"], filas,
          [25, 90, 90, 100, 100, ANCHO - 405])
    p("5.3. Equivalencia completa", "h")
    p(f"Se verificaron los {verificacion['filas_por_lenguaje']:,} estados y uniformes de cada lenguaje "
      f"y sus {verificacion['transformaciones_por_lenguaje']:,} transformaciones. Los estados y U fueron idénticos. "
      f"La mayor diferencia absoluta entre X fue {verificacion['max_diferencia_absoluta_x']:.3g}. "
      "También se recalcularon las estadísticas con NumPy a partir de los CSV, independientemente de Welford.")
    p("Para X se usa tolerancia relativa 2×10⁻¹², sin tolerancia absoluta; para las estadísticas, "
      "relativa 10⁻¹⁰ y absoluta 10⁻¹¹. Son tolerancias numéricas; no constituyen una prueba de bondad de ajuste.")

    pagina()
    p("5.4. Histogramas y densidades teóricas", "h")
    figura("uniformes.png", 235)
    p("Figura 1. Densidad empírica uniforme y referencia f(u)=1. Las fluctuaciones entre intervalos "
      "son propias de una muestra finita; las barras no tienen que ser idénticas.", "nota")
    figura("exponencial.png", 235)
    p("Figura 2. Exponencial de tasa λ=0.5 obtenida por inversión. La curva roja es "
      "f(x)=0.5 exp(−0.5x); se observa mayor densidad cerca de cero y una cola a la derecha.", "nota")

    pagina()
    p("5.5. Efecto del parámetro λ", "h")
    figura("comparacion_lambdas.png", 490)
    p("Figura 3. Al aumentar λ, las observaciones se acercan al origen; la media y la varianza "
      "disminuyen. Los paneles conservan los mismos límites en ambos ejes.", "nota")
    p("Como se usaron los mismos U, X(0.5)=2X(1)=4X(2). Por eso las medias se escalan por 1/λ "
      "y las varianzas por 1/λ². Los errores porcentuales de las tres tasas coinciden salvo redondeo. "
      "Estas muestras están relacionadas y no deben interpretarse como tres réplicas independientes.")
    p("Las muestras aproximan distribuciones continuas con un generador discreto y finito. "
      "La similitud de histogramas y momentos no demuestra independencia ni una distribución exacta. "
      "Aumentar N tampoco garantiza una reducción monótona del error.")

    pagina()
    p("6. Preguntas de control", "h")
    for titulo, respuesta in preguntas:
        p("Pregunta " + escape(titulo), "h")
        p(escape(" ".join(respuesta.split())))
    p("7. Conclusiones", "h")
    p("La transformación de una muestra uniforme permitió construir las tres muestras exponenciales "
      "solicitadas. La comparación de estados, transformaciones y resúmenes respalda la equivalencia "
      "numérica de Python y Java para esta configuración; no prueba propiedades estadísticas universales del LCG.")
    p(f"Para λ=0.5 la media fue {resumen.iloc[1].media_experimental:.6f} y la varianza "
      f"{resumen.iloc[1].varianza_experimental:.6f}, frente a 2 y 4. Los errores fueron "
      f"{resumen.iloc[1].error_media_pct:.6f}% y {resumen.iloc[1].error_varianza_pct:.6f}%. "
      "Los resultados muestran el efecto de la tasa y la variación de una muestra finita.")
    p("MVC y los contratos Strategy permiten cambiar la fuente o la distribución sin introducir "
      "archivos ni gráficas en el cálculo. La ejecución conserva muestras y metadatos para su revisión.")
    p("8. Bibliografía y procedencia", "h")
    p("[1] Guamán Q., José O. Guía de Actividades Práctico-Experimentales Nro. 008. "
      "Simulación, Carrera de Computación, 19 y 20 de noviembre de 2026. Documento local de seis páginas.<br/>"
      "[2] Repositorio local, 02Unidad/07APE: README y modelo del LCG MINSTD; "
      "informe APE 07 para verificar la identificación del estudiante.<br/>"
      "La guía menciona diapositivas de la semana 8, pero no estaban disponibles para esta revisión.")
    p("9. Anexos y reproducibilidad", "h")
    p("Desde 02Unidad/08APE: bash scripts/preparar.sh; bash scripts/ejecutar.sh; "
      "bash scripts/verificar.sh. Los CSV completos y PNG se reconstruyen en resultados/. "
      "El código y las siete respuestas están en python/, java/ y docs/.")
    p("La guía indica que esta práctica no es calificada, pero es necesaria para la siguiente. "
      "No establece un video obligatorio ni una rúbrica. Este informe y las pruebas son apoyos adicionales.")
    p("Asistencia de IA: Codex inspeccionó las APE anteriores y la guía, implementó esta solución "
      "y ejecutó sus comprobaciones. El estudiante debe revisar, comprender y validar el trabajo antes de presentarlo.", "nota")

    def marco(canvas, doc):
        canvas.saveState()
        canvas.setFont("Informe", 8)
        canvas.drawRightString(A4[0] - 45, A4[1] - 28, "FEIRNNR - Carrera de Computación")
        canvas.drawString(45, 26, "APE 08 · Simulación")
        canvas.drawRightString(A4[0] - 45, 26, str(doc.page))
        canvas.restoreState()

    # Reemplazo atómico: una falla de maquetación conserva el PDF anterior.
    with tempfile.TemporaryDirectory(dir=BASE) as temporal:
        provisional = Path(temporal) / DESTINO.name
        SimpleDocTemplate(str(provisional), pagesize=A4, leftMargin=45, rightMargin=45,
                          topMargin=48, bottomMargin=45, title="APE 08 — Transformada Inversa",
                          author="Anderson Mateo Coello Jaramillo").build(
                              contenido, onFirstPage=marco, onLaterPages=marco)
        provisional.replace(DESTINO)

    lineas = ["# APE 08 — Resultados verificados", "", "N = 10 000; semilla = 123457; varianza con divisor N.", "",
              "| λ | Media teórica | Media experimental | Error media % | Varianza teórica | Varianza experimental | Error varianza % |",
              "|---:|---:|---:|---:|---:|---:|---:|"]
    for fila in filas_resultados(resumen):
        lineas.append("| " + " | ".join(fila) + " |")
    lineas += ["", "Python y Java coinciden en estados y uniformes. Máxima diferencia absoluta de X: "
               f"{verificacion['max_diferencia_absoluta_x']:.3g}.", "",
               "![Uniformes](../python/uniformes.png)", "![Exponencial](../python/exponencial.png)",
               "![Comparación de tasas](../python/comparacion_lambdas.png)", "", preguntas_texto,
               "", "La matriz de requisitos y las convenciones están en ../../docs/ANALISIS_REQUISITOS.md."]
    (BASE / "resultados/comparacion/informe.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"Informe generado desde resultados verificados: {DESTINO}")


def filas_resultados(resumen):
    for _, s in resumen.iloc[1:].iterrows():
        yield [f"{s['lambda']:g}", f"{s.media_teorica:.2f}", f"{s.media_experimental:.9f}",
               f"{s.error_media_pct:.6f}", f"{s.varianza_teorica:.2f}",
               f"{s.varianza_experimental:.9f}", f"{s.error_varianza_pct:.6f}"]


if __name__ == "__main__":
    principal()
