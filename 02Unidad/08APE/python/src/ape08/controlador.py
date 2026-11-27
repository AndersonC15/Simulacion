"""Coordinación MVC por inyección de dependencias."""

from pathlib import Path
from typing import Protocol
from ape08.modelo import Experimento, FuenteUniforme, Parametros, Resultado


class Vista(Protocol):
    def presentar(self, resultado: Resultado, salida: Path) -> None: ...


class ControladorExperimento:
    def __init__(self, experimento: Experimento, vista: Vista) -> None:
        self.experimento = experimento
        self.vista = vista

    def ejecutar(self, parametros: Parametros, fuente: FuenteUniforme, salida: Path) -> Resultado:
        resultado = self.experimento.ejecutar(parametros, fuente)
        self.vista.presentar(resultado, salida)
        return resultado
