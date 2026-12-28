# APE 10 en Java

## Requisitos

- JDK 17 o superior. `java` y `javac` deben estar disponibles en la terminal.
- Las dependencias Apache Commons Math 3.6.1 y XChart 3.8.8 están en `lib/`.
- Si falta alguno de esos JAR, el script intenta descargarlo: se necesita `curl` e Internet en Linux/macOS, o acceso a Internet en Windows PowerShell.
- Maven es opcional; los scripts incluidos compilan y ejecutan sin Maven.

## Desde dónde ejecutar

Todos los comandos de esta guía se ejecutan desde `10APE/Proyecto_java`, que es la carpeta donde está este README y los scripts `ejecutar.sh` y `ejecutar.ps1`.

Si estás en la raíz del repositorio, entra con:

```bash
cd 02Unidad/10APE/Proyecto_java
```

Si ya estás dentro de `02Unidad/10APE`, entra con:

```bash
cd Proyecto_java
```

En Windows PowerShell, usa `Set-Location .\02Unidad\10APE\Proyecto_java` desde la raíz del repositorio o `Set-Location .\Proyecto_java` desde `10APE`.

## Linux y macOS

Desde `10APE/Proyecto_java`, comprueba el JDK y ejecuta:

```bash
java -version
javac -version
bash ejecutar.sh
```

Para cambiar cantidad y semilla:

```bash
bash ejecutar.sh --cantidad 20000 --semilla 2026
```

## Windows (PowerShell)

Desde `10APE/Proyecto_java`, comprueba el JDK y ejecuta:

```powershell
java -version
javac -version
.\ejecutar.ps1
```

Para cambiar cantidad y semilla:

```powershell
.\ejecutar.ps1 --cantidad 20000 --semilla 2026
```

## Parámetros y resultados

Por defecto se generan 10 000 valores aceptados por distribución con semilla 42. `--cantidad` admite de 2 a 1 000 000 y `--semilla` de 0 a 4 294 967 295. `--salida` permite cambiar la carpeta de resultados; la ruta relativa se interpreta desde `10APE/Proyecto_java`.

Los archivos se guardan en `results/`: `comparacion.csv`, `resumen.txt` y nueve imágenes PNG en `results/graficos/`. Las carpetas `modelo`, `controlador` y `vista` están dentro de `src/main/java/edu/unl/simulacion`. Consulta el [README general](../README.md) para los parámetros de las distribuciones y el alcance didáctico de aceptación-rechazo con g=f y M=2.

Si prefieres usar Maven, desde esta misma carpeta puedes ejecutar `mvn clean compile exec:java`. Maven descargará las dependencias declaradas en `pom.xml` si no están en su caché.
