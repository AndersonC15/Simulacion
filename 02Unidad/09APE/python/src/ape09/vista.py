"""Presentación de resultados: CSV/JSON y gráficas sin ventanas."""

from collections import defaultdict
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np

from .modelo import MODULO, MULTIPLICADOR, Parametros, Resultado
from .esquema import CAMPOS_CANDIDATOS, CAMPOS_RESUMEN


def fila_resumen(r: Resultado) -> tuple:
    e = r.escenario
    return (e.clave, r.n, r.aceptados, r.rechazados, r.eficiencia, e.eficiencia_teorica,
            r.eficiencia - e.eficiencia_teorica, e.m, r.estadisticas.media,
            e.objetivo.media, r.estadisticas.varianza, e.objetivo.varianza)


def huella(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


class VistaGraficas:
    def guardar(self, resultados: tuple[Resultado, ...], destino: Path) -> None:
        grupos = defaultdict(list)
        for resultado in resultados:
            grupos[resultado.escenario.clave].append(resultado)
        plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                             "axes.spines.right": False})
        for clave, grupo in grupos.items():
            self._escenario(clave, grupo, destino)
        fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
        for clave, grupo in grupos.items():
            linea, = ax.plot([r.n for r in grupo], [r.eficiencia for r in grupo], "o-", label=clave)
            ax.axhline(grupo[0].escenario.eficiencia_teorica, color=linea.get_color(),
                       linestyle="--", alpha=0.7, label=f"Teoría {clave}")
        ax.set(xlabel="Candidatos N", ylabel="Aceptación (%)", ylim=(0, 100),
               title="Eficiencia: efecto del objetivo y de la propuesta")
        ax.grid(alpha=0.18)
        ax.legend(fontsize=8, ncols=2)
        fig.savefig(destino / "eficiencia.png", dpi=160)
        plt.close(fig)

    def _escenario(self, clave: str, grupo: list[Resultado], destino: Path) -> None:
        fig, axes = plt.subplots(len(grupo), 2, figsize=(12, 3.5 * len(grupo)),
                                 squeeze=False, layout="constrained")
        grid = np.linspace(0, 1, 301)
        for fila, r in enumerate(grupo):
            ax, hist = axes[fila]
            for aceptado, color, etiqueta, marcador in (
                    (False, "#bc5944", "Rechazados", "x"),
                    (True, "#147e88", "Aceptados", ".")):
                puntos = [c for c in r.candidatos if c.aceptado == aceptado]
                ax.scatter([c.x for c in puntos], [c.u for c in puntos],
                           s=8, alpha=0.35, c=color, marker=marcador, label=etiqueta)
            # En cero, la razón del escenario con propuesta 2x se extiende por continuidad.
            frontera = [0.0] + [r.escenario.razon(float(x)) for x in grid[1:-1]] + [1.0]
            ax.plot(grid, frontera, color="#162d45", lw=2, label="f(x)/(M g(x))")
            ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Candidato X", ylabel="Uniforme U",
                   title=f"N={r.n}; aceptados={r.aceptados}; rechazados={r.rechazados}")
            ax.legend(fontsize=8, loc="upper left")
            valores = [c.x for c in r.candidatos if c.aceptado]
            if valores:
                hist.hist(valores, bins=np.linspace(0, 1, 31), density=True,
                          color="#6bb5bd", edgecolor="white", label="Aceptados (densidad)")
            else:
                hist.text(0.5, 0.5, "Sin aceptados: histograma no definido", ha="center",
                          transform=hist.transAxes)
            hist.plot(grid, [r.escenario.objetivo.densidad(float(x)) for x in grid],
                      color="#162d45", lw=2, label="Densidad objetivo f(x)")
            hist.set(xlim=(0, 1), xlabel="Valores aceptados X", ylabel="Densidad",
                     title=f"E={r.eficiencia} %; teoría={r.escenario.eficiencia_teorica} %")
            hist.legend(fontsize=8)
        fig.suptitle(clave.replace("_", " ") + " · aceptación-rechazo", fontsize=15)
        fig.savefig(destino / f"{clave}.png", dpi=150)
        plt.close(fig)


class VistaResultados:
    def __init__(self, salida: Path, graficas: VistaGraficas) -> None:
        self._salida = salida
        self._graficas = graficas

    def presentar(self, parametros: Parametros, resultados: tuple[Resultado, ...]) -> None:
        self._salida.parent.mkdir(parents=True, exist_ok=True)
        # Construir todos los artefactos antes de reemplazar los archivos de una corrida anterior.
        with TemporaryDirectory(prefix=".ape09-", dir=self._salida.parent) as temporal:
            destino = Path(temporal)
            with (destino / "candidatos.csv").open("w", newline="", encoding="utf-8") as archivo:
                writer = csv.writer(archivo)
                writer.writerow(CAMPOS_CANDIDATOS)
                for r in resultados:
                    for c in r.candidatos:
                        writer.writerow((r.escenario.clave, r.n, c.i, c.v, c.x, c.u,
                                         c.razon, int(c.aceptado)))
            with (destino / "resumen.csv").open("w", newline="", encoding="utf-8") as archivo:
                writer = csv.writer(archivo)
                writer.writerow(CAMPOS_RESUMEN)
                writer.writerows(fila_resumen(r) for r in resultados)
            self._graficas.guardar(resultados, destino)
            metadatos = {
                "esquema": 1, "lenguaje": "python", "version": platform.python_version(),
                "semilla": parametros.semilla, "cantidades": parametros.cantidades,
                "generador": {"a": MULTIPLICADOR, "c": 0, "m": MODULO},
                "reinicio_por_corrida": True, "uniformes_por_candidato": 2,
                "divisor_varianza": "NA", "escenarios": [
                    {"clave": r.escenario.clave, "objetivo_a": r.escenario.objetivo.a,
                     "propuesta_a": r.escenario.propuesta.a, "m": r.escenario.m}
                    for r in resultados if r.n == parametros.cantidades[0]],
                "archivos": {p.name: huella(p) for p in sorted(destino.iterdir())},
            }
            (destino / "entorno.json").write_text(
                json.dumps(metadatos, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                encoding="utf-8")
            self._salida.mkdir(exist_ok=True)
            for archivo in sorted(destino.iterdir()):
                os.replace(archivo, self._salida / archivo.name)
        print("APE 09 · Python · aceptación-rechazo de Von Neumann")
        print(f"Semilla={parametros.semilla}; se reinicia por escenario y N.")
        print("Escenario | N | Aceptados | Rechazados | E (%) | Teoría (%)")
        for r in resultados:
            print(f"{r.escenario.clave} | {r.n} | {r.aceptados} | {r.rechazados} | "
                  f"{r.eficiencia} | {r.escenario.eficiencia_teorica}")
        print(f"CSV, metadatos y gráficas: {self._salida.resolve()}")
