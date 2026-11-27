#!/usr/bin/env bash
set -euo pipefail
APE08_RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$APE08_RAIZ"
export MPLCONFIGDIR="$APE08_RAIZ/.cache/matplotlib"
mkdir -p resultados/revision
[[ -x .venv/bin/python ]] || { echo 'Ejecuta bash scripts/preparar.sh' >&2; exit 2; }
mvn -B -ntp -f java/pom.xml verify 2>&1 | tee resultados/revision/java.log
.venv/bin/python -m unittest discover -s python/tests -v 2>&1 | tee resultados/revision/python.log
.venv/bin/python -m ape08.comparacion | tee resultados/revision/comparacion.log
echo 'Pruebas y comparación completas.'
