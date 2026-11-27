#!/usr/bin/env bash
set -euo pipefail
APE08_RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$APE08_RAIZ"
export MPLCONFIGDIR="$APE08_RAIZ/.cache/matplotlib"
mkdir -p resultados/revision
[[ -x .venv/bin/python ]] || { echo 'Ejecuta bash scripts/preparar.sh' >&2; exit 2; }
mvn -B -ntp -f java/pom.xml package -DskipTests > resultados/revision/compilacion.log 2>&1
.venv/bin/python -m ape08 | tee resultados/revision/ejecucion_python.log
java -Djava.awt.headless=true -jar java/target/ape08.jar | tee resultados/revision/ejecucion_java.log
.venv/bin/python -m ape08.comparacion | tee resultados/revision/comparacion.log
echo 'Experimentos y comparación completos. Resultados en resultados/.'
