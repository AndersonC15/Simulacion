# Verificación realizada — APE 08

Comprobación ejecutada el **26 de noviembre de 2026**, hora de Ecuador, en este repositorio.
Se conservaron la guía original y las APE anteriores; el trabajo se añadió dentro de `02Unidad/08APE`.

## Entorno comprobado

| Herramienta | Versión |
|---|---|
| Sistema | Linux x86_64 |
| Python | 3.14.4 |
| JDK y compilador | OpenJDK 21.0.13.1 |
| Maven | 3.9.12 |
| JUnit | 5.12.2 |
| NumPy / Pandas | 2.5.4 / 3.1.1 |
| Matplotlib / ReportLab | 3.11.2 / 5.1.0 |

Las dependencias iniciales se instalaron desde wheels ya descargados en la caché del equipo,
porque la sesión no tenía resolución de red. Se creó un entorno propio en `08APE/.venv`;
la ejecución no depende de los entornos de las APE anteriores. El archivo
[requirements-lock.txt](../python/requirements-lock.txt) registra las versiones instaladas.

## Comprobaciones y resultados

| Comprobación ejecutada | Resultado observado |
|---|---|
| `scripts/preparar.sh`, con repositorio local de wheels | Instalación editable y compilación/pruebas Java correctas |
| `scripts/ejecutar.sh` | Ambos programas, CSV, seis PNG, comparación e informe generados |
| `scripts/verificar.sh` | 10 pruebas JUnit y 14 pruebas Python aprobadas; sin fallos ni omisiones |
| `pip check` en `.venv` | Sin dependencias incompatibles |
| `bash -n` de los tres scripts | Sin errores de sintaxis |
| Lectura y representación del PDF | Siete páginas; tablas, fórmulas, gráficas y preguntas revisadas |
| Huella de la guía | Sin cambios respecto al documento analizado |

Los registros completos de la ejecución local están en `resultados/revision/` y son regenerables.
Las 14 pruebas Python incluyen ocho del modelo y seis de integración. La integración ejecuta el
JAR real y Python con **257 observaciones, semilla 321 y tasas 0.25, 1 y 3**, en una ruta con espacios.
También comprueba el rechazo de estados, transformaciones y resúmenes manipulados, muestras
truncadas, celdas vacías/no finitas y argumentos inválidos.

Los casos matemáticos de referencia incluyen los cinco primeros estados MINSTD desde semilla 1,
el cuantil `F⁻¹(0.5)=ln(2)/λ`, valores de U cercanos a los extremos y la varianza descriptiva de
`[1,2,3,4]`, que es 1.25. Las fuentes controladas verifican que cada uniforme se genera una sola vez
y se comparte entre las estrategias.

## Comparación principal

Configuración: N = 10 000, semilla 123457, tasas `[0.5,1.0,2.0]`, LCG MINSTD y `ddof=0`.

- **10 000 estados y U por lenguaje**: idénticos en todas las posiciones.
- **30 000 X por lenguaje**: verificados frente a `−log1p(−U)/λ` y entre lenguajes.
- Diferencia absoluta máxima entre X: **1.1102230246251565e-16**.
- Resúmenes experimentales: coincidentes en los valores exportados por ambos programas.
- Estadísticas recalculadas desde los CSV mediante NumPy, independientemente de Welford.

Huellas SHA-256 de `muestras.csv` de esta ejecución:

```text
Python: b96ed664d80c53309800734bf5ad082de3ed0780a8d58fe9a61e1a2b2b5b339b
Java:   594575d800992199ab29128a4d468d1af2e0c939890c74b9d87c1a087eb8b0d1
```

Las huellas difieren por la representación textual y pequeñas diferencias numéricas permitidas.
Se comparan los valores, además de verificar que cada archivo corresponda a su propio metadato.
Para X: `rtol=2e-12`, `atol=0`. Para estadísticas: `rtol=1e-10`, `atol=1e-11`.
Estas tolerancias evalúan la implementación numérica; no prueban bondad de ajuste ni independencia.

## Alcance de la evidencia

La verificación respalda las fórmulas, validaciones y equivalencia en los casos ejecutados. No se
realizaron benchmarks, una simulación M/M/1 adicional ni pruebas de aleatoriedad de APE 06.
La guía 08 pide histogramas, comparación de medidas y experimentación con λ; esas evidencias
se muestran en el informe. Tampoco se afirma haber consultado las diapositivas no disponibles.

El PDF se regenera desde los resultados principales y comprueba la huella de la guía antes de
reemplazarse. La generación del documento no sustituye la ejecución de las pruebas unitarias.
