"""Verificación independiente de cada fila y comparación completa Python/Java."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ape08.modelo import MODULO, MULTIPLICADOR, Parametros

RTOL = 2e-12
ESTADISTICAS_RTOL = 1e-10
COLUMNAS = ["distribucion", "lambda", "n", "media_teorica", "media_experimental",
            "varianza_teorica", "varianza_experimental", "error_media_pct", "error_varianza_pct"]


def exigir(condicion: bool, mensaje: str) -> None:
    if not condicion:
        raise ValueError(mensaje)


def cerca(actual, esperado, mensaje: str, rtol: float = RTOL, atol: float = 0.0) -> None:
    exigir(bool(np.allclose(actual, esperado, rtol=rtol, atol=atol, equal_nan=False)), mensaje)


def cargar(carpeta: Path, lenguaje: str) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    meta = json.loads((carpeta / "entorno.json").read_text(encoding="utf-8"))
    p = Parametros(meta["semilla"], meta["n"], tuple(meta["tasas"]))
    for campo, esperado in {"lenguaje": lenguaje, "a": MULTIPLICADOR, "c": 0, "m": MODULO,
                            "ddof": 0, "uniformes_compartidos": True,
                            "formula": "-log1p(-u)/lambda", "intervalo_u": "(0,1)"}.items():
        exigir(meta.get(campo) == esperado, f"{lenguaje}: metadato {campo} incorrecto.")
    exigir(isinstance(meta.get("version"), str) and bool(meta["version"]), "Falta la versión del lenguaje.")
    huella = hashlib.sha256((carpeta / "muestras.csv").read_bytes()).hexdigest()
    exigir(huella == meta["sha256_muestras"], f"{lenguaje}: cambió muestras.csv respecto a su huella.")
    datos = pd.read_csv(carpeta / "muestras.csv",
                        converters={c: lambda s: float(s) if s else np.nan
                                    for c in ("u", *(f"x_{i}" for i in range(len(p.tasas))))},
                        dtype={"i": "int64", "estado": "int64"})
    exigir(list(datos.columns) == ["i", "estado", "u", *(f"x_{i}" for i in range(len(p.tasas)))],
           f"{lenguaje}: columnas de muestra incorrectas.")
    exigir(len(datos) == p.cantidad, f"{lenguaje}: cantidad de filas incorrecta.")
    exigir(np.isfinite(datos.to_numpy()).all(), f"{lenguaje}: hay valores no finitos.")
    exigir(np.array_equal(datos.i, np.arange(1, p.cantidad + 1)), f"{lenguaje}: índices incorrectos.")
    estados = np.empty(p.cantidad, dtype=np.int64)
    estado = p.semilla
    for i in range(p.cantidad):
        estado = MULTIPLICADOR * estado % MODULO
        estados[i] = estado
    exigir(np.array_equal(datos.estado, estados), f"{lenguaje}: la recurrencia LCG no coincide.")
    u = estados / float(MODULO)
    exigir(np.array_equal(datos.u.to_numpy(), u), f"{lenguaje}: la normalización no coincide.")
    exigir(bool(((datos.u > 0) & (datos.u < 1)).all()), f"{lenguaje}: U fuera de (0,1).")
    for i, tasa in enumerate(p.tasas):
        esperado = -np.log1p(-u) / tasa
        cerca(datos[f"x_{i}"], esperado, f"{lenguaje}: transformada incorrecta para lambda={tasa}.")
    resumen = pd.read_csv(carpeta / "resumen.csv",
                          converters={c: lambda s: float(s) if s else np.nan for c in COLUMNAS[1:]})
    exigir(list(resumen.columns) == COLUMNAS and len(resumen) == 1 + len(p.tasas),
           f"{lenguaje}: tabla de resumen incorrecta.")
    for i, fila in resumen.iterrows():
        nombre = "uniforme" if i == 0 else "exponencial"
        exigir(fila["distribucion"] == nombre, f"{lenguaje}: distribución incorrecta.")
        exigir(fila["n"] == p.cantidad, f"{lenguaje}: N del resumen incorrecto.")
        if i == 0:
            exigir(pd.isna(fila["lambda"]), f"{lenguaje}: la uniforme no debe tener lambda.")
            valores, mt, vt = u, 0.5, 1 / 12
        else:
            tasa = p.tasas[i - 1]
            exigir(fila["lambda"] == tasa, f"{lenguaje}: tasa del resumen incorrecta.")
            valores, mt, vt = datos[f"x_{i - 1}"].to_numpy(), 1 / tasa, (1 / tasa) ** 2
        me, ve = float(np.mean(valores)), float(np.var(valores, ddof=0))
        esperado = (mt, me, vt, ve, abs(me / mt - 1) * 100, abs(ve / vt - 1) * 100)
        # Un atol pequeño en porcentajes admite la cancelación cerca de error=0.
        cerca(fila[COLUMNAS[3:]].to_numpy(dtype=float), esperado,
              f"{lenguaje}: estadísticas o errores incorrectos para {nombre}, fila {i}.",
              rtol=ESTADISTICAS_RTOL, atol=1e-11)
    for nombre in ("uniformes.png", "exponencial.png", "comparacion_lambdas.png"):
        exigir((carpeta / nombre).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"),
               f"{lenguaje}: falta PNG válido: {nombre}.")
    return meta, datos, resumen


def comparar(python: Path, java: Path, salida: Path | None = None) -> dict:
    mp, dp, rp = cargar(python, "Python")
    mj, dj, rj = cargar(java, "Java")
    for campo in ("n", "semilla", "a", "c", "m", "tasas", "ddof", "uniformes_compartidos"):
        exigir(mp[campo] == mj[campo], f"Parámetros distintos entre lenguajes: {campo}.")
    exigir(np.array_equal(dp[["i", "estado", "u"]], dj[["i", "estado", "u"]]),
           "Índices, estados o uniformes distintos entre lenguajes.")
    columnas_x = [f"x_{i}" for i in range(len(mp["tasas"]))]
    cerca(dp[columnas_x], dj[columnas_x], "Muestras exponenciales distintas entre lenguajes.")
    cerca(rp[COLUMNAS[3:]], rj[COLUMNAS[3:]], "Resúmenes distintos entre lenguajes.",
          rtol=ESTADISTICAS_RTOL, atol=1e-11)
    verificacion = {"filas_por_lenguaje": mp["n"], "uniformes_identicos": True,
                    "transformaciones_por_lenguaje": mp["n"] * len(mp["tasas"]),
                    "tasas": mp["tasas"], "semilla": mp["semilla"], "rtol_muestras": RTOL,
                    "rtol_estadisticas": ESTADISTICAS_RTOL, "atol_estadisticas": 1e-11,
                    "max_diferencia_absoluta_x": float(np.max(np.abs(
                        dp[columnas_x].to_numpy() - dj[columnas_x].to_numpy()))),
                    "sha256_muestras_python": mp["sha256_muestras"],
                    "sha256_muestras_java": mj["sha256_muestras"]}
    if salida is not None:
        salida.mkdir(parents=True, exist_ok=True)
        tabla = rp.iloc[1:][["lambda", "media_teorica", "varianza_teorica"]].reset_index(drop=True).copy()
        for lenguaje, resumen in (("python", rp), ("java", rj)):
            for columna in ("media_experimental", "varianza_experimental", "error_media_pct", "error_varianza_pct"):
                tabla[f"{columna}_{lenguaje}"] = resumen.iloc[1:][columna].to_numpy()
        tabla.to_csv(salida / "tabla_guia.csv", index=False)
        pd.concat([rp.assign(lenguaje="Python"), rj.assign(lenguaje="Java")], ignore_index=True).to_csv(
            salida / "resumen_ambos.csv", index=False)
        dp.head(10).to_csv(salida / "primeros10.csv", index=False)
        (salida / "verificacion.json").write_text(
            json.dumps(verificacion, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return verificacion


def main() -> None:
    parser = argparse.ArgumentParser(description="Verifica todas las filas, fórmulas y estadísticas de APE 08.")
    parser.add_argument("--python", type=Path, default=Path("resultados/python"))
    parser.add_argument("--java", type=Path, default=Path("resultados/java"))
    parser.add_argument("--salida", type=Path, default=Path("resultados/comparacion"))
    args = parser.parse_args()
    try:
        resultado = comparar(args.python, args.java, args.salida)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(2, f"Error de verificación: {error}\n")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
