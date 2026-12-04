# APE 10 en Java

JDK 17 o superior. Los scripts descargan las dependencias; Maven es opcional. Commons Math 3.6.1 y XChart 3.8.8 se descargan con Maven.

Desde esta carpeta, en Windows PowerShell:

```powershell
.\ejecutar.ps1
```

Linux y macOS:

```bash
bash ejecutar.sh
```

Se generan 10 000 valores aceptados por distribución con semilla 42. Las opciones son `--cantidad`, `--semilla` y `--salida`. En Java se pasan con `-Dexec.args="--cantidad 20000 --semilla 2026"`; en Python se agregan al comando de ejecución. Cantidad entre 2 y 1000000; semilla entre 0 y 4294967295.

Las carpetas `modelo`, `controlador` y `vista` separan la simulación, coordinación y presentación. En Java están dentro de `src/main/java/edu/unl/simulacion`. El ejecutable está en `vista`.

Las salidas se guardan en `results`: nueve PNG, `comparacion.csv` y `resumen.txt`. Consulta el [README general](../README.md) para parámetros, justificación y el alcance didáctico de aceptación-rechazo con g=f y M=2.

Con Maven también puedes usar `mvn clean compile exec:java`.
