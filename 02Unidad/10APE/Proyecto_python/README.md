# APE 10 en Python

## Requisitos

- Python 3.14 (versión usada en la ejecución comprobada).
- Acceso a Internet la primera vez que se instalan las dependencias.
- NumPy, SciPy, Pandas y Matplotlib; sus versiones están fijadas en `../requirements.txt`.

## Desde dónde ejecutar

Todos los comandos de esta guía se ejecutan desde `10APE/Proyecto_python`, que es la carpeta donde está este README.

Si estás en la raíz del repositorio, entra con:

```bash
cd 02Unidad/10APE/Proyecto_python
```

Si ya estás dentro de `02Unidad/10APE`, entra con:

```bash
cd Proyecto_python
```

En Windows PowerShell, usa `Set-Location .\02Unidad\10APE\Proyecto_python` desde la raíz del repositorio o `Set-Location .\Proyecto_python` desde `10APE`.

## Linux y macOS

Desde `10APE/Proyecto_python`, crea el entorno virtual e instala las dependencias:

```bash
python3 --version
python3 -m venv .venv
./.venv/bin/python -m pip install -r ../requirements.txt
```

Ejecuta el proyecto desde la misma carpeta:

```bash
./.venv/bin/python -m vista.main
```

Si ya existe el entorno `.venv` y las dependencias están instaladas, basta con ejecutar el último comando. Para generar, por ejemplo, 20 000 valores por distribución con otra semilla:

```bash
./.venv/bin/python -m vista.main --cantidad 20000 --semilla 2026
```

## Windows (PowerShell)

Desde `10APE/Proyecto_python`, crea el entorno virtual e instala las dependencias:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r ..\requirements.txt
```

Ejecuta el proyecto desde la misma carpeta:

```powershell
.\.venv\Scripts\python.exe -m vista.main
```

Para cambiar cantidad y semilla:

```powershell
.\.venv\Scripts\python.exe -m vista.main --cantidad 20000 --semilla 2026
```

## Parámetros y resultados

Por defecto se generan 10 000 valores aceptados por distribución con semilla 42. `--cantidad` admite de 2 a 1 000 000 y `--semilla` de 0 a 4 294 967 295. `--salida` permite cambiar la carpeta de resultados; la ruta relativa se interpreta desde `10APE/Proyecto_python`.

Los archivos se guardan en `results/`: `comparacion.csv`, `resumen.txt` y nueve imágenes PNG en `results/graficos/`. Las carpetas `modelo`, `controlador` y `vista` separan la simulación, la coordinación y la presentación. Consulta el [README general](../README.md) para los parámetros de las distribuciones y el alcance didáctico de aceptación-rechazo con g=f y M=2.
