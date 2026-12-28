# APE 06 — Validación estadística de números pseudoaleatorios

Práctica de Simulación que implementa un generador congruencial lineal (LCG) y aplica pruebas estadísticas a sus secuencias. Incluye versiones independientes en Python y Java, una comparación entre sus resultados y un benchmark para estimar π.

El informe académico para la entrega está en [APE06-CoelloAnderson-U2-Simulacion.pdf](APE06-CoelloAnderson-U2-Simulacion.pdf). La ejecución también genera un informe técnico con resultados actuales en `resultados/comparacion/informe.pdf`.

## Qué hace el proyecto

Para cada generador configurado, el programa produce una secuencia y calcula estadísticas descriptivas. Luego ejecuta:

- **Chi-cuadrado**, para comparar las frecuencias observadas con las esperadas en diez intervalos.
- **Kolmogorov–Smirnov**, para comparar la distribución empírica con la uniforme.
- **Rachas**, para analizar la secuencia respecto a su mediana.
- **Estimación Monte Carlo de π**, mediante puntos dentro y fuera de un cuarto de círculo, y registra los tiempos medidos.

Las pruebas no demuestran por sí solas que una secuencia sea completamente aleatoria o independiente. No rechazar una hipótesis nula tampoco prueba esas propiedades.

Python y Java leen los mismos parámetros de `config/generadores.csv`. La comparación comprueba las secuencias, estadísticas, decisiones de las pruebas y resultados del benchmark. El modelo implementa los cálculos; el controlador coordina la ejecución; las vistas presentan y guardan los resultados. Las pruebas estadísticas usan una interfaz común para poder incorporarlas al servicio de simulación.

## Requisitos

- **Python 3.12 o superior**, con `venv` y `pip`.
- **Maven**.
- **JDK 25 o superior** para compilar Java. El proyecto configura `maven.compiler.release=25`.
- Bash, una terminal y conexión a Internet la primera vez que falten dependencias.

Los scripts están preparados para Bash en Linux. En macOS, usa Bash y ten instalado un JDK 25 o superior. El instalador automático de Temurin contempla Linux. En Windows, ejecuta el proyecto desde WSL 2 con Bash y las herramientas instaladas dentro de WSL; los scripts no tienen una versión nativa de PowerShell.

Si no se encuentra un JDK compatible, `scripts/preparar.sh` descarga Eclipse Temurin en `06APE/.tools/jdk-25` y valida el SHA-256 publicado por Adoptium. Esa carpeta es local y está excluida de Git; no se cambia la instalación global de Java. También se puede indicar un JDK instalado con `APE_JDK`.

## Preparar, ejecutar y verificar todo

Abre una terminal en la carpeta `06APE` y ejecuta los comandos **en orden**:

```bash
bash scripts/preparar.sh
bash scripts/ejecutar_todo.sh
bash scripts/verificar.sh
```

También puedes detener la secuencia ante el primer error usando `&&`:

```bash
bash scripts/preparar.sh && bash scripts/ejecutar_todo.sh && bash scripts/verificar.sh
```

Qué hace cada script:

1. **`preparar.sh`** comprueba Python, Java y Maven; selecciona o instala el JDK compatible; crea `python/.venv`; instala las dependencias de Python y el paquete; y ejecuta `mvn verify` para compilar Java y correr sus pruebas.
2. **`ejecutar_todo.sh`** ejecuta la validación estadística y el benchmark en Python y Java, compara ambos resultados y genera el informe técnico en PDF y Markdown.
3. **`verificar.sh`** vuelve a ejecutar las pruebas Maven/JUnit y pytest, y compara los resultados existentes. Debe ejecutarse después de `ejecutar_todo.sh` para verificar la equivalencia de ambos lenguajes.

Los scripts localizan la carpeta del proyecto por su propia ubicación. Las rutas de configuración y salida de los comandos individuales, en cambio, se interpretan desde el directorio actual; para los ejemplos siguientes, ejecuta los comandos desde `06APE`.

## Ejecutar Python por separado

Después de preparar el proyecto:

```bash
python/.venv/bin/python -m ape06 ejecutar
python/.venv/bin/python -m ape06 benchmark
```

El primer comando realiza la validación estadística; el segundo estima π y mide los tiempos. Para ver las opciones:

```bash
python/.venv/bin/python -m ape06 --help
```

También puedes activar el entorno. En Bash:

```bash
source python/.venv/bin/activate
ape06 ejecutar
ape06 benchmark
deactivate
```

En fish, el archivo de activación tiene extensión `.fish`:

```fish
source python/.venv/bin/activate.fish
ape06 ejecutar
ape06 benchmark
deactivate
```

## Ejecutar Java por separado

Después de preparar el proyecto, desde `06APE`:

```bash
bash scripts/java.sh ejecutar
bash scripts/java.sh benchmark
```

`java.sh` ejecuta el JAR compilado y pasa sus argumentos al programa. Para mostrar la ayuda:

```bash
bash scripts/java.sh --help
```

El JAR está en `java/target/ape06.jar` e incluye las dependencias de ejecución. Java genera sus propios CSV, JSON y PNG; no necesita Python para correr.

## Configuración y opciones

La configuración inicial está en `config/generadores.csv`:

| Nombre | Semilla | a | c | m |
|---|---:|---:|---:|---:|
| `minstd` | 123457 | 16807 | 0 | 2147483647 |
| `glibc` | 1 | 1103515245 | 12345 | 4294967296 |
| `zx81` | 1 | 75 | 74 | 131073 |

Las opciones de `ejecutar` y `benchmark` son:

| Opción | Predeterminado | Descripción |
|---|---|---|
| `--config` | `config/generadores.csv` | Archivo CSV de parámetros LCG. |
| `--generadores` | `minstd,glibc,zx81` | Nombres a ejecutar, separados por comas. |
| `--salida` | `resultados/python` o `resultados/java` | Carpeta de resultados del programa. |
| `--n` | `10000` | Valores de cada muestra de validación; mínimo 50. |
| `--alfa` | `0.05` | Nivel de significancia; debe estar entre 0 y 1. |
| `--tamanos` | `1000,10000,100000,1000000` | Cantidades de puntos para estimar π. |
| `--repeticiones` | `5` | Mediciones por tamaño; mínimo 1. |

Ejemplo: ejecutar solo `minstd` y guardar los resultados en otra carpeta:

```bash
python/.venv/bin/python -m ape06 ejecutar \
  --generadores minstd --n 10000 --alfa 0.05 \
  --salida resultados/python_minstd

bash scripts/java.sh ejecutar \
  --generadores minstd --n 10000 --alfa 0.05 \
  --salida resultados/java_minstd
```

Para repetir con parámetros personalizados, agrega una fila al CSV con un nombre propio y selecciónala con `--generadores`. La semilla, `a` y `c` deben estar en el rango `0 <= valor < m`; `m` debe ser positivo y no mayor que `2^53`. Los comandos reemplazan archivos que tengan los mismos nombres en la carpeta de salida. Usa otra ruta en `--salida` si quieres conservar una ejecución anterior.

Si usas un JDK 25 o superior instalado fuera del proyecto, selecciona su carpeta raíz. En Bash, antes de ejecutar los scripts:

```bash
export APE_JDK="/ruta/al/jdk-25"
bash scripts/preparar.sh
```

En fish:

```fish
set -gx APE_JDK /ruta/al/jdk-25
bash scripts/preparar.sh
```

Mantén esa variable definida también al ejecutar los scripts Java y de verificación si el JDK no está en `PATH`.

## Comparar resultados y regenerar el informe técnico

Después de ejecutar la validación y el benchmark en **ambos lenguajes**, puedes correr solo el comparador:

```bash
python/.venv/bin/python -m ape06.controlador.entrega
```

Este comando verifica los resultados y crea `resultados/comparacion/informe.pdf` y `informe.md`. El comando instalado equivalente es `ape06-comparar`. El comparador acepta `--python`, `--java` y `--salida` para indicar otras carpetas.

## Resultados

La ejecución completa guarda los archivos en `resultados/`:

| Ruta | Contenido |
|---|---|
| `resultados/python/<generador>/` y `resultados/java/<generador>/` | Secuencia completa, datos ordenados para KS, frecuencias, análisis JSON e histogramas/gráficas PNG. |
| `resultados/{python,java}/resumen.csv` | Resultados de Chi-cuadrado, KS y rachas para cada generador. |
| `resultados/{python,java}/benchmark.csv` | Estimaciones de π, errores y medianas de tiempo. |
| `resultados/{python,java}/tiempos.csv` | Tiempos de cada repetición. |
| `resultados/comparacion/secuencia_*.csv` | Comparación fila por fila entre Python y Java. |
| `resultados/comparacion/tabla_guia.csv` | Comparación de estimaciones de π y tiempos. |
| `resultados/comparacion/verificacion.json` | Resumen de la verificación numérica. |
| `resultados/comparacion/informe.pdf` y `informe.md` | Informe técnico generado desde la ejecución. |
| `resultados/revision/` | Registros de Maven, pytest y comparación creados por `verificar.sh`. |

Los resultados y herramientas locales (`resultados/`, `.tools/`, el entorno Python y `java/target/`) están excluidos de Git. El código, configuración y documentación permanecen en el proyecto.

## Pruebas

Para ejecutar la verificación completa, primero genera resultados con `bash scripts/ejecutar_todo.sh` y luego ejecuta:

```bash
bash scripts/verificar.sh
```

También puedes correr cada suite por separado:

```bash
# Python
python/.venv/bin/python -m pytest -q python/tests

# Java
JAVA_HOME="$PWD/.tools/jdk-25" mvn -B -ntp -f java/pom.xml verify
```

El flujo verificado en este proyecto pasó **32 pruebas Python**, **19 pruebas JUnit** y comparó correctamente **30 000 valores** y **12 estimaciones de π**. Estos conteos describen la versión comprobada y pueden cambiar si se modifica la suite.

## Estructura

```text
06APE/
├── config/generadores.csv       # Configuraciones LCG
├── python/
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── src/ape06/               # Modelo, vistas, controladores e infraestructura
│   └── tests/
├── java/
│   ├── pom.xml
│   └── src/main, src/test/      # Aplicación y pruebas JUnit
├── scripts/                     # Preparación, ejecución, JDK y verificación
├── resultados/                  # Se genera al ejecutar; ignorado por Git
└── APE06-CoelloAnderson-U2-Simulacion.pdf
```

## Problemas frecuentes

- **`No module named ape06` o `ape06: command not found`:** ejecuta `bash scripts/preparar.sh` y usa `python/.venv/bin/python`, o activa el entorno con el comando correspondiente a tu shell.
- **`No se pudo preparar el JDK`:** comprueba la conexión a Internet. También puedes instalar JDK 25 o superior y definir `APE_JDK` con la ruta a su carpeta raíz.
- **`El JDK seleccionado no admite la version requerida`:** selecciona un JDK que incluya `javac` 25 o superior; un JRE no basta para compilar.
- **`Primero ejecuta ./scripts/preparar.sh`:** compila y prepara el proyecto antes de invocar `java.sh` o `ejecutar_todo.sh`.
- **La comparación informa archivos ausentes:** ejecuta primero `bash scripts/ejecutar_todo.sh` para crear resultados de ambos lenguajes.
- **La comparación detecta valores distintos:** no edites los CSV; repite la ejecución completa con la misma configuración y revisa `config/generadores.csv`.
- **No puede escribir resultados:** verifica que `06APE` permita escritura y que la ruta de `--salida` sea válida.
