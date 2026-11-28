"""Auditoría independiente de archivos, resultados y equivalencia Python/Java."""

import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy import stats

from .modelo import Parametros
from .esquema import CAMPOS_CANDIDATOS, CAMPOS_RESUMEN

# Especificación analítica independiente de las estrategias del generador.
ESPECIFICACIONES = (
    {"clave": "lineal_uniforme", "objetivo_a": 2, "propuesta_a": 1, "m": 2.0},
    {"clave": "cuadratica_uniforme", "objetivo_a": 3, "propuesta_a": 1, "m": 3.0},
    {"clave": "cuadratica_lineal", "objetivo_a": 3, "propuesta_a": 2, "m": 1.5},
)
RTOL_CANDIDATOS = 4e-15
RTOL_ESTADISTICAS = 2e-12
ATOL_ESTADISTICAS = 2e-15


def exigir(condicion: bool, mensaje: str) -> None:
    if not condicion:
        raise ValueError(mensaje)


def _objeto(pares):
    salida = {}
    for clave, valor in pares:
        exigir(clave not in salida, f"Clave JSON repetida: {clave}")
        salida[clave] = valor
    return salida


def leer_json(ruta: Path) -> dict:
    def constante_invalida(valor):
        raise ValueError(f"Constante no finita en JSON: {valor}")
    exigir(ruta.stat().st_size <= 32_768, "Metadatos excesivamente grandes.")
    contenido = json.loads(ruta.read_text(encoding="utf-8"), object_pairs_hook=_objeto,
                          parse_constant=constante_invalida)
    exigir(isinstance(contenido, dict), "Los metadatos deben ser un objeto JSON.")
    return contenido


def _numero(texto: str) -> float:
    valor = float(texto)
    exigir(math.isfinite(valor), "Valor no finito en CSV.")
    return valor


def _cercano(obtenido: float, esperado: float, contexto: str, *, estadistica=False) -> None:
    exigir(math.isclose(obtenido, esperado,
                        rel_tol=RTOL_ESTADISTICAS if estadistica else RTOL_CANDIDATOS,
                        abs_tol=ATOL_ESTADISTICAS if estadistica else 0.0),
           f"{contexto}: obtenido {obtenido}, esperado {esperado}.")


def _lector(archivo, campos):
    lector = csv.DictReader(archivo)
    exigir(tuple(lector.fieldnames or ()) == tuple(campos), "Cabecera CSV inválida.")
    return lector


def _fila(lector) -> dict:
    fila = next(lector, None)
    exigir(fila is not None and None not in fila and None not in fila.values(),
           "CSV truncado o fila con columnas incorrectas.")
    return fila


@dataclass
class CorridaVerificada:
    metadatos: dict
    muestras: dict[tuple[str, int], np.ndarray]
    resumen: list[dict]
    diagnostico: list[dict]


def verificar_directorio(ruta: Path, lenguaje: str) -> CorridaVerificada:
    meta = leer_json(ruta / "entorno.json")
    claves = {"esquema", "lenguaje", "version", "semilla", "cantidades", "generador",
              "reinicio_por_corrida", "uniformes_por_candidato", "divisor_varianza", "escenarios", "archivos"}
    exigir(set(meta) == claves, "Esquema de metadatos incompleto o con campos desconocidos.")
    exigir(type(meta["esquema"]) is int and meta["esquema"] == 1, "Versión de esquema inválida.")
    exigir(meta["lenguaje"] == lenguaje and isinstance(meta["version"], str) and meta["version"],
           "Identidad de lenguaje/versión inválida.")
    exigir(isinstance(meta["cantidades"], list), "Cantidades debe ser una lista.")
    p = Parametros(meta["semilla"], tuple(meta["cantidades"]))
    exigir(isinstance(meta["generador"], dict)
           and all(type(v) is int for v in meta["generador"].values())
           and meta["generador"] == {"a": 16807, "c": 0, "m": 2147483647}, "Generador inesperado.")
    exigir(meta["reinicio_por_corrida"] is True and type(meta["uniformes_por_candidato"]) is int
           and meta["uniformes_por_candidato"] == 2 and meta["divisor_varianza"] == "NA",
           "Política de muestreo o varianza incompatible.")
    exigir(meta["escenarios"] == list(ESPECIFICACIONES), "Escenarios o cotas M incompatibles.")
    exigir(all(type(e["objetivo_a"]) is int and type(e["propuesta_a"]) is int
               and type(e["m"]) is float for e in meta["escenarios"]), "Tipos de escenario inválidos.")
    nombres = {"candidatos.csv", "resumen.csv", "eficiencia.png"} | {
        f"{e['clave']}.png" for e in ESPECIFICACIONES}
    exigir(isinstance(meta["archivos"], dict) and set(meta["archivos"]) == nombres,
           "Manifiesto de archivos incompleto o inesperado.")
    for nombre in sorted(nombres):
        archivo = ruta / nombre
        exigir(hashlib.sha256(archivo.read_bytes()).hexdigest() == meta["archivos"][nombre],
               f"Huella SHA-256 inválida: {nombre}")
        if archivo.suffix == ".png":
            with Image.open(archivo) as imagen:
                imagen.load()
                exigir(imagen.format == "PNG" and min(imagen.size) >= 100, f"PNG inválido: {nombre}")
                exigir(any(hi > lo for lo, hi in imagen.convert("RGB").getextrema()), f"PNG vacío: {nombre}")

    muestras = {}
    resumen = []
    diagnostico = []
    with (ruta / "candidatos.csv").open(newline="", encoding="utf-8") as archivo:
        lector = _lector(archivo, CAMPOS_CANDIDATOS)
        for e in ESPECIFICACIONES:
            for n in p.cantidades:
                datos = np.empty((n, 5), dtype=np.float64)
                estado = p.semilla
                for i in range(1, n + 1):
                    fila = _fila(lector)
                    exigir(fila["escenario"] == e["clave"] and fila["n"] == str(n)
                           and fila["i"] == str(i), "Orden, índice o cantidad de candidatos incorrectos.")
                    v, x, u, razon = (_numero(fila[k]) for k in ("v", "x", "u", "razon"))
                    estado = 16807 * estado % 2147483647
                    exigir(v == estado / 2147483647, "V no corresponde a la recurrencia MINSTD.")
                    estado = 16807 * estado % 2147483647
                    exigir(u == estado / 2147483647, "U no corresponde a la recurrencia MINSTD.")
                    exigir(0 < x < 1 and 0 <= razon <= 1, "Candidato o razón fuera del soporte.")
                    esperado_x = v if e["propuesta_a"] == 1 else math.sqrt(v)
                    _cercano(x, esperado_x, "Transformación de la propuesta")
                    # Reducción analítica del cociente, independiente del código del muestreador.
                    esperado_r = x * x if e["clave"] == "cuadratica_uniforme" else x
                    _cercano(razon, esperado_r, "Razón de aceptación")
                    exigir(fila["aceptado"] in ("0", "1"), "Decisión debe ser 0 o 1.")
                    aceptado = int(fila["aceptado"])
                    exigir(aceptado == int(u <= razon), "Decisión de aceptación incorrecta.")
                    datos[i - 1] = v, x, u, razon, aceptado
                muestras[e["clave"], n] = datos
        exigir(next(lector, None) is None, "CSV con candidatos sobrantes o duplicados.")

    with (ruta / "resumen.csv").open(newline="", encoding="utf-8") as archivo:
        lector = _lector(archivo, CAMPOS_RESUMEN)
        for e in ESPECIFICACIONES:
            for n in p.cantidades:
                fila = _fila(lector)
                exigir(fila["escenario"] == e["clave"] and fila["n"] == str(n), "Resumen fuera de orden.")
                datos = muestras[e["clave"], n]
                aceptados = datos[datos[:, 4] == 1, 1]
                na = len(aceptados)
                exigir(fila["aceptados"] == str(na) and fila["rechazados"] == str(n - na),
                       "Conteos de resumen incorrectos.")
                a = e["objetivo_a"]
                teorica = 100.0 / e["m"]
                esperado = {"eficiencia": 100.0 * na / n, "teorica": teorica,
                            "diferencia_pp": 100.0 * na / n - teorica, "m": e["m"],
                            "media_teorica": a / (a + 1),
                            "varianza_teorica": a / ((a + 1) ** 2 * (a + 2))}
                for campo, valor in esperado.items():
                    exigir(_numero(fila[campo]) == valor, f"Resumen incorrecto: {campo}.")
                for campo, funcion in (("media", np.mean), ("varianza", np.var)):
                    if na:
                        _cercano(_numero(fila[campo]), float(funcion(aceptados)), campo, estadistica=True)
                    else:
                        exigir(fila[campo] == "", "Una muestra vacía debe tener momentos vacíos.")
                # SciPy se usa como referencia, nunca como sustituto de aceptación-rechazo.
                media_beta, var_beta = stats.beta.stats(a, 1, moments="mv")
                _cercano(esperado["media_teorica"], float(media_beta), "Referencia beta: media", estadistica=True)
                _cercano(esperado["varianza_teorica"], float(var_beta), "Referencia beta: varianza", estadistica=True)
                ks = stats.kstest(aceptados, "beta", args=(a, 1), method="exact") if na else None
                diagnostico.append({"lenguaje": lenguaje, "escenario": e["clave"], "n": n,
                    "na": na, "ks_d": float(ks.statistic) if ks else None,
                    "ks_p": float(ks.pvalue) if ks else None,
                    "error_estandar_eficiencia_pp": 100.0 * math.sqrt((1 / e["m"]) * (1 - 1 / e["m"]) / n)})
                resumen.append(fila)
        exigir(next(lector, None) is None, "Resumen con filas sobrantes o duplicadas.")
    return CorridaVerificada(meta, muestras, resumen, diagnostico)


def _guardar_csv(ruta: Path, filas: list[dict]) -> None:
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        writer = csv.DictWriter(archivo, fieldnames=tuple(filas[0]))
        writer.writeheader()
        writer.writerows(filas)


def comparar(python: Path, java: Path, salida: Path) -> dict:
    fuentes = (python.resolve(), java.resolve())
    destino = salida.resolve()
    exigir(all(destino != f and not destino.is_relative_to(f) and not f.is_relative_to(destino)
               for f in fuentes), "La salida de comparación debe estar separada de las carpetas de entrada.")
    py = verificar_directorio(python, "python")
    jv = verificar_directorio(java, "java")
    for campo in ("semilla", "cantidades", "generador", "escenarios"):
        exigir(py.metadatos[campo] == jv.metadatos[campo], f"Parámetro distinto entre lenguajes: {campo}.")
    max_diferencia = 0.0
    for clave, datos in py.muestras.items():
        otros = jv.muestras[clave]
        exigir(np.array_equal(datos[:, (0, 2, 4)], otros[:, (0, 2, 4)]),
               "V, U o decisiones distintas entre lenguajes.")
        exigir(np.allclose(datos[:, (1, 3)], otros[:, (1, 3)], rtol=RTOL_CANDIDATOS, atol=0),
               "X o razones diferentes entre lenguajes.")
        max_diferencia = max(max_diferencia, float(np.max(np.abs(datos - otros))))
    filas = [dict(lenguaje=nombre, **fila) for nombre, datos in (("python", py), ("java", jv))
             for fila in datos.resumen]
    verificacion = {"estado": "correcto", "semilla": py.metadatos["semilla"],
        "cantidades": py.metadatos["cantidades"], "corridas_por_lenguaje": len(py.resumen),
        "candidatos_por_lenguaje": sum(len(x) for x in py.muestras.values()),
        "mayor_diferencia_candidatos": max_diferencia,
        "rtol_candidatos": RTOL_CANDIDATOS, "atol_candidatos": 0,
        "rtol_estadisticas": RTOL_ESTADISTICAS, "atol_estadisticas": ATOL_ESTADISTICAS,
        "huellas_metadatos": {nombre: hashlib.sha256((ruta / "entorno.json").read_bytes()).hexdigest()
                              for nombre, ruta in (("python", python), ("java", java))},
        "nota": "KS y error estándar son diagnósticos bajo el modelo IID; MINSTD no demuestra independencia. "
                "Las corridas comparten uniformes y no son réplicas independientes."}
    salida.mkdir(parents=True, exist_ok=True)
    _guardar_csv(salida / "resumen_ambos.csv", filas)
    _guardar_csv(salida / "tabla_guia.csv", [f for f in filas if f["escenario"] == "lineal_uniforme"])
    _guardar_csv(salida / "diagnostico.csv", py.diagnostico + jv.diagnostico)
    (salida / "verificacion.json").write_text(json.dumps(verificacion, indent=2, ensure_ascii=False,
                                                       allow_nan=False) + "\n", encoding="utf-8")
    print(f"Comparación correcta: {verificacion['candidatos_por_lenguaje']} candidatos por lenguaje; "
          f"diferencia máxima={max_diferencia}.")
    return verificacion


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Audita todos los candidatos y compara Python con Java.",
                                     allow_abbrev=False)
    parser.add_argument("--python", type=Path, default=Path("resultados/python"))
    parser.add_argument("--java", type=Path, default=Path("resultados/java"))
    parser.add_argument("--salida", type=Path, default=Path("resultados/comparacion"))
    args = parser.parse_args(argv)
    try:
        comparar(args.python, args.java, args.salida)
        return 0
    except (ValueError, OSError, KeyError, TypeError, csv.Error) as error:
        print(f"Error de verificación: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
