#!/usr/bin/env bash
set -euo pipefail
APE09_RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$APE09_RAIZ"
for herramienta in python3 java javac mvn; do
    command -v "$herramienta" >/dev/null || { echo "Falta $herramienta. Revisa README.md." >&2; exit 2; }
done
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else "Se requiere Python >=3.11")'
[[ -x .venv/bin/python ]] || python3 -m venv .venv
export PIP_CACHE_DIR="$APE09_RAIZ/.cache/pip"
.venv/bin/python -m pip install -r python/requirements.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps -e ./python
mkdir -p resultados/revision
mvn -B -ntp -f java/pom.xml verify 2>&1 | tee resultados/revision/preparacion_java.log
echo 'Preparado. Siguiente paso: bash scripts/ejecutar.sh'
