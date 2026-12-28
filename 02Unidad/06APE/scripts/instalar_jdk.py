#!/usr/bin/env python3
"""Install a verified, project-local Eclipse Temurin JDK when required."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path


APE_DIR = Path(__file__).resolve().parents[1]
POM = APE_DIR / "java" / "pom.xml"
INSTALL_DIR = APE_DIR / ".tools" / "jdk-25"
USER_AGENT = "APE06-JDK-installer/1.0"


def required_release() -> int:
    import xml.etree.ElementTree as ET

    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    value = ET.parse(POM).findtext("m:properties/m:maven.compiler.release", namespaces=ns)
    if not value or not value.isdecimal():
        raise RuntimeError(f"No se pudo leer maven.compiler.release de {POM}")
    return int(value)


def javac_release(java_home: Path) -> int | None:
    javac = java_home / "bin" / "javac"
    if not javac.is_file():
        return None
    result = subprocess.run([str(javac), "-version"], capture_output=True, text=True)
    match = re.search(r"javac\s+(\d+)", result.stdout + result.stderr)
    return int(match.group(1)) if result.returncode == 0 and match else None


def download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=90) as response, destination.open("wb") as output:
        shutil.copyfileobj(response, output)


def platform_slug() -> tuple[str, str]:
    system = platform.system().lower()
    machine = platform.machine().lower()
    os_name = {"linux": "linux", "darwin": "mac"}.get(system)
    arch = {"x86_64": "x64", "amd64": "x64", "aarch64": "aarch64", "arm64": "aarch64"}.get(machine)
    if not os_name or not arch:
        raise RuntimeError(f"Plataforma no soportada para Temurin: {system}/{machine}")
    return os_name, arch


def install(release: int) -> None:
    if INSTALL_DIR.exists():
        raise RuntimeError(
            f"Existe {INSTALL_DIR}, pero no contiene un JDK {release} válido. "
            "Revisa esa carpeta antes de volver a preparar."
        )

    os_name, arch = platform_slug()
    metadata_url = (
        f"https://api.adoptium.net/v3/assets/latest/{release}/hotspot"
        f"?architecture={arch}&image_type=jdk&os={os_name}&vendor=eclipse"
    )
    INSTALL_DIR.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ape06-jdk-", dir=INSTALL_DIR.parent) as temp_name:
        temp = Path(temp_name)
        archive = temp / "temurin.tar.gz"
        print(f"Descargando Eclipse Temurin JDK {release} para {os_name}/{arch}...")
        request = urllib.request.Request(metadata_url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=30) as response:
            assets = json.load(response)
        if not assets:
            raise RuntimeError("Adoptium no publicó un JDK para esta plataforma.")
        package = assets[0]["binary"]["package"]
        expected = package["checksum"].lower()
        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise RuntimeError("Adoptium devolvió un SHA-256 con formato inválido.")
        download(package["link"], archive)
        actual = hashlib.sha256(archive.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError("El SHA-256 del JDK descargado no coincide; se canceló la instalación.")

        unpacked = temp / "unpacked"
        unpacked.mkdir()
        with tarfile.open(archive, "r:gz") as bundle:
            root = unpacked.resolve()
            for member in bundle.getmembers():
                target = (unpacked / member.name).resolve()
                if target != root and root not in target.parents:
                    raise RuntimeError("El archivo JDK contiene una ruta de extracción insegura.")
            bundle.extractall(unpacked, filter="data")
        candidates = [p for p in unpacked.iterdir() if p.is_dir() and (p / "bin" / "javac").is_file()]
        if len(candidates) != 1 or javac_release(candidates[0]) != release:
            raise RuntimeError("El archivo descargado no contiene el JDK esperado.")
        candidates[0].rename(INSTALL_DIR)
    print(f"JDK {release} instalado en {INSTALL_DIR}")


def main() -> int:
    try:
        release = required_release()
        requested = os.environ.get("APE_JDK")
        if requested:
            chosen = Path(requested).expanduser().resolve()
            version = javac_release(chosen)
            if version is not None and version >= release:
                print(f"Usando el JDK indicado en APE_JDK: {chosen} (javac {version})")
                return 0
        else:
            version = javac_release(INSTALL_DIR)
            if version is not None and version >= release:
                print(f"JDK local disponible: {INSTALL_DIR} (javac {version})")
                return 0
            version = javac_release(Path(os.environ.get("JAVA_HOME", "/nonexistent")))
            if version is not None and version >= release:
                print(f"JDK compatible disponible en JAVA_HOME (javac {version})")
                return 0
            system_javac = shutil.which("javac")
            if system_javac:
                version = javac_release(Path(system_javac).resolve().parent.parent)
                if version is not None and version >= release:
                    print(f"JDK compatible disponible en PATH (javac {version})")
                    return 0
        install(release)
        return 0
    except Exception as exc:
        print(f"No se pudo preparar el JDK: {exc}", file=sys.stderr)
        print("Comprueba la conexión o define APE_JDK con la ruta a un JDK compatible.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
