# APE 10 en Python

Python 3.13, NumPy, SciPy, Pandas y Matplotlib.

Desde esta carpeta, en Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r ..\requirements.txt
.\.venv\Scripts\python.exe -m vista.main
```

Linux y macOS:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r ../requirements.txt
./.venv/bin/python -m vista.main
```

Se generan 10 000 valores aceptados por distribución con semilla 42. Las opciones son `--cantidad`, `--semilla` y `--salida`. En Java se pasan con `-Dexec.args="--cantidad 20000 --semilla 2026"`; en Python se agregan al comando de ejecución. Cantidad entre 2 y 1000000; semilla entre 0 y 4294967295.

Las carpetas `modelo`, `controlador` y `vista` separan la simulación, coordinación y presentación. En Java están dentro de `src/main/java/edu/unl/simulacion`. El ejecutable está en `vista`.

Las salidas se guardan en `results`: nueve PNG, `comparacion.csv` y `resumen.txt`. Consulta el [README general](../README.md) para parámetros, justificación y el alcance didáctico de aceptación-rechazo con g=f y M=2.
