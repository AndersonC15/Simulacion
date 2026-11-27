"""Modelo matemático y contratos Strategy; solo depende de la biblioteca estándar."""

from dataclasses import dataclass
import math
from typing import Protocol

MULTIPLICADOR = 16_807
MODULO = 2_147_483_647
TASAS_GUIA = (0.5, 1.0, 2.0)


@dataclass(frozen=True)
class Parametros:
    semilla: int = 123_457
    cantidad: int = 10_000
    tasas: tuple[float, ...] = TASAS_GUIA

    def __post_init__(self) -> None:
        if type(self.semilla) is not int or not 1 <= self.semilla < MODULO:
            raise ValueError("La semilla debe ser un entero entre 1 y 2147483646.")
        if type(self.cantidad) is not int or not 2 <= self.cantidad <= 1_000_000:
            raise ValueError("La cantidad debe ser un entero entre 2 y 1000000.")
        if not isinstance(self.tasas, tuple) or not 1 <= len(self.tasas) <= 10:
            raise ValueError("Se requieren de 1 a 10 tasas en una tupla.")
        for tasa in self.tasas:
            Exponencial(tasa)
        if len(set(self.tasas)) != len(self.tasas):
            raise ValueError("Las tasas no deben repetirse.")


class FuenteUniforme(Protocol):
    def siguiente(self) -> float: ...


class GeneradorLCG:
    """MINSTD, conservado de APE 07; nunca devuelve los extremos 0 o 1."""

    def __init__(self, semilla: int) -> None:
        if type(semilla) is not int or not 1 <= semilla < MODULO:
            raise ValueError("La semilla debe estar entre 1 y 2147483646.")
        self.estado = semilla

    def siguiente(self) -> float:
        self.estado = MULTIPLICADOR * self.estado % MODULO
        return self.estado / MODULO


def validar_uniforme(u: float) -> None:
    if not math.isfinite(u) or not 0 < u < 1:
        raise ValueError("U debe ser finito y pertenecer al intervalo abierto (0,1).")


class Distribucion(Protocol):
    nombre: str
    tasa: float | None

    @property
    def media_teorica(self) -> float: ...

    @property
    def varianza_teorica(self) -> float: ...

    def inversa(self, u: float) -> float: ...
    def densidad(self, x: float) -> float: ...


@dataclass(frozen=True)
class Uniforme:
    nombre: str = "uniforme"
    tasa: None = None
    media_teorica: float = 0.5
    varianza_teorica: float = 1 / 12

    def inversa(self, u: float) -> float:
        validar_uniforme(u)
        return u

    def densidad(self, x: float) -> float:
        return 1.0 if 0 <= x <= 1 else 0.0


@dataclass(frozen=True)
class Exponencial:
    tasa: float
    nombre: str = "exponencial"

    def __post_init__(self) -> None:
        if isinstance(self.tasa, bool) or not isinstance(self.tasa, (int, float)):
            raise ValueError("Lambda debe ser un número real positivo y finito.")
        if not math.isfinite(self.tasa) or self.tasa <= 0:
            raise ValueError("Lambda debe ser positivo y finito.")
        media = 1.0 / self.tasa
        varianza = media * media
        if not math.isfinite(varianza) or varianza <= 0:
            raise ValueError("Los momentos teóricos de lambda no son representables en doble precisión.")

    @property
    def media_teorica(self) -> float:
        return 1.0 / self.tasa

    @property
    def varianza_teorica(self) -> float:
        return self.media_teorica * self.media_teorica

    def inversa(self, u: float) -> float:
        validar_uniforme(u)
        x = -math.log1p(-u) / self.tasa
        if not math.isfinite(x) or x <= 0:
            raise ValueError("La transformación no es representable en doble precisión.")
        return x

    def densidad(self, x: float) -> float:
        return self.tasa * math.exp(-self.tasa * x) if x >= 0 else 0.0


@dataclass(frozen=True)
class Estadisticas:
    cantidad: int
    media: float
    varianza: float

    @classmethod
    def calcular(cls, valores: tuple[float, ...]) -> "Estadisticas":
        if len(valores) < 2:
            raise ValueError("Se requieren al menos dos observaciones.")
        # Welford, igual en Java; varianza descriptiva con divisor N (ddof=0).
        media = m2 = 0.0
        for n, x in enumerate(valores, 1):
            if not math.isfinite(x):
                raise ValueError("La muestra debe contener solo valores finitos.")
            delta = x - media
            media += delta / n
            m2 += delta * (x - media)
        varianza = m2 / len(valores)
        if not math.isfinite(varianza):
            raise ValueError("La varianza experimental no es representable.")
        return cls(len(valores), media, varianza)


def error_porcentual(experimental: float, teorico: float) -> float:
    return abs(experimental / teorico - 1.0) * 100.0


@dataclass(frozen=True)
class Serie:
    distribucion: Distribucion
    valores: tuple[float, ...]
    estadisticas: Estadisticas


@dataclass(frozen=True)
class Resultado:
    parametros: Parametros
    series: tuple[Serie, ...]


class Experimento:
    """Recibe estrategias y transforma una sola muestra U, compartida por las tasas."""

    def __init__(self, distribuciones: tuple[Distribucion, ...]) -> None:
        self.distribuciones = distribuciones

    def ejecutar(self, parametros: Parametros, fuente: FuenteUniforme) -> Resultado:
        if not self.distribuciones or not isinstance(self.distribuciones[0], Uniforme):
            raise ValueError("La primera estrategia debe ser Uniforme.")
        if tuple(d.tasa for d in self.distribuciones[1:]) != parametros.tasas:
            raise ValueError("Las estrategias deben corresponder a las tasas configuradas.")
        uniformes = tuple(fuente.siguiente() for _ in range(parametros.cantidad))
        series = []
        for distribucion in self.distribuciones:
            valores = tuple(distribucion.inversa(u) for u in uniformes)
            series.append(Serie(distribucion, valores, Estadisticas.calcular(valores)))
        return Resultado(parametros, tuple(series))
