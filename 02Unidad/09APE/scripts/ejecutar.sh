#!/usr/bin/env bash
set -euo pipefail
APE09_RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$APE09_RAIZ"
export MPLCONFIGDIR="$APE09_RAIZ/.cache/matplotlib"
[[ -x .venv/bin/python ]] || { echo 'Ejecuta bash scripts/preparar.sh' >&2; exit 2; }
mkdir -p resultados/revision
mvn -B -ntp -f java/pom.xml package -DskipTests > resultados/revision/compilacion.log 2>&1
.venv/bin/python -m ape09 | tee resultados/revision/ejecucion_python.log
java -Djava.awt.headless=true -jar java/target/ape09.jar | tee resultados/revision/ejecucion_java.log
.venv/bin/python -m ape09.comparacion | tee resultados/revision/comparacion.log
echo 'Experimentos completos. Ejecuta bash scripts/verificar.sh para las pruebas y comprobaciones.'
