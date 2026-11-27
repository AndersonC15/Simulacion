# Preguntas de control de la guía 08

## 1. ¿Por qué es necesario generar primero números aleatorios uniformes para aplicar el método de la Transformada Inversa?

Porque U representa una probabilidad acumulada entre 0 y 1. Si U es uniforme, cada intervalo de
probabilidades recibe su proporción correspondiente y la inversa de la acumulada lo lleva a valores
de X con la distribución deseada. Si la entrada no es uniforme, esa correspondencia produce otra
distribución. En el programa se utiliza una aproximación pseudoaleatoria discreta a U(0,1).

## 2. ¿Qué relación existe entre la función de distribución acumulada y su función inversa?

F(x) asigna a x la probabilidad P(X ≤ x); F⁻¹(u) devuelve el cuantil asociado a u.
Para las distribuciones continuas invertibles de esta práctica, F(F⁻¹(u)) = u en 0 < u < 1.
Así, P(F⁻¹(U) ≤ x) = P(U ≤ F(x)) = F(x). La acumulada transforma valores en probabilidades;
su inversa transforma probabilidades en valores.

## 3. ¿Por qué la distribución exponencial presenta una mayor concentración de valores cerca de cero?

Porque su densidad λ exp(−λx) es máxima en x = 0 y decrece al aumentar x. Intervalos de igual
longitud tienen más probabilidad cerca del origen. Para un tiempo T exponencial,
P(T ≤ t) = 1 − exp(−λt). La probabilidad de un punto exacto, incluido cero, es cero:
concentración cerca del origen no significa una masa puntual en cero.

## 4. ¿Qué sucede con la media y la varianza cuando aumenta el parámetro λ?

La media 1/λ y la varianza 1/λ² disminuyen. Al duplicar λ, la media se reduce a la mitad y la
varianza a la cuarta parte. Para λ = 0.5, 1 y 2, las medias teóricas son 2, 1 y 0.5;
las varianzas son 4, 1 y 0.25. λ es tasa; la escala o tiempo medio es 1/λ.

## 5. ¿Por qué existen diferencias entre las medidas estadísticas experimentales y las teóricas?

La media y la varianza teóricas describen la distribución ideal completa; las experimentales se
calculan con una muestra finita de 10 000 observaciones. Hay variación muestral y, en el programa,
también discretización del generador y redondeo numérico. Aumentar N puede mejorar la aproximación
bajo condiciones apropiadas, pero no garantiza que cada error disminuya en cada ejecución.
La convención de varianza también importa: aquí el divisor es N, no N−1.

## 6. ¿Qué ventajas ofrece el método de la Transformada Inversa frente a la generación directa de variables aleatorias?

Hace explícita y verificable la relación entre uniformes y la distribución objetivo. Reutiliza una
fuente uniforme, permite reproducir la transformación y, cuando la inversa tiene una fórmula simple,
requiere pocas operaciones por dato. También permite comparar parámetros usando los mismos U.
Una biblioteca de generación directa puede utilizar internamente este mismo método u otro más
eficiente: la transformada inversa no es universalmente superior. Si la inversa no tiene forma
cerrada, puede exigir aproximación numérica o convenir otro algoritmo.

## 7. ¿En qué situaciones reales podría utilizarse una distribución exponencial para modelar tiempos de espera?

En intervalos entre llegadas de un proceso de Poisson homogéneo, como un modelo de solicitudes
a un servidor o llamadas a una central, y en tiempos de servicio de un modelo M/M/1 si se cumplen
sus supuestos. También puede modelar tiempo hasta un fallo con tasa de riesgo constante.
La adecuación depende de los datos: se presupone una tasa constante y la propiedad sin memoria;
servicios programados, envejecimiento y cambios fuertes de demanda pueden requerir otros modelos.

Fuente: preguntas de la sección 7, página 5, de la guía local. Las respuestas desarrollan las fórmulas
y supuestos del modelo; no se presentan como transcripciones de diapositivas no disponibles.
