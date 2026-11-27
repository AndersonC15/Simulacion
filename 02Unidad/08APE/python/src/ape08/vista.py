"""Vista: consola, CSV, metadatos y gráficas Matplotlib sin pantalla."""

import csv
import hashlib
import json
from pathlib import Path
import platform

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

from ape08.modelo import MODULO, MULTIPLICADOR, Resultado, error_porcentual

COLUMNAS_RESUMEN = ("distribucion", "lambda", "n", "media_teorica", "media_experimental",
                    "varianza_teorica", "varianza_experimental", "error_media_pct", "error_varianza_pct")


class VistaResultados:
    def presentar(self, resultado: Resultado, salida: Path) -> None:
        salida.mkdir(parents=True, exist_ok=True)
        self.guardar(resultado, salida)
        self.graficar(resultado, salida)
        print("APE 08 | Python | Transformada inversa | Varianza con divisor N")
        with (salida / "resumen.csv").open(encoding="utf-8") as archivo:
            print(archivo.read().strip())
        print("\nPrimeras diez observaciones (i, estado, U, X por tasa):")
        with (salida / "muestras.csv").open(encoding="utf-8") as archivo:
            for _, fila in zip(range(11), archivo):
                print(fila.strip())
        print(f"Cantidad por distribución: {resultado.parametros.cantidad}. Salida: {salida.resolve()}")

    def guardar(self, resultado: Resultado, salida: Path) -> None:
        p = resultado.parametros
        # Se exportan los valores que efectivamente transformó el modelo.
        with (salida / "muestras.csv").open("w", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(("i", "estado", "u", *(f"x_{i}" for i in range(len(p.tasas)))))
            for i in range(p.cantidad):
                u = resultado.series[0].valores[i]
                escritor.writerow((i + 1, round(u * MODULO), u,
                                    *(s.valores[i] for s in resultado.series[1:])))
        with (salida / "resumen.csv").open("w", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(COLUMNAS_RESUMEN)
            for s in resultado.series:
                d, e = s.distribucion, s.estadisticas
                escritor.writerow((d.nombre, "" if d.tasa is None else d.tasa, e.cantidad,
                                    d.media_teorica, e.media, d.varianza_teorica, e.varianza,
                                    error_porcentual(e.media, d.media_teorica),
                                    error_porcentual(e.varianza, d.varianza_teorica)))
        metadatos = {
            "lenguaje": "Python", "version": platform.python_version(), "n": p.cantidad,
            "semilla": p.semilla, "a": MULTIPLICADOR, "c": 0, "m": MODULO,
            "tasas": p.tasas, "ddof": 0, "uniformes_compartidos": True,
            "formula": "-log1p(-u)/lambda", "intervalo_u": "(0,1)",
            "sha256_muestras": hashlib.sha256((salida / "muestras.csv").read_bytes()).hexdigest(),
        }
        (salida / "entorno.json").write_text(
            json.dumps(metadatos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def graficar(self, resultado: Resultado, salida: Path) -> None:
        plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

        def panel(ax, serie, maximo):
            d = serie.distribucion
            ax.hist(serie.valores, bins=40, range=(0, maximo), density=True,
                    alpha=0.65, color="#357eaf", edgecolor="white", label="Muestra (densidad)")
            eje = np.linspace(0, maximo, 500)
            ax.plot(eje, [d.densidad(float(x)) for x in eje], color="#bc462d", lw=2,
                    label="Densidad teórica")
            ax.set(xlabel="Valor", ylabel="Densidad", xlim=(0, maximo))
            ax.grid(alpha=0.2)
            ax.legend(fontsize=9)

        fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
        panel(ax, resultado.series[0], 1.0)
        ax.set_title(f"Uniforme U(0,1) · N = {resultado.parametros.cantidad:,}")
        fig.savefig(salida / "uniformes.png", dpi=160)
        plt.close(fig)
        primera = resultado.series[1]
        fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
        panel(ax, primera, max(primera.valores))
        ax.set_title(f"Transformada inversa · Exponencial λ = {primera.distribucion.tasa:g}")
        fig.savefig(salida / "exponencial.png", dpi=160)
        plt.close(fig)
        series = resultado.series[1:]
        fig, ejes = plt.subplots(len(series), 1, figsize=(9, 3.1 * len(series)),
                                 squeeze=False, constrained_layout=True)
        maximo = max(max(s.valores) for s in series)
        ymax = max(max(np.histogram(s.valores, bins=40, range=(0, maximo), density=True)[0])
                   for s in series)
        ymax = 1.15 * max(ymax, max(s.distribucion.tasa for s in series))
        for ax, s in zip(ejes.flat, series):
            panel(ax, s, maximo)
            ax.set_ylim(0, ymax)
            ax.set_title(f"λ = {s.distribucion.tasa:g}; E[X] = {s.distribucion.media_teorica:g}; "
                         f"Var[X] = {s.distribucion.varianza_teorica:g}")
        fig.suptitle("Efecto de λ · mismos uniformes y escalas en todos los paneles")
        fig.savefig(salida / "comparacion_lambdas.png", dpi=160)
        plt.close(fig)
