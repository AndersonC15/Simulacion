"""Coordinación MVC por dependencias recibidas."""

from typing import Protocol
from .modelo import Experimento, Parametros, Resultado


class Vista(Protocol):
    def presentar(self, parametros: Parametros, resultados: tuple[Resultado, ...]) -> None: ...


class ControladorExperimento:
    def __init__(self, experimento: Experimento, vista: Vista) -> None:
        self._experimento = experimento
        self._vista = vista

    def ejecutar(self, parametros: Parametros) -> None:
        self._vista.presentar(parametros, self._experimento.ejecutar(parametros))
