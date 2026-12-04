$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
New-Item -ItemType Directory -Force lib, bin | Out-Null
$dependencias = @{
    'commons-math3.jar' = 'https://repo.maven.apache.org/maven2/org/apache/commons/commons-math3/3.6.1/commons-math3-3.6.1.jar'
    'xchart.jar' = 'https://repo.maven.apache.org/maven2/org/knowm/xchart/xchart/3.8.8/xchart-3.8.8.jar'
}
foreach ($nombre in $dependencias.Keys) {
    if (-not (Test-Path "lib/$nombre")) {
        Invoke-WebRequest -Uri $dependencias[$nombre] -OutFile "lib/$nombre"
    }
}
$fuentes = Get-ChildItem src -Filter '*.java' -Recurse | Select-Object -ExpandProperty FullName
javac -encoding UTF-8 -cp 'lib/*' -d bin $fuentes
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
java -cp 'bin;lib/*' edu.unl.simulacion.vista.Main @args
exit $LASTEXITCODE
