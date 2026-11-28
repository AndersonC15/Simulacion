"""Construye el informe académico desde datos auditados y evidencias reales de QA."""

import csv
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

import matplotlib
import numpy
import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                               Spacer, Table, TableStyle)
import scipy

from ape09.comparacion import comparar

BASE = Path(__file__).resolve().parents[1]
PDF = BASE / "APE09-CoelloAnderson-U2-Simulacion.pdf"
# Plantilla APE08: márgenes de 54 pt, encabezado UNL y tablas dentro del marco.
ANCHO = A4[0] - 120
TINTA = colors.black
GRIS = colors.HexColor("#eeeeee")
LOGO = BASE / "scripts/recursos/logo_unl.png"


def fuentes():
    nombres = ("Times New Roman", "Times New Roman:style=Bold", "Times New Roman:style=Italic")
    for nombre, familia in zip(nombres, ("Academica", "Academica-Bold", "Academica-Italic")):
        try:
            ruta = subprocess.check_output(["fc-match", "-f", "%{file}", nombre], text=True).strip()
            pdfmetrics.registerFont(TTFont(familia, ruta))
        except (OSError, subprocess.CalledProcessError):
            return "Times-Roman", "Times-Bold", "Times-Italic"
    pdfmetrics.registerFontFamily("Academica", normal="Academica", bold="Academica-Bold", italic="Academica-Italic")
    return "Academica", "Academica-Bold", "Academica-Italic"


NORMAL, NEGRITA, CURSIVA = fuentes()
ESTILOS = getSampleStyleSheet()
ESTILOS.add(ParagraphStyle("TextoAPE", fontName=NORMAL, fontSize=10.7, leading=14,
                          spaceAfter=7, alignment=TA_JUSTIFY))
ESTILOS.add(ParagraphStyle("TituloAPE", fontName=NEGRITA, fontSize=18, leading=21,
                          textColor=TINTA, alignment=TA_CENTER, spaceAfter=15))
ESTILOS.add(ParagraphStyle("SeccionAPE", fontName=NEGRITA, fontSize=13, leading=16,
                          textColor=TINTA, spaceBefore=5, spaceAfter=10, keepWithNext=True))
ESTILOS.add(ParagraphStyle("SubAPE", fontName=NEGRITA, fontSize=11, leading=14,
                          spaceBefore=5, spaceAfter=6, keepWithNext=True))
ESTILOS.add(ParagraphStyle("CeldaAPE", fontName=NORMAL, fontSize=9.2, leading=11.5))
ESTILOS.add(ParagraphStyle("IdentidadAPE", fontName=NORMAL, fontSize=10.2, leading=12.2))
ESTILOS.add(ParagraphStyle("NotaAPE", fontName=CURSIVA, fontSize=9, leading=11.5, spaceAfter=7))
ESTILOS.add(ParagraphStyle("FormulaAPE", fontName=NORMAL, fontSize=11, leading=15,
                          alignment=TA_CENTER, spaceAfter=8))


def p(texto, estilo="TextoAPE"):
    return Paragraph(texto, ESTILOS[estilo])


def tabla(filas, anchos, cabecera=True, identidad=False):
    if abs(sum(anchos) - ANCHO) > 0.1:
        raise ValueError("La tabla debe caber dentro de los márgenes de la plantilla.")
    estilo = "IdentidadAPE" if identidad else "CeldaAPE"
    datos = [[p(str(c) if identidad else escape(str(c)), estilo) for c in fila] for fila in filas]
    t = Table(datos, colWidths=anchos, repeatRows=1 if cabecera else 0, hAlign="LEFT")
    reglas = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 5),
              ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 4),
              ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
              ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#444444"))]
    if cabecera:
        reglas += [("BACKGROUND", (0, 0), (-1, 0), GRIS)]
    t.setStyle(TableStyle(reglas))
    return t


def encabezado(canvas, doc):
    canvas.saveState()
    canvas.drawImage(str(LOGO), 54, A4[1] - 69, width=146, height=54.25,
                     preserveAspectRatio=True, mask="auto")
    canvas.setFont(NORMAL, 10.5)
    canvas.setFillColor(TINTA)
    canvas.drawRightString(A4[0] - 54, A4[1] - 41, "FEIRNNR - Carrera de Computación")
    canvas.setStrokeColor(TINTA)
    canvas.setLineWidth(0.4)
    canvas.line(54, A4[1] - 82, A4[0] - 54, A4[1] - 82)
    canvas.setFont(NORMAL, 9)
    canvas.drawString(54, 28, "APE 09 · Simulación")
    canvas.drawRightString(A4[0] - 54, 28, str(doc.page))
    canvas.restoreState()


def leer_csv(ruta):
    with ruta.open(newline="", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def evidencia_qa():
    py = json.loads((BASE / "resultados/revision/pruebas_python.json").read_text())
    if not py["correcto"] or py["omitidas"] or py["ejecutadas"] < 1:
        raise ValueError("Las pruebas Python deben aprobarse sin omisiones antes del informe.")
    suites = list((BASE / "java/target/surefire-reports").glob("TEST-*.xml"))
    if not suites:
        raise ValueError("Faltan las evidencias JUnit. Ejecuta mvn verify.")
    jv = {k: 0 for k in ("tests", "failures", "errors", "skipped")}
    for ruta in suites:
        raiz = ET.parse(ruta).getroot()
        for campo in jv:
            jv[campo] += int(raiz.attrib[campo])
    if not jv["tests"] or any(jv[k] for k in ("failures", "errors", "skipped")):
        raise ValueError("Las pruebas JUnit deben aprobarse sin omisiones antes del informe.")
    notebook = json.loads((BASE / "resultados/revision/notebook.json").read_text())
    if notebook["correcto"] is not True:
        raise ValueError("Falta ejecutar satisfactoriamente el notebook.")
    return py, jv, notebook


def generar():
    if not LOGO.is_file():
        raise FileNotFoundError("Falta scripts/recursos/logo_unl.png, necesario para la plantilla del informe.")
    verificacion = comparar(BASE / "resultados/python", BASE / "resultados/java", BASE / "resultados/comparacion")
    if verificacion["semilla"] != 123457 or verificacion["cantidades"] != [1000, 5000, 10000]:
        raise ValueError("Este informe corresponde a la configuración de la guía: semilla 123457 y N=1000,5000,10000.")
    py, jv, notebook = evidencia_qa()
    resumen = leer_csv(BASE / "resultados/python/resumen.csv")
    diagnostico = [f for f in leer_csv(BASE / "resultados/comparacion/diagnostico.csv") if f["lenguaje"] == "python"]
    meta_py = json.loads((BASE / "resultados/python/entorno.json").read_text())
    meta_jv = json.loads((BASE / "resultados/java/entorno.json").read_text())
    nombres = {"lineal_uniforme": "Principal: f(x)=2x, g(x)=1, M=2",
               "cuadratica_uniforme": "Complementaria: f(x)=3x², g(x)=1, M=3",
               "cuadratica_lineal": "Ampliación: f(x)=3x², g(x)=2x, M=3/2"}
    documento = []

    def seccion(titulo):
        documento.append(p(titulo, "SeccionAPE"))

    def texto(contenido):
        documento.append(p(contenido))

    def nueva():
        documento.append(PageBreak())

    documento.append(p("Reporte Técnico de Actividades<br/>Práctico-Experimentales Nro. 009", "TituloAPE"))
    seccion("1. Datos de Identificación del Estudiante y la Práctica")
    identificacion = [
        ("Nombre del estudiante", "Anderson Mateo Coello Jaramillo"),
        ("Asignatura", "Simulación"),
        ("Ciclo", "5"),
        ("Unidad", "U2: Generación de números pseudoaleatorios y generación de variables aleatorias"),
        ("Resultado de aprendizaje de la unidad", "R2. Interpreta los resultados de una Simulación, bajo los principios de solidaridad, transparencia, responsabilidad y honestidad."),
        ("Práctica Nro.", "009"),
        ("Título de la Práctica", "Generación de variables aleatorias mediante el método de aceptación-rechazo de Von Neumann"),
        ("Nombre del Docente", "José O. Guamán Q."),
        ("Fecha de la práctica", "26 de noviembre de 2026<br/>27 de noviembre de 2026"),
        ("Horario", "Jueves 10h30 a 11h30<br/>Viernes 07h30 a 09h30"),
        ("Lugar", "Aula"),
        ("Tiempo planificado en el Sílabo", "3 horas"),
    ]
    documento.append(tabla([[f"<b>{etiqueta}</b>", valor] for etiqueta, valor in identificacion],
                           [183, ANCHO - 183], False, identidad=True))
    documento.append(Spacer(1, 9))
    seccion("2. Objetivo(s) de la Práctica")
    texto("Implementar y analizar el método de aceptación-rechazo de Von Neumann para generar variables aleatorias que sigan una distribución de probabilidad objetivo, utilizando distribuciones propuestas y herramientas computacionales en Python [1].")
    for numero, t in enumerate((
            "Comprender los fundamentos matemáticos del método y sus condiciones de aplicación.",
            "Implementar el algoritmo de aceptación-rechazo mediante Python.",
            "Generar muestras del objetivo utilizando una distribución propuesta.",
            "Visualizar los valores aceptados y rechazados.",
            "Calcular e interpretar la eficiencia del algoritmo.",
            "Analizar la influencia de la distribución propuesta en el rendimiento."), 1):
        texto(f"{numero}. {t}")

    nueva()
    seccion("3. Materiales y reactivos")
    texto("Se utilizó un computador, Python, Java/JDK, un entorno de desarrollo y un generador pseudoaleatorio. La fuente académica es la guía 009 conservada en esta carpeta [1]. Los datos personales y la presentación institucional se mantienen como en el informe APE08; las fechas y las consignas corresponden a la guía 009.")
    seccion("4. Equipos y herramientas")
    herramientas = [("Herramienta", "Uso y versión comprobada"),
        ("Sistema", "Linux; aplicaciones de consola y archivos gráficos sin abrir ventanas"),
        ("Python", platform.python_version() + "; entorno aislado .venv de 09APE"),
        ("Java", meta_jv["version"] + "; compilación release 21; Java2D para PNG autónomos"),
        ("Maven", subprocess.check_output(["mvn", "-version"], text=True).splitlines()[0].replace("\x1b[1m", "").replace("\x1b[m", "")),
        ("NumPy / Matplotlib", numpy.__version__ + " / " + matplotlib.__version__),
        ("SciPy", scipy.__version__ + "; beta y KS como referencias externas, sin generar el objetivo"),
        ("Pruebas", f"unittest: {py['ejecutadas']} pruebas; JUnit: {jv['tests']} pruebas; sin fallos ni omisiones"),
        ("Notebook", f"Jupyter/nbclient; {notebook['celdas_codigo']} celdas de código ejecutadas"),
        ("Informe", "ReportLab " + reportlab.Version + "; PDF reconstruible desde resultados auditados"),
    ]
    documento.append(tabla(herramientas, [130, ANCHO - 130]))
    documento.append(Spacer(1, 10))
    texto("Las versiones describen el entorno de revisión. La guía menciona Jupyter Notebook o Google Colab: se entrega un cuaderno local que reutiliza el modelo del proyecto. Para Colab es necesario subir el paquete e instalar sus dependencias; no se afirma haber ejecutado el trabajo en Colab.")
    texto("El desarrollo se fundamenta en el enunciado de la práctica 009 y la bibliografía de la sección 9. Se implementa el experimento en Python y Java, con equivalencia de sus resultados. Este informe conserva la plantilla del APE08: encabezado UNL, tabla de identificación, tipografía y estructura académica. Las diapositivas de la semana 9, citadas por la guía, no están disponibles en la práctica.")
    texto("La guía indica que la práctica no es calificada y es necesaria para la siguiente práctica. No contiene una rúbrica de diez puntos. La implementación procura cubrir sus puntos verificables; no puede garantizar una nota.")

    nueva()
    seccion("5. Procedimiento / Metodología Ejecutada")
    documento.append(p("5.1. Fundamento matemático y condiciones", "SubAPE"))
    texto("Se consideran densidades normalizadas f y g. La propuesta debe poder generarse y cubrir el soporte del objetivo. Es indispensable una cota finita M con f(x) ≤ M g(x) en el soporte; de este modo el cociente de aceptación es una probabilidad válida [2].")
    documento.append(p("X ~ g; U ~ Uniforme(0,1), independiente de X<br/>Aceptar X si U ≤ f(X)/(M g(X))", "FormulaAPE"))
    texto("Aplicando esta regla a los tres casos de la guía y la ampliación, se obtiene por integración:")
    documento.append(p("P(aceptar) = ∫ g(x) [f(x)/(M g(x))] dx = 1/M<br/>p(x | aceptar) = g(x) [f(x)/(M g(x))] / (1/M) = f(x)", "FormulaAPE"))
    texto("La segunda igualdad explica por qué conservar únicamente los candidatos aceptados produce el objetivo. Las identidades describen el modelo ideal de uniformes independientes; MINSTD proporciona una aproximación pseudoaleatoria determinista para el experimento.")
    documento.append(p("5.2. Aplicación analítica a las distribuciones del trabajo", "SubAPE"))
    texto("Para h<sub>a</sub>(x)=a x<super>a−1</super> en [0,1], la integral es uno y la acumulada es x<super>a</super>. Integrando x h<sub>a</sub> y x² h<sub>a</sub>, resultan E[X]=a/(a+1) y Var(X)=a/((a+1)²(a+2)). Son los casos beta(a,1), contrastados con SciPy [3].")
    documento.append(tabla([
        ["Escenario", "f(x)", "g(x)", "M", "Aceptar si", "ET exacta"],
        ["Principal", "2x", "1", "2", "U≤X", "50 %"],
        ["Complementaria", "3x²", "1", "3", "U≤X²", "100/3 %"],
        ["Propuesta alternativa", "3x²", "2x", "3/2", "U≤X", "200/3 %"],
    ], [110, 55, 50, 45, 90, ANCHO - 350]))
    documento.append(Spacer(1, 10))
    texto("En la ampliación, f/g=(3/2)x para x&gt;0, así que M=3/2 es una cota ajustada y la razón es x. En cero ambas densidades son cero; el cociente tiene límite cero. Los candidatos operativos pertenecen a (0,1), por lo que no hay división entre cero. Para generar esta propuesta se utiliza X=√V, cuya acumulada es x²; el objetivo aún se obtiene por rechazo.")
    texto("Con propuesta uniforme, la envolvente es el rectángulo [0,1]×[0,M]; aceptar equivale a que el punto (X,MU) quede bajo f. Las gráficas usan (X,U) y la frontera f/(Mg). La altura mostrada es una probabilidad, no la densidad f.")
    documento.append(p("E = 100 NA/NG; NG=N; NA+NR=N; ET=100/M", "FormulaAPE"))

    nueva()
    seccion("5.3. Algoritmo, reproducibilidad y diseño")
    texto("Se fija N como número total de candidatos, no como cantidad deseada de aceptados. Por cada candidato se generan V y U, se transforma V según g, se evalúa R=f(X)/(Mg(X)) y se guarda la decisión U≤R. Se ejecutan exactamente N iteraciones y se calculan los momentos únicamente con los aceptados.")
    documento.append(tabla([
        ["Paso", "Operación"], ["1", "Validar semilla, cantidades y límites de recursos."],
        ["2", "Para cada escenario y N, reiniciar el generador con la misma semilla."],
        ["3", "Repetir N veces: V ← siguiente(); U ← siguiente(); X ← propuesta(V)."],
        ["4", "R ← f(X)/(M g(X)); aceptar cuando U≤R, sin redondear R."],
        ["5", "Guardar todos los candidatos, resumir, exportar y verificar."],
    ], [45, ANCHO - 45]))
    documento.append(Spacer(1, 9))
    texto("Se conserva MINSTD de APE08: S<sub>k+1</sub>=16807 S<sub>k</sub> mod 2147483647, U<sub>k+1</sub>=S<sub>k+1</sub>/2147483647; semilla S<sub>0</sub>=123457. La primera salida corresponde a S<sub>1</sub>. Cada candidato consume dos estados. La guía no impone este generador ni esta semilla: son decisiones de reproducibilidad.")
    texto("Las corridas de N=5000 y N=10000 prolongan los mismos pares utilizados en N=1000; los tres escenarios comparten V y U. Las nueve corridas no son réplicas independientes. El programa exporta esta política en entorno.json. Con la configuración principal se escriben 48000 candidatos y se consumen 96000 salidas uniformes por lenguaje, contando todos los reinicios.")
    documento.append(p("5.4. MVC, POO y SOLID", "SubAPE"))
    documento.append(tabla([
        ["Componente", "Responsabilidad"],
        ["Modelo", "Parámetros, MINSTD, densidades/propuestas Strategy, algoritmo, resultados y Welford; sin archivos ni gráficas."],
        ["Controlador", "Coordina el experimento y una vista recibidos por constructor."],
        ["Vista", "Consola, CSV/JSON, Matplotlib o Java2D; la vista recibe resultados ya calculados."],
        ["Composición / auditoría", "CLI construye dependencias; un verificador independiente reconstruye la secuencia y recalcula estadísticas."],
    ], [110, ANCHO - 110]))
    documento.append(Spacer(1, 8))
    texto("SRP separa cálculo, coordinación y presentación. OCP permite incorporar estrategias mediante contratos. LSP se respeta con propuestas que conservan el soporte y las condiciones acordadas. ISP distingue Densidad, Propuesta, FuenteUniforme y Vista. DIP se aplica al inyectar la fuente y la vista. Python utiliza Protocol y dataclass; Java utiliza interfaces, record y estado encapsulado. Una estrategia nueva exige demostrar su cota y ampliar los descriptores de exportación y el verificador; no basta cambiar un nombre.")

    nueva()
    seccion("6. Resultados Obtenidos")
    texto("Configuración principal: semilla 123457 y N=1000,5000,10000. Las tablas se extraen directamente de resumen.csv. Los conteos y las eficiencias coinciden en Python y Java; resumen_ambos.csv conserva los registros de cada lenguaje por separado.")
    for clave, nombre in nombres.items():
        documento.append(p(nombre, "SubAPE"))
        filas = [["Candidatos N", "Aceptados NA", "Rechazados NR", "E (%)", "ET (%)"]]
        filas += [[r[k] for k in ("n", "aceptados", "rechazados", "eficiencia", "teorica")]
                  for r in resumen if r["escenario"] == clave]
        documento.append(tabla(filas, [65, 78, 78, 100, ANCHO - 321]))
        documento.append(Spacer(1, 7))
    texto("Fuente: resultados/python/resumen.csv y resultados/java/resumen.csv. Los valores periódicos se conservan con su representación completa de doble precisión; sus formas teóricas exactas son 100/3 % y 200/3 %. No se aplican formatos de dos o tres decimales.")
    texto("Para N=10000, la propuesta alternativa acepta 6639 candidatos frente a 3397 con uniforme para el mismo objetivo cuadrático. La eficiencia empírica aumenta de 33.97 % a 66.39 % en esta corrida. La mejora teórica es del doble en probabilidad de aceptación; no se midió tiempo de ejecución, por lo que no se afirma una aceleración temporal del doble.")

    nueva()
    seccion("6.1. Momentos de las muestras aceptadas")
    for clave, nombre in nombres.items():
        documento.append(p(nombre, "SubAPE"))
        filas = [["N", "Media experimental", "Varianza experimental (divisor NA)"]]
        filas += [[r["n"], r["media"], r["varianza"]] for r in resumen if r["escenario"] == clave]
        documento.append(tabla(filas, [55, 210, ANCHO - 265]))
        teorico = next(r for r in resumen if r["escenario"] == clave)
        documento.append(p("Referencia teórica: media=" + teorico["media_teorica"] +
                           "; varianza=" + teorico["varianza_teorica"] + ".", "NotaAPE"))
    texto("Valores teóricos exactos: para 2x, media=2/3 y varianza=1/18; para 3x², media=3/4 y varianza=3/80. La varianza es descriptiva (ddof=0): el divisor es NA, no N, porque se describen los valores aceptados. El cálculo del modelo usa Welford; la auditoría lo contrasta con NumPy.")
    texto("Una corrida con cero aceptados no tiene media, varianza ni histograma definidos; se representa con campos vacíos en CSV y un mensaje en la gráfica. Con un aceptado, la varianza descriptiva es cero. Estos casos se verificaron usando cantidades pequeñas y semillas límite.")

    nueva()
    seccion("6.2. Diagnóstico estadístico y precisión")
    texto("Se añade un diagnóstico KS bilateral contra beta(2,1) o beta(3,1), con parámetros fijados y método exact de SciPy [3,4]. Esta ampliación no es una exigencia de la guía ni se utiliza como prueba de corrección del código. D mide la mayor separación entre la acumulada empírica y la teórica.")
    etiquetas = {"lineal_uniforme": "2x / uniforme", "cuadratica_uniforme": "3x² / uniforme", "cuadratica_lineal": "3x² / lineal"}
    filas = [["Objetivo / propuesta", "N", "KS: D", "KS: p"]]
    filas += [[etiquetas[r["escenario"]], r["n"], r["ks_d"], r["ks_p"]] for r in diagnostico]
    documento.append(tabla(filas, [110, 45, 160, ANCHO - 315]))
    documento.append(Spacer(1, 10))
    texto("Con α=0.05 como referencia exploratoria, las tres corridas con N=1000 muestran p&lt;0.05. Las de N=5000 y N=10000 muestran p&gt;0.05 en esta secuencia. No se ajustó la semilla para ocultar las discrepancias. Un p alto no demuestra que la distribución sea exacta ni que los uniformes sean independientes. Además, estas comparaciones comparten números y no constituyen nueve pruebas independientes.")
    texto("Bajo el modelo IID ideal, el error estándar de la eficiencia en puntos porcentuales es 100√(p(1−p)/N), con p=1/M. Para el caso principal y N=10000 es 0.5 puntos porcentuales. La disminución esperada es de orden 1/√N; no garantiza que cada error observado descienda: en el caso cuadrático uniforme, la diferencia con la teoría aumenta de N=5000 a N=10000.")
    texto("Se utilizan float/double IEEE 754. La conversión de salida permite recuperar el mismo valor almacenado (repr/str en Python y Double.toString en Java), sin redondeo adicional de presentación [5]. No es aritmética real exacta. Las etiquetas cortas de ejes son referencias visuales; los datos y tablas se conservan completos.")

    for indice, (clave, nombre) in enumerate(nombres.items(), 1):
        nueva()
        seccion(f"6.{indice + 2}. Gráficas — {nombre}")
        texto("Cada fila corresponde a uno de los tres N. Izquierda: puntos aceptados y rechazados con su frontera. Derecha: histograma normalizado solo con aceptados y densidad teórica. El área total del histograma es uno; sus alturas no representan probabilidades individuales [6].")
        documento.append(Image(str(BASE / f"resultados/python/{clave}.png"), width=ANCHO, height=ANCHO * 10.5 / 12))
        documento.append(p(f"Figura {indice}. Resultados reales de Python; datos auditados contra Java.", "NotaAPE"))
        interpretaciones = {
            "lineal_uniforme": "La frontera es U=X. Los aceptados se concentran progresivamente hacia x=1, como predice f(x)=2x. La aceptación observada pasa de 51.0 % a 50.4 % y 50.23 % en los N de la guía; esta tendencia describe únicamente la secuencia utilizada.",
            "cuadratica_uniforme": "La frontera U=X² deja menor área de aceptación que la lineal. El histograma se concentra más cerca de uno. M=3 reduce la eficiencia teórica a 100/3 %; se requieren en promedio tres candidatos por aceptado bajo el modelo ideal.",
            "cuadratica_lineal": "La propuesta g=2x dirige más candidatos a la región de mayor densidad del objetivo 3x². La frontera vuelve a ser U=X, pero los candidatos X ya no son uniformes: el porcentaje aceptado es distinto del caso principal. El histograma de aceptados conserva el objetivo cuadrático.",
        }
        texto(interpretaciones[clave])

    nueva()
    seccion("6.6. Comparación de eficiencia")
    documento.append(Image(str(BASE / "resultados/python/eficiencia.png"), width=ANCHO, height=ANCHO / 2))
    documento.append(p("Figura 4. Eficiencias experimentales y referencias teóricas por escenario.", "NotaAPE"))
    texto("La eficiencia depende de la envolvente y la propuesta. Para el mismo f(x)=3x², reemplazar g=1 por g=2x reduce M de 3 a 3/2: la probabilidad teórica pasa de 1/3 a 2/3. En general conviene una propuesta que pueda generarse fácilmente y una cota M ajustada. Si para 2x se eligiera M=4 con g=1, la eficiencia teórica sería 25 % en lugar de 50 %, aun cuando el método seguiría siendo válido.")
    texto("No se evalúa el rendimiento con el número de rechazados aislado: aumentar N puede aumentar tanto aceptados como rechazados. Se comparan proporciones y el objetivo debe mantenerse fijo al estudiar la propuesta. Una propuesta más costosa puede aceptar más y aun así no reducir el tiempo total.")
    seccion("6.7. Equivalencia y evidencia computacional")
    texto(f"Se verificaron {verificacion['corridas_por_lenguaje']} corridas y {verificacion['candidatos_por_lenguaje']} candidatos por lenguaje. La mayor diferencia absoluta de V, X, U, razón y decisión entre Python y Java fue {verificacion['mayor_diferencia_candidatos']}. Cada directorio se auditó por separado antes de compararlos; coincidir entre sí no bastaría si ambos tuvieran el mismo error.")
    texto("La auditoría reconstruye todos los pares MINSTD, comprueba la transformación de la propuesta, la razón simplificada, la decisión, el orden, la cantidad de filas, los conteos, la eficiencia y los momentos. Las huellas SHA-256 detectan alteraciones de archivos; adicionalmente se prueban manipulaciones con huellas recalculadas para comprobar la revisión semántica.")
    texto("Se exige igualdad numérica exacta de V, U y decisiones. Para X y razón se admite rtol=4e−15 y atol=0; para Welford frente a NumPy, rtol=2e−12 y atol=2e−15. Estas tolerancias cubren diferencias de cálculo en doble precisión; no son márgenes para el error de muestreo.")

    nueva()
    seccion("6.8. Evidencia de gráficas autónomas de Java")
    documento.append(Image(str(BASE / "resultados/java/cuadratica_lineal.png"), width=ANCHO,
                           height=ANCHO * 1265 / 1320))
    documento.append(p("Figura 5. Salida Java2D del escenario cuadrático con propuesta lineal.", "NotaAPE"))
    texto("El JAR calcula sus candidatos, exporta sus estadísticas y dibuja sus propios PNG sin ejecutar Python. Los otros dos escenarios y la eficiencia están en resultados/java. El comparador decodifica cada PNG completo, comprueba dimensiones y contenido no uniforme; la inspección visual complementa esa comprobación, que por sí sola no demuestra que todos los rótulos sean correctos.")

    nueva()
    seccion("7. Preguntas de Control")
    preguntas = [
        ("1. ¿Cuál es el fundamento matemático del método de aceptación-rechazo de Von Neumann?",
         "Consiste en proponer X desde una densidad fácil de generar y conservarlo con probabilidad f(X)/(Mg(X)). En los casos de esta práctica, la probabilidad de aceptación es 1/M y la densidad conjunta de X y la aceptación es f(x)/M. Al condicionar por la aceptación, el factor 1/M se cancela y queda f(x). Se necesita que la propuesta cubra el soporte y que la envolvente sea válida."),
        ("2. ¿Por qué es necesario utilizar una constante M para aplicar este método?",
         "M garantiza que la razón usada como probabilidad no supere uno: f(x)≤Mg(x). Una cota insuficiente sesga el procedimiento si se recortan razones mayores que uno. Por eso el programa rechaza una envolvente inválida en vez de ocultarla con min(1,R). Una cota mayor que la necesaria conserva el método, pero desperdicia candidatos."),
        ("3. ¿Qué representa la variable aleatoria uniforme U en el algoritmo?",
         "U es el umbral aleatorio independiente que decide si se conserva X. Se compara con la razón de aceptación. En este programa V genera la propuesta y el siguiente uniforme U decide; no se reutiliza un único valor para ambos papeles. Para g=1, la aceptación equivale a que la altura MU caiga bajo la densidad objetivo."),
        ("4. ¿Por qué algunos candidatos generados son rechazados?",
         "Porque g distribuye candidatos de manera diferente al objetivo: no todos deben conservarse con la misma probabilidad. En el caso principal, los X pequeños se aceptan con menor probabilidad que los cercanos a uno. Rechazar con la regla apropiada modifica la distribución de los valores retenidos hasta obtener f. Los rechazados cuentan para la eficiencia, pero no para el histograma ni para los momentos del objetivo."),
        ("5. ¿Qué relación existe entre la constante M y la eficiencia del algoritmo?",
         "Para densidades normalizadas, la eficiencia teórica es 100/M %. Menor M válido implica mayor aceptación. Para 2x con uniforme, M=2 produce 50 % teórico; para 3x² con uniforme, M=3 produce 100/3 %. El número medio de candidatos por aceptado es M en el modelo IID. La eficiencia observada fluctúa alrededor de esa referencia."),
        ("6. ¿Qué consecuencias tiene seleccionar una distribución propuesta muy diferente de la distribución objetivo?",
         "Si la propuesta cubre el soporte pero asigna poca densidad donde f es grande, la cota puede crecer y la aceptación cae. Si no cubre el soporte, o si f/g carece de cota finita, el procedimiento planteado no es válido. En esta práctica la propuesta 2x se aproxima mejor al objetivo 3x² que la uniforme: permite M=3/2 y duplica la aceptación teórica. No se deduce automáticamente la misma mejora en tiempo."),
        ("7. ¿Qué sucede con la precisión de los resultados cuando se incrementa el número de muestras?",
         "En condiciones IID, más observaciones reducen la variabilidad esperada de promedios y proporciones, típicamente como 1/√N. Aquí se incrementan candidatos; también aumenta en promedio la cantidad aceptada. No se garantiza menor error en cada corrida: con 3x² y propuesta uniforme, la eficiencia de N=10000 se aparta más de la teoría que la de N=5000. Más muestras tampoco eliminan sesgos de una envolvente incorrecta o defectos del generador."),
        ("8. ¿En qué situaciones resulta conveniente utilizar aceptación-rechazo en lugar del método de la transformada inversa?",
         "Cuando evaluar una densidad y construir una propuesta con cota útil resulta más sencillo que invertir la acumulada. En las dos distribuciones de esta guía sí existen inversas simples: √U y la raíz cúbica de U. Se utiliza rechazo para estudiar el método solicitado, no porque sea la única alternativa. La propuesta lineal de la ampliación se genera por inversión y después se aplica rechazo al objetivo; ambos métodos pueden combinarse."),
    ]
    for i, (pregunta, respuesta) in enumerate(preguntas):
        if i == 4:
            nueva()
            seccion("7. Preguntas de Control — continuación")
        documento.append(p(escape(pregunta), "SubAPE"))
        texto(respuesta)

    nueva()
    seccion("8. Conclusiones y revisión de calidad")
    for t in (
        "Se implementaron los dos objetivos solicitados mediante aceptación-rechazo en Python y Java. En el principal, N=10000 produjo 5023 aceptados y 4977 rechazados, con eficiencia 50.23 % frente al 50 % teórico.",
        "Para 3x², la propuesta uniforme obtuvo 33.97 % y la propuesta lineal 66.39 % en N=10000. El cambio de M explica la mejora de aceptación; no se realizaron mediciones temporales.",
        "La comparación completa confirma equivalencia computacional en los parámetros ejecutados. El diagnóstico con N=1000 muestra discrepancias estadísticas que se conservan y discuten; no se presenta el LCG como una fuente perfecta o independiente.",
        "MVC y los contratos separan dominio, coordinación y presentación. Las fuentes controladas permiten probar decisiones de frontera, incluidos U=R y el siguiente double por encima, sin redondear los valores.",
    ):
        texto("• " + t)
    documento.append(p("8.1. QA adverso realizado", "SubAPE"))
    texto(f"Se aprobaron {py['ejecutadas']} pruebas Python y {jv['tests']} pruebas JUnit, sin fallos, errores ni omisiones. La integración lanza los dos ejecutables reales: rutas con espacios, semillas mínima y máxima, muestras sin aceptados y carga máxima de 100000 candidatos por escenario (300000 por lenguaje).")
    texto("Se verifican valores negativos, cero, NaN, infinitos, cantidades repetidas o desordenadas, opciones repetidas/desconocidas, argumentos incompletos y enteros excesivos. También se altera la secuencia, la decisión, los momentos y los metadatos; se truncan o duplican filas y se sustituyen PNG por cabeceras falsas. Los casos semánticos recalculan la huella para impedir que SHA-256 oculte una verificación insuficiente.")
    texto("Se encontró y corrigió un desbordamiento de conversión en la CLI Java: un N mayor que int producía una excepción interna. Ahora se valida en long antes de convertir. Se corrigió asimismo una expectativa de prueba demasiado estricta para math.cbrt en Python: la referencia matemática se contrasta con tolerancia de una ULP; los resultados calculados no se modifican ni redondean. La propuesta cúbica no se usa en los tres escenarios de la entrega.")
    texto("Las salidas se construyen en una carpeta temporal antes de publicar sus archivos. Se prueba que un fallo durante la generación de gráficas conserva la corrida previa. Esto no garantiza una transacción atómica entre varios archivos si el disco falla durante los reemplazos; el manifiesto permitirá detectar una salida inconsistente.")
    texto("Alcance: los casos ejecutados no prueban resistencia a cualquier fallo del sistema. Los límites operativos evitan cantidades arbitrarias; no se certifica aleatoriedad, independencia, seguridad criptográfica ni ausencia de todos los errores posibles. Las extensiones de estrategias requieren demostrar sus nuevas cotas.")

    nueva()
    seccion("9. Bibliografía y procedencia")
    referencias = [
        ("[1]", "Guamán Q., José O. Guía de Actividades Práctico-Experimentales Nro. 009. Simulación, Computación, U2. Fechas: 26 y 27 de noviembre de 2026. Archivo local: ape_guia simulacion semana 9.pdf."),
        ("[2]", 'Peng, Roger D. Advanced Statistical Computing, sección 6.3: Rejection Sampling. <link href="https://bookdown.org/rdpeng/advstatcomp/rejection-sampling.html" color="#165c7d">Texto del autor</link>.'),
        ("[3]", 'SciPy. scipy.stats.beta: densidad, acumulada y momentos. <link href="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.beta.html" color="#165c7d">Documentación oficial</link>.'),
        ("[4]", 'SciPy. scipy.stats.kstest: contraste de distribuciones continuas y método exact. <link href="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.kstest.html" color="#165c7d">Documentación oficial</link>.'),
        ("[5]", 'Python Software Foundation. Floating-Point Arithmetic: Issues and Limitations. <link href="https://docs.python.org/3/tutorial/floatingpoint.html" color="#165c7d">Documentación oficial</link>.'),
        ("[6]", 'NumPy. numpy.histogram. <link href="https://numpy.org/doc/stable/reference/generated/numpy.histogram.html" color="#165c7d">Documentación oficial</link>. Matplotlib. pyplot.hist. <link href="https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.hist.html" color="#165c7d">Documentación oficial</link>.'),
        ("[7]", 'Python. venv. <link href="https://docs.python.org/3/library/venv.html" color="#165c7d">Documentación oficial</link>. Apache Maven. Getting Started Guide. <link href="https://maven.apache.org/guides/getting-started/" color="#165c7d">Documentación oficial</link>.'),
        ("[8]", "Proyecto APE09: código, notebook, pruebas, archivos CSV/JSON y gráficas generadas. Inspección y desarrollo asistidos por Codex. El estudiante debe revisar y comprender el trabajo antes de presentarlo."),
    ]
    for identificador, referencia in referencias:
        texto(identificador + " " + referencia)
    documento.append(p("Fuentes web consultadas el 27 de noviembre de 2026. Los resultados numéricos proceden de las ejecuciones locales, no de las fuentes bibliográficas. No se inventan resultados de diapositivas, firmas, aprobaciones docentes o enlaces de entrega.", "NotaAPE"))
    seccion("10. Anexos: ejecución y trazabilidad")
    texto("Desde 09APE: bash scripts/preparar.sh → bash scripts/ejecutar.sh → bash scripts/verificar.sh. La preparación instala Python y compila/prueba Java; la ejecución crea los datos; la verificación ejecuta QA, compara, ejecuta el notebook y actualiza este PDF. El README detalla las opciones de ejecución por separado [7].")
    texto("Requisitos: Python≥3.11; JDK≥21 y Maven. Durante la preparación se necesita conexión o dependencias previamente disponibles. El JAR terminado utiliza únicamente el JDK. NumPy, Matplotlib y SciPy se declaran en python/requirements.txt; el entorno comprobado se registra en requirements-lock.txt.")
    documento.append(p("Identificación de los candidatos usados en este informe:", "SubAPE"))
    for lenguaje, meta in (("Python", meta_py), ("Java", meta_jv)):
        texto(lenguaje + " · SHA-256 de candidatos.csv:<br/>" + meta["archivos"]["candidatos.csv"])
    texto("Las huellas de entorno.json y los parámetros están en resultados/comparacion/verificacion.json. Cada entorno.json contiene las huellas de CSV y PNG. El código de construcción del informe se conserva en scripts/generar_informe.py; no transcribe manualmente las tablas numéricas.")

    temporal = PDF.with_suffix(".tmp.pdf")
    doc = SimpleDocTemplate(str(temporal), pagesize=A4, rightMargin=54, leftMargin=54,
                            topMargin=105, bottomMargin=48,
                            title="APE 09 — Generación de variables aleatorias mediante aceptación-rechazo de Von Neumann",
                            author="Anderson Mateo Coello Jaramillo",
                            subject="Simulación, U2; práctica 009",
                            creator="Informe local APE 09 (ReportLab)")
    doc.build(documento, onFirstPage=encabezado, onLaterPages=encabezado)
    temporal.replace(PDF)
    evidencia = {"pdf": PDF.name, "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
                 "pruebas_python": py["ejecutadas"], "pruebas_java": jv["tests"],
                 "candidatos_por_lenguaje": verificacion["candidatos_por_lenguaje"],
                 "paginas": doc.page,
                 "plantilla": "APE08-CoelloAnderson-U2-Simulacion.pdf",
                 "logo_sha256": hashlib.sha256(LOGO.read_bytes()).hexdigest()}
    (BASE / "resultados/revision/informe.json").write_text(json.dumps(evidencia, indent=2) + "\n")
    print(f"Informe generado desde resultados verificados: {PDF}")


if __name__ == "__main__":
    try:
        generar()
    except (ValueError, OSError, KeyError) as error:
        print(f"No se pudo generar el informe: {error}", file=sys.stderr)
        raise SystemExit(2)
