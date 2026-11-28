"""Ejecuta unittest y registra el resultado real, incluso si hay fallos."""

import json
from pathlib import Path
import platform
import sys
import unittest

BASE = Path(__file__).resolve().parents[1]
suite = unittest.defaultTestLoader.discover(str(BASE / "python/tests"))
resultado = unittest.TextTestRunner(verbosity=2).run(suite)
salida = BASE / "resultados/revision"
salida.mkdir(parents=True, exist_ok=True)
(salida / "pruebas_python.json").write_text(json.dumps({
    "version": platform.python_version(), "ejecutadas": resultado.testsRun,
    "fallos": len(resultado.failures), "errores": len(resultado.errors),
    "omitidas": len(resultado.skipped), "correcto": resultado.wasSuccessful(),
}, indent=2) + "\n", encoding="utf-8")
sys.exit(0 if resultado.wasSuccessful() else 1)
