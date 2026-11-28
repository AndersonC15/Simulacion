# APE 09 — Aceptación-rechazo de Von Neumann

**Anderson Mateo Coello Jaramillo · Simulación · Quinto ciclo · Unidad 2.**

El proyecto implementa la práctica en **Python y Java**, con MVC, POO, estrategias para las distribuciones e inyección de dependencias. Ambos programas generan candidatos, deciden cuáles aceptar y exportan CSV, estadísticas y gráficas PNG.

- [Informe académico](APE09-CoelloAnderson-U2-Simulacion.pdf): utiliza la plantilla del APE08, con el logo UNL, encabezado institucional, tabla de identificación, tipografía Times y secciones académicas. Incluye el fundamento, resultados, gráficas, ocho preguntas de control y bibliografía.
- [Guía original](ape_guia%20simulacion%20semana%209.pdf): enunciado de la práctica del **26 y 27 de noviembre de 2026**.
- [Notebook](notebooks/APE09.ipynb): explicación ejecutable que reutiliza el modelo Python.

## 1. Cómo ejecutar el proyecto

Todos los comandos de este README se ejecutan **dentro de `09APE`**. Si tu terminal está en `02Unidad`, entra primero:

```bash
cd 09APE
```

### Primera ejecución o después de eliminar el entorno

```bash
bash scripts/preparar.sh
bash scripts/ejecutar.sh
```

`preparar.sh` crea `.venv`, instala las dependencias de Python y el paquete local y compila/prueba Java. La primera preparación necesita conexión para descargar las dependencias que no estén disponibles en caché.

`ejecutar.sh` compila el JAR, ejecuta los experimentos Python y Java y compara sus resultados. Al terminar, muestra las tablas por consola y guarda los archivos en `resultados/`.

### Ejecuciones siguientes

Si ya preparaste el entorno y conservas `.venv`, basta ejecutar:

```bash
bash scripts/ejecutar.sh
```

El script recompila Java, por lo que también reconstruye `java/target` si lo eliminaste. No necesitas activar manualmente el entorno virtual: los scripts utilizan `.venv/bin/python`.

### Pruebas completas y actualización del informe

Después de ejecutar los experimentos:

```bash
bash scripts/verificar.sh
```

Este paso ejecuta las pruebas Java y Python, verifica los archivos de ambos lenguajes, ejecuta el notebook y **regenera el PDF del informe**. Para obtener únicamente los resultados de la simulación, basta `ejecutar.sh`; `verificar.sh` añade la revisión completa y el documento actualizado.

Los scripts se detienen si un paso falla. Los registros se guardan en `resultados/revision/`. También puedes invocarlos mediante una ruta absoluta porque resuelven la ubicación de `09APE` desde el propio script.

## 2. Requisitos

| Herramienta | Requisito | Uso |
|---|---|---|
| Sistema | Linux con Bash para los scripts incluidos | Preparación, ejecución y verificación |
| Python | 3.11 o superior, con `venv` y `pip` | Programa Python, comparación, notebook e informe |
| Java | JDK 21 o superior, con `java` y `javac` | Compilación y ejecución Java |
| Maven | Comando `mvn` disponible | Gestionar la compilación y las pruebas Java |

Puedes revisar las herramientas antes de preparar:

```bash
python3 --version
java -version
javac -version
mvn -version
```

Las dependencias Python están en [python/requirements.txt](python/requirements.txt): NumPy, Matplotlib y SciPy para cálculo de referencia y presentación; ReportLab para el PDF; bibliotecas de Jupyter para ejecutar el notebook; y setuptools para instalar el paquete. El modelo matemático utiliza la biblioteca estándar.

[python/requirements-lock.txt](python/requirements-lock.txt) conserva las versiones exactas verificadas con Python 3.14.4. Puede instalarse en lugar de `requirements.txt` con un intérprete compatible. El archivo general permite resolver dependencias para otras versiones admitidas de Python.

[java/pom.xml](java/pom.xml) configura Java con `release=21`, el JAR ejecutable y JUnit 5.12.2 para pruebas. El JAR terminado utiliza solamente el JDK: **Java genera sus propios CSV y PNG mediante Java2D y funciona sin Python**.

## 3. Ejecutar cada lenguaje por separado

### Python

Después de preparar el proyecto:

```bash
.venv/bin/python -m ape09
.venv/bin/python -m ape09 --help
```

La primera orden utiliza los parámetros de la guía y guarda la salida en `resultados/python`. La segunda muestra la ayuda. También se instala el comando `.venv/bin/ape09`.

Para preparar solamente Python:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r python/requirements.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps -e ./python
```

### Java

```bash
mvn -B -ntp -f java/pom.xml verify
java -Djava.awt.headless=true -jar java/target/ape09.jar
java -jar java/target/ape09.jar --help
```

La compilación genera `java/target/ape09.jar`. Su ejecución principal guarda los archivos en `resultados/java`. La opción `headless` permite dibujar sin una pantalla gráfica. Desde un IDE, abre `java/pom.xml`, selecciona JDK 21 o superior y ejecuta `ec.edu.simulacion.ape09.App`.

### Ejemplo con otros parámetros y comparación

```bash
.venv/bin/python -m ape09 --semilla 321 --cantidades 100,500,1000 --salida "resultados/demo python"

java -Djava.awt.headless=true -jar java/target/ape09.jar \
  --semilla 321 --cantidades 100,500,1000 --salida "resultados/demo java"

.venv/bin/python -m ape09.comparacion \
  --python "resultados/demo python" --java "resultados/demo java" --salida resultados/demo_comparacion
```

Los dos programas deben utilizar la misma semilla y las mismas cantidades para comparar sus candidatos. Las carpetas con espacios se escriben entre comillas. La salida del comparador debe estar separada de las carpetas de entrada.

## 4. Parámetros disponibles

| Opción | Valor predeterminado | Validación |
|---|---|---|
| `--semilla` | `123457` | Entero decimal entre 1 y 2147483646 |
| `--cantidades` | `1000,5000,10000` | De 1 a 8 N distintos, crecientes y positivos; cada N y su suma deben ser como máximo 100000 |
| `--salida` | `resultados/python` o `resultados/java` | Ruta no vacía, relativa al directorio actual o absoluta |
| `--help` | — | Mostrar ayuda y terminar |

Se utiliza la forma `--opcion VALOR`. Los programas rechazan opciones repetidas o desconocidas y parámetros fuera de los límites; los errores de entrada o escritura terminan con código 2 y un mensaje. Los límites de cantidad son decisiones operativas del proyecto.

**Los archivos de salida con el mismo nombre se reemplazan.** Usa `--salida` para conservar otras corridas. El informe interpreta la configuración predeterminada: su generador exige semilla 123457 y N=1000,5000,10000 para mantener coherencia entre los datos y el análisis escrito.

## 5. Qué experimentos realiza

La guía pide **N candidatos**. Cada candidato puede aceptarse o rechazarse; se ejecutan exactamente N intentos y se verifica `aceptados + rechazados = N`.

| Escenario | Objetivo f(x) | Propuesta g(x) | M | Criterio de aceptación | Eficiencia teórica exacta |
|---|---|---|---|---|---|
| Principal | 2x | 1 | 2 | U≤X | 50 % |
| Complementaria de la guía | 3x² | 1 | 3 | U≤X² | 100/3 % |
| Comparación de propuesta, ampliación | 3x² | 2x | 3/2 | U≤X | 200/3 % |

El soporte es [0,1]. Los tres escenarios se ejecutan para N=1000,5000,10000: nueve corridas y **48000 candidatos por lenguaje**. La propuesta alternativa permite analizar cómo cambia la eficiencia al conservar el mismo objetivo cuadrático.

El algoritmo aplica el cociente general `f(X)/(M g(X))`. Para generar la propuesta 2x utiliza `X=√V`; después decide la aceptación con otro uniforme U. No se sustituye el rechazo por un generador beta de biblioteca.

Se conserva MINSTD de APE08:

```text
S(k+1) = (16807 × S(k)) mod 2147483647
Uniforme(k+1) = S(k+1) / 2147483647
```

Se reinicia la semilla en cada escenario y N. Cada candidato consume dos uniformes consecutivos: V para la propuesta y U para decidir. Por ello, las corridas con mayor N prolongan las anteriores y los escenarios comparten uniformes; no son réplicas independientes. Esta decisión se registra en `entorno.json`.

Los momentos se calculan solo sobre aceptados mediante Welford. La varianza descriptiva usa divisor NA (`ddof=0`). Una muestra sin aceptados tiene momentos vacíos; con un aceptado, la varianza descriptiva es cero. Los histogramas utilizan treinta intervalos y densidad normalizada.

## 6. Dónde ver los resultados

| Ubicación | Contenido |
|---|---|
| `resultados/python/` | Candidatos, resumen, metadatos y cuatro PNG de Python |
| `resultados/java/` | Los mismos tipos de archivos, producidos de forma autónoma por Java |
| `resultados/comparacion/tabla_guia.csv` | Tabla principal para ambos lenguajes |
| `resultados/comparacion/resumen_ambos.csv` | Resúmenes completos de las dieciocho corridas |
| `resultados/comparacion/diagnostico.csv` | Diagnóstico KS y error estándar bajo el modelo IID |
| `resultados/comparacion/verificacion.json` | Parámetros, cantidades comprobadas, diferencias y tolerancias |
| `resultados/revision/` | Registros de compilación/pruebas y notebook ejecutado |
| `APE09-CoelloAnderson-U2-Simulacion.pdf` | Informe académico entregable |

Cada carpeta de lenguaje contiene:

- `candidatos.csv`: escenario, N, índice, V, X, U, razón y decisión 0/1.
- `resumen.csv`: aceptados, rechazados, eficiencia, teoría, diferencia en puntos porcentuales y momentos.
- `entorno.json`: lenguaje, versión, parámetros, reinicio y huellas SHA-256 de los archivos.
- `lineal_uniforme.png`, `cuadratica_uniforme.png`, `cuadratica_lineal.png`: diagramas de aceptados/rechazados e histogramas con curvas para cada N.
- `eficiencia.png`: comparación de aceptación experimental y teórica.

**Las gráficas se guardan como archivos; el programa no abre ventanas.** Puedes abrir los PNG desde el explorador de archivos o tu editor.

En la configuración principal verificada, N=10000 produjo:

| Objetivo / propuesta | Aceptados | Rechazados | Eficiencia (%) |
|---|---|---|---|
| 2x / uniforme | 5023 | 4977 | 50.23 |
| 3x² / uniforme | 3397 | 6603 | 33.97 |
| 3x² / lineal | 6639 | 3361 | 66.39 |

Fuente: los CSV generados por ambos programas. La comparación de los 48000 candidatos por lenguaje obtuvo diferencia numérica máxima `0.0` en esta configuración.

Los datos de consola, CSV, JSON e informe conservan la representación que permite recuperar el mismo float/double, sin limitar artificialmente los decimales. Se utiliza doble precisión IEEE 754; los resultados periódicos teóricos también se indican como fracciones exactas. Las etiquetas de ejes son referencias visuales.

El diagnóstico KS conserva p<0.05 para los tres escenarios con N=1000 y p>0.05 con N=5000 y N=10000 en la secuencia utilizada. Es un análisis exploratorio con supuesto IID, no una certificación del generador; sus resultados completos se explican en el informe.

## 7. Pruebas, notebook e informe

La suite incluye **33 pruebas Python y 17 JUnit**, sin omisiones en la ejecución comprobada. Prueba decisiones de frontera, semillas extremas, entradas inválidas, muestras vacías, rutas con espacios, fallos de escritura, alteración de candidatos/resúmenes/metadatos y PNG corruptos. La prueba de carga genera y compara 300000 candidatos por lenguaje con N=100000 por escenario.

Para ejecutar solo las pruebas:

```bash
mvn -B -ntp -f java/pom.xml verify
.venv/bin/python scripts/verificar_python.py
```

Para comparar de nuevo los resultados principales:

```bash
.venv/bin/python -m ape09.comparacion
```

El comparador reconstruye MINSTD, verifica todas las filas y decisiones y recalcula momentos con NumPy. SciPy proporciona referencias beta y el diagnóstico KS. También comprueba las huellas y decodifica los PNG completos. Exige igualdad de V, U y decisiones; admite `rtol=4e-15, atol=0` para X/razón y `rtol=2e-12, atol=2e-15` para momentos.

Para ejecutar el notebook y regenerar el informe, después de los experimentos y las pruebas:

```bash
.venv/bin/python scripts/verificar_notebook.py
.venv/bin/python scripts/generar_informe.py
```

Puedes abrir el notebook en VS Code/Jupyter seleccionando el intérprete de `.venv` de **09APE**. Su salida se guarda en `resultados/notebook`. El verificador automático utiliza un kernel local y registra su configuración en `.cache`, sin instalar kernels globales.

El generador del PDF lee los CSV auditados y las evidencias de pruebas y notebook. Usa la plantilla del APE08 y el logo original extraído de ese PDF, conservado en `scripts/recursos/logo_unl.png`. **Conserva este recurso para regenerar el informe.** No es necesario tener la carpeta APE08 junto al proyecto durante la ejecución. Se usa Times New Roman si está disponible y Times del PDF como alternativa.

## 8. Estructura y archivos regenerables

```text
09APE/
├── README.md
├── ape_guia simulacion semana 9.pdf
├── APE09-CoelloAnderson-U2-Simulacion.pdf
├── python/
│   ├── pyproject.toml, requirements.txt, requirements-lock.txt
│   ├── src/ape09/                 # Modelo, vista, controlador, CLI y comparación
│   └── tests/
├── java/
│   ├── pom.xml
│   └── src/{main,test}/java/ec/edu/simulacion/ape09/
├── notebooks/APE09.ipynb
├── scripts/
│   ├── preparar.sh, ejecutar.sh, verificar.sh
│   ├── verificar_python.py, verificar_notebook.py, generar_informe.py
│   └── recursos/logo_unl.png
└── resultados/                    # Se genera al ejecutar
```

El modelo calcula y valida; la vista presenta/exporta; el controlador coordina las dependencias recibidas; la CLI construye los objetos. `FuenteUniforme`, `Densidad`, `Propuesta` y `Vista` separan contratos para aplicar las estrategias y probarlas de forma controlada. El modelo no importa vistas ni controladores.

Puedes reconstruir los siguientes directorios si los eliminas:

| Directorio | Cómo se reconstruye |
|---|---|
| `.venv/` | `bash scripts/preparar.sh` |
| `java/target/` | `bash scripts/ejecutar.sh` o `mvn -f java/pom.xml verify` |
| `.cache/` | Se crea según lo necesiten Matplotlib, pip o Jupyter |
| `resultados/` | `ejecutar.sh` genera simulaciones; `verificar.sh` añade evidencias y notebook |
| `__pycache__/` | Python lo crea al importar los módulos |

Estos directorios están excluidos de Git. Para reconstruir el proyecto conserva el código fuente, los archivos de dependencias, los scripts, el notebook y el recurso del logo. La guía es la fuente académica y el PDF es el entregable. El análisis y las respuestas están en el informe; las instrucciones de uso están en este README.

## 9. Problemas frecuentes

- **`No module named ape09`:** ejecuta `preparar.sh` y utiliza `.venv/bin/python`.
- **No se encuentra requirements:** dentro de `09APE`, el archivo es `python/requirements.txt`.
- **`release version 21 not supported`:** configura Maven con JDK 21 o superior y comprueba `mvn -version`.
- **Faltan CSV o metadatos:** ejecuta primero `bash scripts/ejecutar.sh`.
- **Faltan evidencias para el informe:** ejecuta `bash scripts/verificar.sh` después de generar las simulaciones.
- **Error de huella o parámetros distintos:** vuelve a ejecutar ambos programas con los mismos parámetros y sin editar los CSV.
- **Jupyter no puede iniciar el kernel:** necesita comunicación local entre cliente y kernel; revisa las restricciones del entorno.
- **No se puede escribir la salida:** comprueba que la ruta corresponda a una carpeta y tengas permisos de escritura.

Los scripts se comprobaron en Linux. Las tablas y la bibliografía del informe proceden de la guía, las referencias técnicas enlazadas y las ejecuciones locales. El estudiante debe revisar y comprender el desarrollo antes de presentarlo.
