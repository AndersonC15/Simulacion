#!/usr/bin/env bash
set -euo pipefail
APE09_RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$APE09_RAIZ"
export MPLCONFIGDIR="$APE09_RAIZ/.cache/matplotlib"
[[ -x .venv/bin/python ]] || { echo 'Ejecuta bash scripts/preparar.sh' >&2; exit 2; }
mkdir -p resultados/revision
mvn -B -ntp -f java/pom.xml verify 2>&1 | tee resultados/revision/java.log
.venv/bin/python scripts/verificar_python.py 2>&1 | tee resultados/revision/python.log
.venv/bin/python -m ape09.comparacion | tee resultados/revision/comparacion.log
.venv/bin/python scripts/verificar_notebook.py | tee resultados/revision/notebook.log
.venv/bin/python scripts/generar_informe.py | tee resultados/revision/informe.log
echo 'Verificación completa. Informe PDF actualizado desde resultados comprobados.'
