#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
mkdir -p lib bin
if [ ! -f lib/commons-math3.jar ]; then
    curl -fL https://repo.maven.apache.org/maven2/org/apache/commons/commons-math3/3.6.1/commons-math3-3.6.1.jar -o lib/commons-math3.jar
fi
if [ ! -f lib/xchart.jar ]; then
    curl -fL https://repo.maven.apache.org/maven2/org/knowm/xchart/xchart/3.8.8/xchart-3.8.8.jar -o lib/xchart.jar
fi
find src -name '*.java' > fuentes.txt
javac -encoding UTF-8 -cp 'lib/*' -d bin @fuentes.txt
rm fuentes.txt
java -cp 'bin:lib/*' edu.unl.simulacion.vista.Main "$@"
