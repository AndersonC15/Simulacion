"""Valida las salidas de Python y Java y arma tablas comparativas."""

import argparse
import csv
import json
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SEMILLAS = (12_345, 54_321)
CANTIDAD = 10_000
MODULO = 2**32


def leer_csv(ruta: Path, semilla: int) -> list[tuple[int, int, float]]:
    with ruta.open(encoding="utf-8", newline="") as archivo:
        lector = csv.DictReader(archivo)
        if lector.fieldnames != ["n", "x", "u"]:
            raise ValueError(f"Cabecera incorrecta: {ruta}")
        filas = [(int(fila["n"]), int(fila["x"]), float(fila["u"])) for fila in lector]
    if len(filas) != CANTIDAD:
        raise ValueError(f"Se esperaban {CANTIDAD} observaciones: {ruta}")
    anterior = semilla
    for esperado_n, (n, estado, valor) in enumerate(filas, start=1):
        esperado_x = (1_664_525 * anterior + 1_013_904_223) % MODULO
        if n != esperado_n or estado != esperado_x or valor != estado / MODULO:
            raise ValueError(f"Recurrencia, índice o normalización incorrectos: {ruta}, fila {n}")
        if not 0 <= estado < MODULO or not 0 <= valor < 1:
            raise ValueError(f"Valor fuera de rango: {ruta}, fila {n}")
        anterior = estado
    if len({estado for _, estado, _ in filas}) != CANTIDAD:
        raise ValueError(f"Estado repetido dentro de la muestra: {ruta}")
    return filas


def leer_resumen(ruta: Path, lenguaje: str, semilla: int, filas: list) -> dict:
    resumen = json.loads(ruta.read_text(encoding="utf-8"))
    parametros = {"a": 1_664_525, "c": 1_013_904_223, "m": MODULO, "semilla": semilla}
    if (resumen["parametros"] != parametros or resumen["cantidad"] != CANTIDAD
            or resumen["lenguaje"] != lenguaje):
        raise ValueError(f"Metadatos incorrectos: {ruta}")
    esperado = {
        "coprimos": True, "factores_dividen": True, "regla_cuatro": True,
        "periodo_teorico": MODULO, "preperiodo_observado": None, "periodo_observado": None,
    }
    if resumen["periodo"] != esperado:
        raise ValueError(f"Análisis del período incorrecto: {ruta}")
    valores = [fila[2] for fila in filas]
    media = math.fsum(valores) / CANTIDAD
    estadisticas = {
        "minimo": min(valores), "maximo": max(valores), "media": media,
        "varianza_poblacional": math.fsum((x - media) ** 2 for x in valores) / CANTIDAD,
    }
    for nombre, esperado_valor in estadisticas.items():
        if not math.isclose(resumen["estadisticas_descriptivas"][nombre], esperado_valor,
                            rel_tol=1e-12, abs_tol=1e-14):
            raise ValueError(f"Estadística {nombre} incorrecta: {ruta}")
    return resumen


def comparar(resultados: Path) -> None:
    tablas = {}
    for semilla in SEMILLAS:
        por_lenguaje = {}
        for carpeta, lenguaje in (("python", "Python"), ("java", "Java")):
            base = resultados / carpeta / f"semilla_{semilla}"
            filas = leer_csv(base.with_suffix(".csv"), semilla)
            leer_resumen(base.with_suffix(".json"), lenguaje, semilla, filas)
            if not base.with_suffix(".png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(f"Gráfica PNG inválida: {base}")
            por_lenguaje[carpeta] = filas
        if por_lenguaje["python"] != por_lenguaje["java"]:
            raise ValueError(f"Las secuencias difieren con semilla {semilla}")
        tablas[semilla] = por_lenguaje
        with (resultados / f"comparacion_20_semilla_{semilla}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(("n", "x_python", "x_java", "u_python", "u_java", "coinciden"))
            for py, java in zip(por_lenguaje["python"][:20], por_lenguaje["java"][:20]):
                escritor.writerow((py[0], py[1], java[1], format(py[2], ".17g"),
                                    format(java[2], ".17g"), "si"))
    diferencias = sum(uno[1] != dos[1] for uno, dos in
                      zip(tablas[12_345]["python"], tablas[54_321]["python"]))
    if diferencias != CANTIDAD:
        raise ValueError("El cambio de semilla no produjo las diferencias esperadas.")
    print("Comparación correcta: 20 000 pares Python/Java idénticos (dos semillas).")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultados", type=Path, default=RAIZ / "resultados")
    args = parser.parse_args()
    try:
        comparar(args.resultados)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Comparación fallida: {error}\n")


if __name__ == "__main__":
    main()

