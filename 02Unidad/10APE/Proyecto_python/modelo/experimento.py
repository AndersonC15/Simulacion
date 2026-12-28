import numpy as np


def simular(estrategia, cantidad, rng):
    if cantidad < 2 or cantidad > 1000000:
        raise ValueError("La cantidad debe estar entre 2 y 1000000.")
    aceptados = []
    generados = 0
    # Propuesta g=f y envolvente M*g=2*f: probabilidad de aceptar 1/2.
    while len(aceptados) < cantidad:
        faltantes = cantidad - len(aceptados)
        candidatos = estrategia.sample(faltantes, rng)
        decisiones = rng.uniform(0, 1, faltantes) <= 0.5
        generados += faltantes
        aceptados.extend(candidatos[decisiones])
    muestra = np.asarray(aceptados)
    teoria = estrategia.theoretical()
    varianza = float(np.var(muestra, ddof=1))
    fila = {
        "Distribucion": estrategia.name, "Muestras": cantidad,
        "Media_teorica": teoria.mean, "Media_experimental": float(np.mean(muestra)),
        "Varianza_teorica": teoria.variance, "Varianza_experimental": varianza,
        "Desv_std_teorica": float(np.sqrt(teoria.variance)),
        "Desv_std_experimental": float(np.sqrt(varianza)),
        "Candidatos": generados, "Aceptados": cantidad, "Rechazados": generados-cantidad,
        "Tasa_aceptacion": cantidad/generados*100, "Eficiencia_teorica": 50.0,
    }
    return muestra, teoria, fila
