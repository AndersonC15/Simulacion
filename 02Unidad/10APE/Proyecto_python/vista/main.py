import argparse
from controlador.controlador import ejecutar


def main():
    parser = argparse.ArgumentParser(description="APE 10 - Nueve distribuciones")
    parser.add_argument("--cantidad", type=int, default=10000)
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--salida", default="results")
    args = parser.parse_args()
    try:
        tabla = ejecutar(args.cantidad, args.semilla, args.salida)
    except (ValueError, OSError) as error:
        parser.exit(1, f"No se pudo ejecutar: {error}\n")
    print("\nAPE 10 - COMPARACION ESTADISTICA")
    print(tabla.iloc[:, :8].to_string(index=False, float_format="{:.6f}".format))
    print("\nACEPTACION-RECHAZO (porcentajes)")
    print(tabla[["Distribucion", "Candidatos", "Aceptados", "Rechazados", "Tasa_aceptacion", "Eficiencia_teorica"]].to_string(index=False, float_format="{:.4f}".format))
    print(f"\nCSV, resumen y graficos en: {args.salida}")


if __name__ == "__main__":
    main()
