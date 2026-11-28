"""Dominio y estrategias matemáticas. No conoce archivos, gráficas ni CLI."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
import math
from typing import Protocol

MODULO = 2_147_483_647
MULTIPLICADOR = 16_807
CANTIDADES_GUIA = (1_000, 5_000, 10_000)


def validar_uniforme(valor: float) -> None:
    if isinstance(valor, bool) or not math.isfinite(valor) or not 0 < valor < 1:
        raise ValueError("La fuente debe devolver números finitos en (0,1).")


@dataclass(frozen=True)
class Parametros:
    semilla: int = 123_457
    cantidades: tuple[int, ...] = CANTIDADES_GUIA

    def __post_init__(self) -> None:
        if type(self.semilla) is not int or not 1 <= self.semilla < MODULO:
            raise ValueError("La semilla debe ser un entero entre 1 y 2147483646.")
        if not isinstance(self.cantidades, tuple) or not 1 <= len(self.cantidades) <= 8:
            raise ValueError("Indica de 1 a 8 cantidades en una tupla.")
        if any(type(n) is not int or not 1 <= n <= 100_000 for n in self.cantidades):
            raise ValueError("Cada N debe ser un entero entre 1 y 100000.")
        if tuple(sorted(set(self.cantidades))) != self.cantidades:
            raise ValueError("Las cantidades deben ser distintas y estar en orden creciente.")
        if sum(self.cantidades) > 100_000:
            raise ValueError("La suma de cantidades no puede superar 100000.")


class FuenteUniforme(Protocol):
    def siguiente(self) -> float: ...


class GeneradorLCG:
    """MINSTD multiplicativo. El producto es entero, antes de normalizar."""

    def __init__(self, semilla: int) -> None:
        if type(semilla) is not int or not 1 <= semilla < MODULO:
            raise ValueError("La semilla debe ser un entero entre 1 y 2147483646.")
        self._estado = semilla

    @property
    def estado(self) -> int:
        return self._estado

    def siguiente(self) -> float:
        self._estado = MULTIPLICADOR * self._estado % MODULO
        return self._estado / MODULO


class Densidad(Protocol):
    @property
    def media(self) -> float: ...

    @property
    def varianza(self) -> float: ...

    def densidad(self, x: float) -> float: ...


class Propuesta(Densidad, Protocol):
    def generar(self, v: float) -> float: ...


@dataclass(frozen=True)
class Potencia:
    """Beta(a,1), a∈{1,2,3}. Sirve como objetivo o propuesta Strategy."""

    a: int

    def __post_init__(self) -> None:
        if type(self.a) is not int or self.a not in (1, 2, 3):
            raise ValueError("El parámetro a debe ser 1, 2 o 3.")

    def densidad(self, x: float) -> float:
        if not math.isfinite(x):
            raise ValueError("x debe ser finito.")
        if not 0 <= x <= 1:
            return 0.0
        if self.a == 1:
            return 1.0
        if self.a == 2:
            return 2.0 * x
        return 3.0 * x * x

    def generar(self, v: float) -> float:
        validar_uniforme(v)
        if self.a == 1:
            return v
        return math.sqrt(v) if self.a == 2 else math.cbrt(v)

    @property
    def media(self) -> float:
        return self.a / (self.a + 1)

    @property
    def varianza(self) -> float:
        return self.a / ((self.a + 1) ** 2 * (self.a + 2))


@dataclass(frozen=True)
class Escenario:
    clave: str
    objetivo: Densidad
    propuesta: Propuesta
    m: float
    cota_demostrada: float

    def __post_init__(self) -> None:
        if not self.clave or not self.clave.isidentifier():
            raise ValueError("El escenario necesita un identificador válido.")
        if (not math.isfinite(self.m) or not math.isfinite(self.cota_demostrada)
                or self.cota_demostrada < 1 or self.m < self.cota_demostrada):
            raise ValueError("M debe ser finito y cubrir la cota analítica, que debe ser ≥1.")

    def razon(self, x: float) -> float:
        validar_uniforme(x)
        f, g = self.objetivo.densidad(x), self.propuesta.densidad(x)
        if not math.isfinite(f) or not math.isfinite(g) or f < 0 or g <= 0:
            raise ValueError("Las densidades deben ser finitas, f≥0 y g>0 en el candidato.")
        razon = f / (self.m * g)
        if not math.isfinite(razon) or not 0 <= razon <= 1:
            raise ValueError("La envolvente es inválida: f/(M*g) debe pertenecer a [0,1].")
        return razon

    @property
    def eficiencia_teorica(self) -> float:
        return 100.0 / self.m


def escenarios_practica() -> tuple[Escenario, ...]:
    # Las cotas son analíticas: (a/b)x^(a−b) ≤ a/b para b≤a, x∈(0,1].
    return (
        Escenario("lineal_uniforme", Potencia(2), Potencia(1), 2.0, 2.0),
        Escenario("cuadratica_uniforme", Potencia(3), Potencia(1), 3.0, 3.0),
        Escenario("cuadratica_lineal", Potencia(3), Potencia(2), 1.5, 1.5),
    )


@dataclass(frozen=True)
class Candidato:
    i: int
    v: float
    x: float
    u: float
    razon: float
    aceptado: bool


@dataclass(frozen=True)
class Estadisticas:
    cantidad: int
    media: float | None
    varianza: float | None

    @classmethod
    def calcular(cls, valores: Iterable[float]) -> "Estadisticas":
        n = 0
        media = m2 = 0.0
        for n, x in enumerate(valores, 1):
            if not math.isfinite(x):
                raise ValueError("Las observaciones deben ser finitas.")
            delta = x - media
            media += delta / n
            m2 += delta * (x - media)
        return cls(n, media if n else None, m2 / n if n else None)


@dataclass(frozen=True)
class Resultado:
    escenario: Escenario
    candidatos: tuple[Candidato, ...]
    estadisticas: Estadisticas

    @property
    def n(self) -> int:
        return len(self.candidatos)

    @property
    def aceptados(self) -> int:
        return self.estadisticas.cantidad

    @property
    def rechazados(self) -> int:
        return self.n - self.aceptados

    @property
    def eficiencia(self) -> float:
        return 100.0 * self.aceptados / self.n


class AceptacionRechazo:
    def ejecutar(self, escenario: Escenario, n: int, fuente: FuenteUniforme) -> Resultado:
        if type(n) is not int or not 1 <= n <= 100_000:
            raise ValueError("N debe ser un entero entre 1 y 100000.")
        candidatos = []
        for i in range(1, n + 1):
            v, u = fuente.siguiente(), fuente.siguiente()
            validar_uniforme(v)
            validar_uniforme(u)
            x = escenario.propuesta.generar(v)
            razon = escenario.razon(x)
            candidatos.append(Candidato(i, v, x, u, razon, u <= razon))
        estadisticas = Estadisticas.calcular(c.x for c in candidatos if c.aceptado)
        return Resultado(escenario, tuple(candidatos), estadisticas)


class Experimento:
    def __init__(self, algoritmo: AceptacionRechazo,
                 escenarios: tuple[Escenario, ...],
                 crear_fuente: Callable[[int], FuenteUniforme]) -> None:
        if not escenarios or len({e.clave for e in escenarios}) != len(escenarios):
            raise ValueError("Se requieren escenarios con identificadores distintos.")
        self._algoritmo = algoritmo
        self._escenarios = escenarios
        self._crear_fuente = crear_fuente

    def ejecutar(self, parametros: Parametros) -> tuple[Resultado, ...]:
        return tuple(
            self._algoritmo.ejecutar(e, n, self._crear_fuente(parametros.semilla))
            for e in self._escenarios for n in parametros.cantidades
        )
