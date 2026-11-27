"""Composición de dependencias y argumentos; no contiene fórmulas estadísticas."""

import argparse
from pathlib import Path
from ape08.controlador import ControladorExperimento
from ape08.modelo import Experimento, Exponencial, GeneradorLCG, Parametros, Uniforme
from ape08.vista import VistaResultados


def main() -> None:
    parser = argparse.ArgumentParser(description="APE 08: uniformes y transformada inversa exponencial.")
    parser.add_argument("--semilla", type=int, default=123457)
    parser.add_argument("--cantidad", type=int, default=10000)
    parser.add_argument("--tasas", default="0.5,1.0,2.0", help="Tasas positivas separadas por comas.")
    parser.add_argument("--salida", type=Path, default=Path("resultados/python"))
    args = parser.parse_args()
    try:
        p = Parametros(args.semilla, args.cantidad, tuple(float(x) for x in args.tasas.split(",")))
        estrategias = (Uniforme(), *(Exponencial(t) for t in p.tasas))
        controlador = ControladorExperimento(Experimento(estrategias), VistaResultados())
        controlador.ejecutar(p, GeneradorLCG(p.semilla), args.salida)
    except (ValueError, OSError) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
