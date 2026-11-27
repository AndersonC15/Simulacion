# APE 08 — Generación de variables aleatorias mediante Transformada Inversa

**Anderson Mateo Coello Jaramillo · Simulación · Quinto ciclo · Unidad 2.**

Práctica de **Simulación, quinto ciclo de Computación**. Implementé el mismo experimento en **Python y Java**: generar 10 000 uniformes U(0,1), aplicar la Transformada Inversa para obtener muestras exponenciales con **λ = 0.5, 1 y 2**, y comparar sus histogramas, medias y varianzas con los valores teóricos.

Organicé ambos programas con **MVC y POO**. Utilicé **Strategy** para separar las distribuciones Uniforme y Exponencial del experimento que transforma las observaciones.

## Informe de la práctica

El informe está en [APE08-CoelloAnderson-U2-Simulacion.pdf](APE08-CoelloAnderson-U2-Simulacion.pdf). Sigue el formato de los informes anteriores: encabezado institucional, identificación, objetivos, materiales, herramientas, metodología, resultados, siete preguntas de control, conclusiones, bibliografía y anexos.

La fuente de los requisitos y de los datos académicos es la [guía original de la práctica 008](ape_guia%20simulacion%20semana%208%20%28Repaired%29.pdf). Las fechas de la práctica son **19 y 20 de noviembre de 2026**.

El PDF es un documento entregable conservado en la raíz de `08APE`. Los scripts actuales generan y verifican los experimentos; **no reconstruyen ni actualizan el informe PDF**. Si cambio los parámetros o el contenido del proyecto, debo revisar el informe por separado.

## Requisitos

- Linux y Bash para los scripts incluidos.
- **Python 3.11 o superior**, con `venv` y `pip`.
- **JDK 21 o superior**, con `java` y `javac`, y **Maven**. El proyecto compila con `release=21`.
- Conexión para descargar dependencias durante la preparación, si no están disponibles localmente.

Python utiliza NumPy y Pandas para verificar y consolidar los datos, y Matplotlib para las gráficas. Java calcula sus muestras y genera sus PNG mediante Java2D, sin ejecutar Python. JUnit se utiliza solamente en las pruebas. Ambos programas guardan las gráficas sin abrir ventanas.

## Preparar y ejecutar todo

Desde la raíz del repositorio, entro en la práctica:

```bash
cd 02Unidad/08APE
```

Si ya estoy en `08APE`, ejecuto directamente:

```bash
bash scripts/preparar.sh
bash scripts/ejecutar.sh
bash scripts/verificar.sh
```

La preparación crea `.venv`, instala las bibliotecas y el paquete editable y compila/prueba Java.
La ejecución genera muestras y gráficas de ambos lenguajes y construye las tablas comparativas.
La verificación ejecuta JUnit, unittest y la comparación de los resultados principales.
Los scripts resuelven la carpeta desde su ubicación, por lo que también admiten rutas absolutas.

En una copia recién descargada sigo el orden **preparar → ejecutar → verificar**. La verificación necesita los archivos principales de `resultados/`, que no se incluyen en Git.

Los resultados con los mismos nombres se reemplazan. Para conservar otra corrida, utilizo
`--salida` en los comandos individuales. `.venv`, `java/target`, `.cache` y `resultados` están
excluidos de Git y se reconstruyen con esos comandos; el informe PDF está fuera de resultados.

## Ejecutar Python por separado

```bash
.venv/bin/python -m ape08 --salida resultados/demo_python
.venv/bin/python -m ape08 --help
```

También se puede activar el entorno:

```bash
source .venv/bin/activate
python -m ape08 --semilla 123457 --cantidad 10000 --tasas 0.5,1,2 --salida resultados/demo_python
deactivate
```

Para utilizar la salida principal, ejecuto `.venv/bin/python -m ape08` sin opciones. Se instala además el comando `.venv/bin/ape08`. Para preparar únicamente Python desde `08APE`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r python/requirements.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps -e ./python
```

El archivo de dependencias está en **`python/requirements.txt`**, no en la raíz de `08APE`. `setuptools` permite instalar el paquete.
[requirements-lock.txt](python/requirements-lock.txt) registra las versiones exactas comprobadas
en Python 3.14.4. Para reproducirlas, se puede instalar ese archivo en lugar de `requirements.txt`.
En otros intérpretes, las restricciones mínimas permiten resolver versiones compatibles.

## Ejecutar Java por separado

```bash
mvn -B -ntp -f java/pom.xml verify
java -Djava.awt.headless=true -jar java/target/ape08.jar --salida resultados/demo_java
java -jar java/target/ape08.jar --help
```

Ejemplo equivalente al anterior de Python:

```bash
java -Djava.awt.headless=true -jar java/target/ape08.jar \
  --semilla 123457 --cantidad 10000 --tasas 0.5,1,2 --salida resultados/demo_java
```

Java genera sus propios CSV, metadatos y gráficas PNG mediante Java2D. El JAR usa solo el JDK
durante la ejecución y funciona sin Python. JUnit es exclusivo de las pruebas.
Sin opciones, el JAR guarda la corrida principal en `resultados/java`. Desde un IDE, abro `java/pom.xml` con JDK 21 o superior y ejecuto `ec.edu.simulacion.ape08.App`.

## Opciones compartidas

| Opción | Predeterminado | Validación |
|---|---|---|
| `--semilla` | `123457` | Entero entre 1 y 2147483646 |
| `--cantidad` | `10000` | Entero entre 2 y 1 000 000 |
| `--tasas` | `0.5,1.0,2.0` | De una a diez tasas distintas, finitas y positivas |
| `--salida` | `resultados/python` o `resultados/java` | Ruta relativa al directorio actual o absoluta |

Los límites de cantidad y número de tasas son decisiones operativas. También se rechazan tasas
cuyos momentos teóricos o transformaciones no sean representables en doble precisión.
Las entradas inválidas terminan con código 2 y un mensaje. La configuración principal coincide
con N y tasas de la guía. Cambiar opciones permite experimentar; el PDF conservado interpreta exclusivamente los parámetros principales y no se actualiza al ejecutar los programas.

## Parámetros y decisiones del experimento

Utilicé el generador congruencial lineal multiplicativo **MINSTD**, conservando de APE 07 los parámetros `a=16807`, `c=0`, `m=2147483647` y la semilla `123457`:

```text
S(k+1) = 16807 · S(k) mod 2147483647
U(k+1) = S(k+1) / 2147483647
X(λ) = −ln(1 − U) / λ
```

El generador y la semilla son decisiones del proyecto; la guía 08 no fija sus valores.
La primera salida corresponde a S1. Las semillas admitidas evitan U = 0 y U = 1;
una fuente que produzca esos extremos se rechaza. No se utiliza `random.exponential`,
`numpy.random.exponential` ni un equivalente Java para sustituir la transformación.

La implementación usa `math.log1p(-u)` y `Math.log1p(-u)`, que calculan `ln(1−u)` con buena
precisión cerca de cero. λ es **tasa**; el tiempo medio o escala es **1/λ**.

Se genera **una sola muestra de 10 000 U**, compartida por las tres tasas, como indica
el pseudocódigo de la guía. Esto produce 30 000 valores X y consume 10 000 estados LCG.
No son tres muestras independientes: `X(0.5) = 2X(1) = 4X(2)`.

| Distribución | Media teórica | Varianza teórica |
|---|---:|---:|
| Uniforme U(0,1) | 0.5 | 1/12 |
| Exponencial λ = 0.5 | 2 | 4 |
| Exponencial λ = 1 | 1 | 1 |
| Exponencial λ = 2 | 0.5 | 0.25 |

La media y varianza se calculan mediante Welford. Se elige varianza descriptiva con **divisor N**
(`ddof=0`), pues la guía no precisa el divisor. El error porcentual es
`100 × |experimental/teórico − 1|`. Los histogramas usan 40 intervalos y densidad normalizada;
la comparación de tasas conserva los mismos límites en los ejes X e Y.

## Resultados obtenidos

Valores exportados con N = 10 000 y semilla 123457, coincidentes en ambos resúmenes. Se conservan los decimales de los CSV:

| Distribución | Media experimental | Varianza experimental |
|---|---:|---:|
| Uniforme | 0.501289375803053 | 0.0835764968577711 |
| Exponencial λ = 0.5 | 2.0127954870632134 | 4.063892404546688 |
| Exponencial λ = 1 | 1.0063977435316067 | 1.015973101136672 |
| Exponencial λ = 2 | 0.5031988717658034 | 0.253993275284168 |

| Distribución | Error de la media (%) | Error de la varianza (%) |
|---|---:|---:|
| Uniforme | 0.2578751606105989 | 0.2917962293253362 |
| Cada exponencial de la configuración principal | 0.6397743531606714 | 1.597310113667194 |

Fuente: `resultados/python/resumen.csv` y `resultados/java/resumen.csv`.

Los errores relativos coinciden entre tasas por el escalado de las mismas U. La similitud con la
teoría es una comparación descriptiva de esta muestra, y no demuestra independencia o aleatoriedad
perfecta del LCG. No se garantiza que aumentar N reduzca cada error en cada corrida.

## Salidas y comparación completa

| Archivo | Contenido |
|---|---|
| `resultados/{python,java}/muestras.csv` | Todas las observaciones: `i,estado,u,x_0,x_1,x_2`; X sigue el orden de tasas del JSON |
| `.../resumen.csv` | Media, varianza, teoría y errores porcentuales, incluida la uniforme |
| `.../entorno.json` | Lenguaje, versión, parámetros, tasas, divisor y huella SHA-256 del CSV |
| `.../uniformes.png` | Histograma uniforme con referencia f(u)=1 |
| `.../exponencial.png` | Histograma de la primera tasa y su densidad teórica |
| `.../comparacion_lambdas.png` | Histogramas y curvas para todas las tasas, con escalas compartidas |
| `resultados/comparacion/tabla_guia.csv` | Tabla de la guía completada para ambos lenguajes |
| `.../resumen_ambos.csv` | Todas las estadísticas de ambos programas |
| `.../primeros10.csv` | Primeras diez observaciones, también mostradas por consola |
| `.../verificacion.json` | Cantidades verificadas, diferencias y tolerancias |
| `resultados/revision/*.log` | Compilación, ejecución y pruebas |
| `APE08-CoelloAnderson-U2-Simulacion.pdf` | Informe académico entregable con identificación, método, resultados y respuestas; se revisa por separado |

Para comparar otra ejecución de ambos lenguajes:

```bash
.venv/bin/python -m ape08.comparacion \
  --python resultados/demo_python --java resultados/demo_java --salida resultados/demo_comparacion
```

La comparación comprueba **todas las filas**: huella, cantidad, índices, recurrencia, normalización,
intervalo de U, cada X, parámetros y resúmenes. Recalcula medias y varianzas con NumPy a partir de
los archivos. Exige igualdad de estados y U; admite `rtol=2e-12`, `atol=0` para X, y `rtol=1e-10`,
`atol=1e-11` para estadísticas. Las diferencias permitidas cubren redondeo entre bibliotecas,
no errores de muestreo. Para la configuración principal verificó 10 000 filas y 30 000 X por lenguaje;
la mayor diferencia absoluta entre X fue `1.1102230246251565e-16`.

Para volver a comparar solamente los resultados principales, ejecuto `.venv/bin/python -m ape08.comparacion` sin opciones. Las respuestas de control y el análisis del experimento están dentro del informe PDF.

## Arquitectura MVC, POO y patrón Strategy

```mermaid
flowchart LR
    CLI[Entrada y composición] --> C[ControladorExperimento]
    C --> E[Experimento]
    E --> F[FuenteUniforme]
    L[GeneradorLCG] -. implementa .-> F
    E --> D[Distribucion]
    U[Uniforme] -. implementa .-> D
    X[Exponencial] -. implementa .-> D
    E --> R[Resultado y Estadisticas]
    C --> V[Vista]
    V --> A[Consola, CSV, JSON y PNG]
```

| Capa | Python | Java | Responsabilidad |
|---|---|---|---|
| Modelo | `modelo.py` | paquete `modelo` | Parámetros, fuente, estrategias, transformación y estadísticas |
| Vista | `vista.py` | paquete `vista` | Presentación y exportación |
| Controlador | `controlador.py` | `ControladorExperimento.java` | Coordinar por dependencias recibidas |
| Composición | `__main__.py` | `App.java` | Leer argumentos y construir objetos |
| Verificación | `comparacion.py` | JAR real como productor | Comprobar archivos y equivalencia fuera del modelo |

**Strategy** se aplica a `Distribucion`: Uniforme y Exponencial ofrecen inversa, densidad y momentos
mediante el mismo contrato. El experimento recibe las estrategias, sin decidir fórmulas con un `if`
por distribución. `FuenteUniforme` permite inyectar un generador o una fuente controlada en pruebas.
El punto de entrada construye las dependencias. Python utiliza `dataclass` y `Protocol`; Java,
interfaces, `record` y clases con estado encapsulado. El modelo no importa vistas ni controladores.

## Estructura del código

```text
08APE/
├── ape_guia simulacion semana 8 (Repaired).pdf
├── APE08-CoelloAnderson-U2-Simulacion.pdf
├── README.md
├── python/
│   ├── pyproject.toml, requirements.txt, requirements-lock.txt
│   ├── src/ape08/{modelo,vista,controlador,comparacion,__main__}.py
│   └── tests/{test_modelo,test_integracion}.py
├── java/
│   ├── pom.xml
│   └── src/{main,test}/java/ec/edu/simulacion/ape08/
├── scripts/{preparar,ejecutar,verificar}.sh
└── resultados/                 # Regenerable, excluido de Git
```

## Pruebas, alcance y errores frecuentes

```bash
bash scripts/verificar.sh
```

Se comprobaron **10 pruebas JUnit y 14 pruebas Python**, que incluyen estados MINSTD conocidos,
cuantiles, estabilidad cerca de cero, datos con varianza calculable a mano, rangos inválidos,
reproducibilidad, escalado por λ, ejecución real de ambos programas con otros parámetros y rutas
con espacios, y rechazo de muestras o estadísticas manipuladas. La integración requiere el JAR;
si falta, falla y no se presenta como una prueba omitida exitosa.

La integración ejecuta ambos programas con 257 observaciones, semilla 321 y tasas 0.25, 1 y 3, utilizando una ruta con espacios. Para ejecutar solamente las pruebas, después de preparar el entorno:

```bash
mvn -B -ntp -f java/pom.xml verify
.venv/bin/python -m unittest discover -s python/tests -v
```

La verificación respalda la configuración principal y los casos ejecutados. Quedan limitaciones conocidas: la comprobación automática de PNG solo revisa su cabecera; la tolerancia absoluta de las estadísticas puede admitir errores cuando los momentos son muy pequeños; y tasas extremas, como `1e-153`, pueden desbordar la acumulación de varianza. Python acepta la última opción repetida y Java la rechaza. Estos casos no se presentan como corregidos ni como cubiertos por una garantía general de funcionamiento.

- `No module named ape08`: prepara el proyecto y usa el intérprete de `.venv`.
- `Could not open requirements file`: desde `08APE`, utiliza `-r python/requirements.txt`.
- Falta `muestras.csv`: ejecuta ambos experimentos antes de comparar.
- `release version 21 not supported`: configura Maven con JDK 21 o superior; revisa `mvn -version`.
- Parámetros diferentes: ejecuta ambos programas con la misma semilla, cantidad y tasas en igual orden.
- Dependencias sin conexión: la instalación necesita los paquetes o un repositorio local de wheels.
  Una vez preparado, los experimentos y verificaciones no utilizan servicios externos.
- No aparecen ventanas: las gráficas se guardan como PNG; se abren con un visor de imágenes.

## Enlaces y procedencia

- [Repositorio de la práctica en GitHub](https://github.com/AndersonC15/Simulacion/tree/main/02Unidad/08APE).
- [Informe académico](APE08-CoelloAnderson-U2-Simulacion.pdf).
- [Guía original](ape_guia%20simulacion%20semana%208%20%28Repaired%29.pdf).

La guía cita las diapositivas de la semana 8, que no están disponibles en esta carpeta. El contenido se sustenta en la guía, el código y los resultados comprobados.

Codex inspeccionó la guía y las APE anteriores, implementó esta solución y ejecutó las comprobaciones
descritas. Las conclusiones numéricas proceden de los archivos generados. El estudiante debe revisar
y comprender el desarrollo antes de presentarlo. No se atribuye contenido a diapositivas no disponibles
ni se inventan enlaces de entrega, videos o requisitos docentes.
