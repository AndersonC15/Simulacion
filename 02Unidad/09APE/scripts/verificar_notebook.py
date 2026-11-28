"""Ejecuta el notebook con el intérprete actual sin registrar kernels globales."""

import json
import os
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient

BASE = Path(__file__).resolve().parents[1]
CACHE = BASE / ".cache/jupyter"
for variable, subcarpeta in (("JUPYTER_CONFIG_DIR", "config"), ("JUPYTER_DATA_DIR", "data"),
                             ("JUPYTER_RUNTIME_DIR", "runtime"), ("IPYTHONDIR", "ipython")):
    ruta = CACHE / subcarpeta
    ruta.mkdir(parents=True, exist_ok=True)
    os.environ[variable] = str(ruta)
os.environ["MPLCONFIGDIR"] = str(BASE / ".cache/matplotlib")
kernel = CACHE / "data/kernels/ape09"
kernel.mkdir(parents=True, exist_ok=True)
(kernel / "kernel.json").write_text(json.dumps({
    "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
    "display_name": "APE09 local", "language": "python",
}) + "\n", encoding="utf-8")
notebook = nbformat.read(BASE / "notebooks/APE09.ipynb", as_version=4)
nbformat.validate(notebook)
NotebookClient(notebook, timeout=120, kernel_name="ape09", resources={"metadata": {"path": str(BASE)}}).execute()
salida = BASE / "resultados/revision/APE09-ejecutado.ipynb"
salida.parent.mkdir(parents=True, exist_ok=True)
nbformat.write(notebook, salida)
evidencia = {"correcto": True, "celdas_codigo": sum(c.cell_type == "code" for c in notebook.cells),
             "archivo": str(salida.relative_to(BASE))}
(salida.parent / "notebook.json").write_text(json.dumps(evidencia, indent=2) + "\n", encoding="utf-8")
print(f"Notebook ejecutado correctamente: {salida}")
