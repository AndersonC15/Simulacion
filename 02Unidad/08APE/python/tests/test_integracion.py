import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import pandas as pd
from ape08.comparacion import comparar

BASE = Path(__file__).resolve().parents[2]


class IntegracionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporal = tempfile.TemporaryDirectory(prefix="ape08 integración ")
        cls.raiz = Path(cls.temporal.name)
        cls.python, cls.java = cls.raiz / "python", cls.raiz / "java"
        jar = BASE / "java/target/ape08.jar"
        if not jar.is_file():
            raise RuntimeError("Compila Java con Maven antes de ejecutar la integración; no se omite esta prueba.")
        opciones = ["--cantidad", "257", "--semilla", "321", "--tasas", "0.25,1,3"]
        for comando, salida in (([sys.executable, "-m", "ape08"], cls.python),
                                (["java", "-Djava.awt.headless=true", "-jar", str(jar)], cls.java)):
            subprocess.run([*comando, *opciones, "--salida", str(salida)], check=True,
                           capture_output=True, text=True, timeout=60)

    @classmethod
    def tearDownClass(cls):
        cls.temporal.cleanup()

    def copia(self):
        destino = self.raiz / self._testMethodName
        shutil.copytree(self.python, destino)
        return destino

    def actualizar_huella(self, carpeta):
        meta = json.loads((carpeta / "entorno.json").read_text())
        meta["sha256_muestras"] = hashlib.sha256((carpeta / "muestras.csv").read_bytes()).hexdigest()
        (carpeta / "entorno.json").write_text(json.dumps(meta))

    def test_equivalencia_completa_con_otros_parametros_y_rutas_con_espacios(self):
        v = comparar(self.python, self.java, self.raiz / "comparacion")
        self.assertEqual(v["filas_por_lenguaje"], 257)
        self.assertEqual(v["transformaciones_por_lenguaje"], 771)
        self.assertTrue(v["uniformes_identicos"])

    def test_detecta_transformacion_manipulada_aunque_actualicen_la_huella(self):
        p = self.copia()
        datos = pd.read_csv(p / "muestras.csv", converters={c: float for c in ("u", "x_0", "x_1", "x_2")})
        datos.loc[200, "x_1"] += 0.01
        datos.to_csv(p / "muestras.csv", index=False)
        self.actualizar_huella(p)
        with self.assertRaisesRegex(ValueError, "transformada"):
            comparar(p, self.java)

    def test_detecta_estado_manipulado(self):
        p = self.copia()
        datos = pd.read_csv(p / "muestras.csv", converters={c: float for c in ("u", "x_0", "x_1", "x_2")})
        datos.loc[200, "estado"] += 1
        datos.to_csv(p / "muestras.csv", index=False)
        self.actualizar_huella(p)
        with self.assertRaisesRegex(ValueError, "recurrencia"):
            comparar(p, self.java)

    def test_detecta_resumen_manipulado(self):
        p = self.copia()
        datos = pd.read_csv(p / "resumen.csv")
        datos.loc[1, "varianza_experimental"] += 0.1
        datos.to_csv(p / "resumen.csv", index=False)
        with self.assertRaisesRegex(ValueError, "estadísticas"):
            comparar(p, self.java)

    def test_detecta_truncamiento_y_nan(self):
        p = self.copia()
        datos = pd.read_csv(p / "muestras.csv", converters={c: float for c in ("u", "x_0", "x_1", "x_2")})
        datos.iloc[:-1].to_csv(p / "muestras.csv", index=False)
        self.actualizar_huella(p)
        with self.assertRaisesRegex(ValueError, "cantidad"):
            comparar(p, self.java)
        datos.loc[200, "x_0"] = float("nan")
        datos.to_csv(p / "muestras.csv", index=False)
        self.actualizar_huella(p)
        with self.assertRaisesRegex(ValueError, "no finitos"):
            comparar(p, self.java)

    def test_cli_rechaza_entradas_invalidas_sin_crear_resultados(self):
        for opcion, valor in (("--tasas", "0"), ("--tasas", "NaN"), ("--cantidad", "1"),
                              ("--semilla", "0"), ("--tasas", "1,1")):
            for comando in ([sys.executable, "-m", "ape08"],
                            ["java", "-jar", str(BASE / "java/target/ape08.jar")]):
                salida = self.raiz / "no debe crearse"
                proceso = subprocess.run([*comando, opcion, valor, "--salida", str(salida)],
                                         capture_output=True, text=True, timeout=30)
                with self.subTest(comando=comando[0], opcion=opcion, valor=valor):
                    self.assertEqual(proceso.returncode, 2, proceso.stderr)
                    self.assertIn("Error", proceso.stderr)
                    self.assertFalse(salida.exists())


if __name__ == "__main__":
    unittest.main()
