from pathlib import Path
import numpy as np
from modelo.distribuciones import DistributionFactory
from modelo.experimento import simular
from vista.grafica import guardar_grafica
from vista.exportacion import guardar


def ejecutar(cantidad=10000, semilla=42, destino="results"):
    if not 2 <= cantidad <= 1000000:
        raise ValueError("La cantidad debe estar entre 2 y 1000000.")
    if not 0 <= semilla <= 4294967295:
        raise ValueError("La semilla debe estar entre 0 y 4294967295.")
    carpeta = Path(destino)
    graficos = carpeta / "graficos"
    graficos.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(semilla)
    resultados = []
    for estrategia in DistributionFactory.create_all():
        muestra, teoria, fila = simular(estrategia, cantidad, rng)
        guardar_grafica(estrategia.name, muestra, teoria, fila["Media_experimental"], graficos)
        resultados.append(fila)
    return guardar(resultados, carpeta, semilla)
