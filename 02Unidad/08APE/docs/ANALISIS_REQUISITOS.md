# APE 08: qué hacer y qué cumplir

## Fuente y alcance verificados

Se leyó completa la [guía original de seis páginas](../ape_guia%20simulacion%20semana%208%20(Repaired).pdf),
«Generación de variables aleatorias mediante el método de Transformada Inversa»,
del docente José O. Guamán Q. Fechas de la práctica: **19 y 20 de noviembre de 2026**.
La fecha del equipo no sustituye esas fechas.

SHA-256 del documento consultado:
`3798c4b8f6f12fec7a2df806f612403f0430ec001fbc73de6d8e40064d678b15`.

La sección 8 dice: **«Practica no calificada pero necesaria para la siguiente practica»**.
No establece rúbrica, puntajes, plazo de entrega, trabajo grupal, enlace de video ni nombre obligatorio
del informe. MVC, POO, Strategy, pruebas y comparación entre lenguajes se añaden por la solicitud
del usuario y la continuidad con el repositorio. El PDF académico es un apoyo adicional.
La guía cita «Diapositivas semana 8», pero estas no están en `08APE`: no se atribuye contenido a
diapositivas que no se pudieron consultar.

## Matriz de cumplimiento

| Requisito | Dónde aparece | Implementación o evidencia |
|---|---|---|
| Implementar transformada inversa | pp. 1–3, objetivos y teoría | `Exponencial.inversa` en ambos modelos |
| Trabajar con Python y Java | pp. 1–2, materiales y herramientas | Dos ejecutables independientes, paquete Python y JAR Maven |
| Usar NumPy, Matplotlib y Pandas | p. 2, herramientas | Verificación numérica, gráficas y tablas Python; no se sustituyen las fórmulas por un generador exponencial de biblioteca |
| Generar N = 10 000 uniformes | p. 3, algoritmo 1; p. 5, resultados | `muestras.csv`, columnas `i,estado,u`; N predeterminado 10 000 |
| Calcular media y varianza de U e histograma | p. 3, algoritmo 1 | Fila uniforme de `resumen.csv` y `uniformes.png`, también con densidad teórica 1 |
| Validar λ > 0; caso inicial λ = 0.5 | p. 3, algoritmo 2 | Validación en `Exponencial` y `Parametros`; 0.5 es la primera tasa predeterminada |
| Aplicar X = −ln(1−U)/λ a cada U | p. 3, algoritmo 2 | `-log1p(-u)/tasa`, equivalente y con mejor precisión cerca de U = 0 |
| Mostrar primeros diez X y cantidad | p. 3, algoritmo 2 | Consola en ambos lenguajes; `primeros10.csv` en la comparación |
| Histograma exponencial y curva λ·exp(−λx) | pp. 3–4, algoritmo 3 | `exponencial.png`; histograma normalizado como densidad, ejes, título y leyenda |
| Comparar media, varianza y errores porcentuales | p. 4, algoritmo 4 | `resumen.csv`, incluye valores experimentales, teóricos y ambos errores |
| Experimentar con λ = 0.5, 1.0, 2.0 | pp. 4–5, algoritmo 5 | Las mismas U para todas las tasas; N transformaciones por tasa |
| Representar los cambios de la distribución | p. 5, resultados | `comparacion_lambdas.png`, con los mismos límites de ejes |
| Completar tabla de medias y varianzas | p. 5, tabla | `tabla_guia.csv`, incluye Python y Java |
| Responder siete preguntas de control | p. 5, sección 7 | [PREGUNTAS_CONTROL.md](PREGUNTAS_CONTROL.md) e informe PDF |
| MVC solicitado por el usuario | Solicitud y APE previas | Modelo puro, vistas de presentación y controlador por inyección de dependencias |
| Reproducibilidad y comprobación entre lenguajes | Continuidad APE 05–07 | Misma semilla/LCG, verificación de todas las filas y pruebas de manipulación |

## Matemática que debe poder explicarse

Para una distribución continua con acumulada estrictamente creciente en su soporte:

```text
U ~ U(0,1)
X = F⁻¹(U)
P(X ≤ x) = P(U ≤ F(x)) = F(x)
```

La exponencial de **tasa** λ, no de escala λ, tiene:

```text
f(x) = λ exp(−λx),  x ≥ 0; 0 si x < 0
F(x) = 1 − exp(−λx), x ≥ 0; 0 si x < 0
U = 1 − exp(−λX)
1 − U = exp(−λX)
ln(1 − U) = −λX
X = −ln(1 − U)/λ
E[X] = 1/λ
Var[X] = 1/λ²
```

Para la uniforme: `F(u)=u` en `[0,1]`, `F⁻¹(u)=u`, media `1/2`, varianza `1/12`.
La inversa generalizada amplía el método a acumuladas que no son estrictamente crecientes;
en esta práctica las inversas son explícitas y no hace falta implementarla.

Estadísticas descriptivas elegidas para esta implementación:

```text
media = Σ Xi / N
varianza = Σ (Xi − media)² / N           # ddof=0
error_media_% = 100 |media / (1/λ) − 1|
error_varianza_% = 100 |varianza / (1/λ²) − 1|
```

Se usa Welford para calcular media y varianza sin restar dos momentos grandes. La varianza
con divisor `N−1` es otra convención y produce resultados distintos: no se deben mezclar las dos.
La guía no decide entre ambas; aquí se declara y registra `ddof=0`.

## Qué se conserva de las APE anteriores

| Antecedente inspeccionado | Continuidad en APE 08 |
|---|---|
| APE 01–02: separación de cálculo, coordinación y presentación | MVC, parámetros y resultados separados de las gráficas |
| APE 03: distribución exponencial en llegadas y servicios M/M/1 | Ejemplo de aplicación para explicar los tiempos entre eventos; no se simula otra cola |
| APE 04: Java y separación entre motor y representación | Java calcula independientemente y su vista genera PNG |
| APE 05: LCG, estado entero, normalización y exportación | Recurrencia verificable y CSV completos |
| APE 06: comprobaciones estadísticas y contraste entre lenguajes | Verificación independiente de muestras y resúmenes, con NumPy y Pandas |
| APE 07: MINSTD, POO, Strategy, Maven, JUnit, entorno y scripts | Mismos parámetros LCG, contratos, estructura `src`, JAR, pruebas y ejecución reproducible |

Se reutilizan los enfoques pertinentes. SimPy, NetLogo, el modelo SIR, la estimación de π y un
benchmark no son pasos de esta guía. Añadirlos como actividades obligatorias cambiaría el alcance.
Chi-cuadrado, KS y rachas tampoco se exigen: aquí las comprobaciones deterministas verifican
la implementación; histogramas y momentos permiten la comparación descriptiva solicitada.

## Decisiones explícitas de implementación

- Generador de APE 07: `S(k+1) = 16807 S(k) mod 2147483647`, `U = S/m`, semilla `123457`.
  La guía 08 no fija generador ni semilla. La primera observación es S1, no la semilla.
- Semillas válidas: enteros entre 1 y 2147483646. Así el LCG utilizado evita U = 0 y U = 1.
  No se recortan valores de una fuente inválida: se rechazan. No se usa un generador criptográfico.
- Una sola muestra de 10 000 U alimenta tres muestras de 10 000 X. Se consumen **10 000 estados**,
  no 30 000 ni 40 000. Las tres muestras exponenciales están relacionadas, no son independientes.
- Con U compartidas, `X(0.5)=2X(1)=4X(2)`. Medias se escalan por `1/λ`, varianzas por `1/λ²`;
  los errores relativos coinciden para estas tasas salvo redondeo. Eso no es un fallo.
- Límites operativos de CLI: 2 ≤ N ≤ 1 000 000; de una a diez tasas distintas. No provienen de la guía.
  Las tasas deben ser finitas y positivas, con momentos y transformaciones representables en `double`.
- Cuarenta intervalos de histograma. La comparación usa los mismos límites de ambos ejes.
  El área de las barras es 1; su altura es densidad, no frecuencia absoluta.
- Python usa `float` y Java `double`. Los estados y U deben coincidir exactamente; para X se permite
  diferencia relativa de `2e-12` por las bibliotecas de logaritmos. Las estadísticas se contrastan con
  `rtol=1e-10`, `atol=1e-11`; la tolerancia no es un umbral de aceptación estadística.
- Las muestras generadas son discretas y finitas: aproximan las distribuciones continuas.
  Repetir una semilla reproduce el experimento; no prueba independencia ni aleatoriedad perfecta.

## Qué revisar antes de presentar

1. Ejecutar preparación, experimentos y verificación siguiendo el README.
2. Mostrar las diez primeras observaciones y comprobar que hay 10 000 por distribución.
3. Explicar la inversión de la acumulada y la diferencia entre tasa y escala.
4. Mostrar histogramas con densidades teóricas y la tabla completa de errores.
5. Explicar por qué aumentar λ reduce media y varianza y por qué las tasas comparten errores relativos.
6. Poder localizar Modelo, Vista, Controlador y las estrategias en los dos lenguajes.
7. Responder las siete preguntas e interpretar las diferencias muestrales sin prometer errores nulos.

El video y la entrega por alguna plataforma solo deben prepararse si el docente los solicita por otra
vía. No hay evidencia de esa instrucción en este PDF.
