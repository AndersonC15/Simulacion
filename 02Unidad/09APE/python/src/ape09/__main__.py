"""Entrada CLI y composición de dependencias."""

import argparse
import os
from pathlib import Path
import re
import sys

from .modelo import AceptacionRechazo, Experimento, GeneradorLCG, Parametros, escenarios_practica
from .controlador import ControladorExperimento


class OpcionUnica(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        vistos = set(getattr(namespace, "_vistos", ()))
        if self.dest in vistos:
            parser.error(f"No repitas la opción {option_string}.")
        vistos.add(self.dest)
        setattr(namespace, "_vistos", vistos)
        setattr(namespace, self.dest, values)


def entero(texto: str) -> int:
    if not re.fullmatch(r"-?[0-9]{1,10}", texto):
        raise ValueError("Se requiere un entero decimal de hasta diez dígitos.")
    return int(texto)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(
        "APE 09: genera N candidatos (no N aceptados), en tres escenarios. "
        "Exporta CSV y PNG sin abrir ventanas."), allow_abbrev=False)
    parser.add_argument("--semilla", default="123457", action=OpcionUnica,
                        help="Entero de 1 a 2147483646 (predeterminado: 123457).")
    parser.add_argument("--cantidades", default="1000,5000,10000", action=OpcionUnica,
                        help="N distintos, crecientes, separados por comas; suma máxima 100000.")
    parser.add_argument("--salida", default="resultados/python", action=OpcionUnica,
                        help="Carpeta de salida (predeterminada: resultados/python).")
    args = parser.parse_args(argv)
    try:
        parametros = Parametros(entero(args.semilla), tuple(entero(n.strip())
                                                           for n in args.cantidades.split(",")))
        if not args.salida.strip():
            raise ValueError("La ruta de salida no puede estar vacía.")
        salida = Path(args.salida).expanduser()
        os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[3] / ".cache/matplotlib"))
        from .vista import VistaGraficas, VistaResultados
        experimento = Experimento(AceptacionRechazo(), escenarios_practica(), GeneradorLCG)
        ControladorExperimento(experimento, VistaResultados(salida, VistaGraficas())).ejecutar(parametros)
        return 0
    except (ValueError, OSError) as error:
        print(f"Error: {error}\nConsulta --help para ver las opciones.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
