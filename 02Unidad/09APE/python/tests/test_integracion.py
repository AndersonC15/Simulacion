import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from ape09.comparacion import comparar, verificar_directorio

BASE = Path(__file__).resolve().parents[2]
JAR = BASE / "java/target/ape09.jar"


class IntegracionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not JAR.is_file():
            raise RuntimeError("Compila Java antes de integrar: mvn -f java/pom.xml verify")
        cls.temporal = TemporaryDirectory(prefix="ape09 QA con espacios ")
        cls.raiz = Path(cls.temporal.name)
        cls.python = cls.raiz / "salida python"
        cls.java = cls.raiz / "salida java"
        cls.comandos = ([sys.executable, "-m", "ape09"],
                        ["java", "-Djava.awt.headless=true", "-jar", str(JAR)])
        for comando, salida in zip(cls.comandos, (cls.python, cls.java)):
            ejecucion = subprocess.run(comando + ["--semilla", "321", "--cantidades", "1,17,257",
                                      "--salida", str(salida)], capture_output=True, text=True, timeout=60, cwd=BASE)
            if ejecucion.returncode:
                raise RuntimeError(ejecucion.stdout + ejecucion.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.temporal.cleanup()

    def copia(self):
        destino = self.raiz / self.id().split(".")[-1]
        shutil.copytree(self.python, destino, dirs_exist_ok=True)
        return destino

    def actualizar_huella(self, ruta, nombre):
        meta = json.loads((ruta / "entorno.json").read_text())
        meta["archivos"][nombre] = hashlib.sha256((ruta / nombre).read_bytes()).hexdigest()
        (ruta / "entorno.json").write_text(json.dumps(meta))

    def cambiar_csv(self, ruta, nombre, cambio):
        archivo = ruta / nombre
        with archivo.open(newline="") as f:
            filas = list(csv.reader(f))
        cambio(filas)
        with archivo.open("w", newline="") as f:
            csv.writer(f).writerows(filas)
        self.actualizar_huella(ruta, nombre)

    def test_comparacion_real_y_rutas_con_espacios(self):
        resultado = comparar(self.python, self.java, self.raiz / "comparacion completa")
        self.assertEqual(resultado["candidatos_por_lenguaje"], 825)
        self.assertEqual(resultado["corridas_por_lenguaje"], 9)

    def test_cli_datos_invalidos(self):
        casos = (["--semilla", "0"], ["--semilla", "2147483647"], ["--semilla", "-1"],
                 ["--semilla", "nan"], ["--semilla", "1_000"], ["--semilla", "1.0"],
                 ["--semilla", "1", "--semilla", "2"], ["--cantidades", "0"],
                 ["--cantidades", "100001"], ["--cantidades", "9999999999"],
                 ["--cantidades", "1,1"], ["--cantidades", "2,1"], ["--cantidades", "1,"],
                 ["--cantidades", ""], ["--cantidades", "50000,50001"],
                 ["--cantidades", "1,2,3,4,5,6,7,8,9"], ["--salida", ""],
                 ["--desconocida", "1"], ["--semilla"], ["--sem", "1"])
        for comando in self.comandos:
            for caso in casos:
                with self.subTest(lenguaje=comando[0], caso=caso):
                    proceso = subprocess.run(comando + caso, capture_output=True, text=True, timeout=20, cwd=BASE)
                    self.assertEqual(proceso.returncode, 2, proceso.stdout + proceso.stderr)
                    self.assertNotIn("Traceback", proceso.stderr)
                    self.assertNotIn("Exception in thread", proceso.stderr)

    def test_cli_ayuda(self):
        for comando in self.comandos:
            r = subprocess.run(comando + ["--help"], capture_output=True, text=True, timeout=20, cwd=BASE)
            self.assertEqual(r.returncode, 0)
            self.assertIn("candidatos", r.stdout)

    def test_semillas_limite_y_cero_aceptados(self):
        for semilla in (1, 2147483646):
            carpetas = []
            for indice, comando in enumerate(self.comandos):
                salida = self.raiz / f"limite-{semilla}-{indice}"
                r = subprocess.run(comando + ["--semilla", str(semilla), "--cantidades", "1",
                                              "--salida", str(salida)], capture_output=True, text=True, timeout=60, cwd=BASE)
                self.assertEqual(r.returncode, 0, r.stderr)
                carpetas.append(salida)
            comparar(*carpetas, self.raiz / f"comparacion-limite-{semilla}")
        vacio = verificar_directorio(self.raiz / "limite-1-0", "python")
        self.assertEqual(vacio.resumen[0]["aceptados"], "0")
        self.assertEqual(vacio.resumen[0]["media"], "")

    def test_archivo_alterado_sin_actualizar_huella(self):
        ruta = self.copia()
        with (ruta / "candidatos.csv").open("a") as archivo:
            archivo.write("alterado\n")
        with self.assertRaisesRegex(ValueError, "Huella"):
            verificar_directorio(ruta, "python")

    def test_candidato_alterado_aun_actualizando_huella(self):
        ruta = self.copia()
        self.cambiar_csv(ruta, "candidatos.csv", lambda filas: filas[1].__setitem__(3, "0.4"))
        with self.assertRaisesRegex(ValueError, "MINSTD"):
            verificar_directorio(ruta, "python")

    def test_decision_alterada(self):
        ruta = self.copia()
        self.cambiar_csv(ruta, "candidatos.csv", lambda filas: filas[1].__setitem__(7, str(1-int(filas[1][7]))))
        with self.assertRaisesRegex(ValueError, "Decisión"):
            verificar_directorio(ruta, "python")

    def test_candidatos_truncados(self):
        ruta = self.copia()
        self.cambiar_csv(ruta, "candidatos.csv", lambda filas: filas.pop())
        with self.assertRaisesRegex(ValueError, "truncado"):
            verificar_directorio(ruta, "python")

    def test_fila_duplicada(self):
        ruta = self.copia()
        self.cambiar_csv(ruta, "candidatos.csv", lambda filas: filas.append(filas[-1]))
        with self.assertRaisesRegex(ValueError, "sobrantes"):
            verificar_directorio(ruta, "python")

    def test_conteo_resumen_alterado(self):
        ruta = self.copia()
        self.cambiar_csv(ruta, "resumen.csv", lambda filas: filas[1].__setitem__(2, "999"))
        with self.assertRaisesRegex(ValueError, "Conteos"):
            verificar_directorio(ruta, "python")

    def test_varianza_alterada(self):
        ruta = self.copia()
        self.cambiar_csv(ruta, "resumen.csv", lambda filas: filas[-1].__setitem__(10, "0.1"))
        with self.assertRaisesRegex(ValueError, "varianza"):
            verificar_directorio(ruta, "python")

    def test_nan_en_csv(self):
        ruta = self.copia()
        self.cambiar_csv(ruta, "candidatos.csv", lambda filas: filas[1].__setitem__(4, "nan"))
        with self.assertRaisesRegex(ValueError, "no finito"):
            verificar_directorio(ruta, "python")

    def test_metadatos_manipulados_y_json_duplicado(self):
        ruta = self.copia()
        archivo = ruta / "entorno.json"
        original = archivo.read_text()
        for campo, valor in (("semilla", 0), ("cantidades", [17, 1]), ("escenarios", []),
                             ("reinicio_por_corrida", False), ("generador", {}),
                             ("generador", {"a": 16807, "c": False, "m": 2147483647}),
                             ("esquema", True)):
            meta = json.loads(original)
            meta[campo] = valor
            archivo.write_text(json.dumps(meta))
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                verificar_directorio(ruta, "python")
        meta = json.loads(original)
        meta["escenarios"][0]["m"] = 2
        archivo.write_text(json.dumps(meta))
        with self.assertRaisesRegex(ValueError, "Tipos"):
            verificar_directorio(ruta, "python")
        archivo.write_text('{"esquema":1,"esquema":1}')
        with self.assertRaisesRegex(ValueError, "repetida"):
            verificar_directorio(ruta, "python")

    def test_png_falso_aun_actualizando_huella(self):
        ruta = self.copia()
        (ruta / "eficiencia.png").write_bytes(b"\x89PNG\r\n\x1a\nsolo cabecera")
        self.actualizar_huella(ruta, "eficiencia.png")
        with self.assertRaises((ValueError, OSError)):
            verificar_directorio(ruta, "python")

    def test_directorios_incompatibles_y_salida_solapada(self):
        with self.assertRaises(ValueError):
            comparar(self.python, self.python, self.raiz / "incorrecta")
        with self.assertRaisesRegex(ValueError, "separada"):
            comparar(self.python, self.java, self.python)

    def test_ruta_salida_es_archivo(self):
        ruta = self.raiz / "no es una carpeta"
        ruta.write_text("conservar")
        for comando in self.comandos:
            r = subprocess.run(comando + ["--cantidades", "1", "--salida", str(ruta)],
                               capture_output=True, text=True, timeout=60, cwd=BASE)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertEqual(ruta.read_text(), "conservar")

    def test_limite_operativo_completo(self):
        carpetas = []
        for indice, comando in enumerate(self.comandos):
            salida = self.raiz / f"limite-operativo-{indice}"
            proceso = subprocess.run(comando + ["--semilla", "2147483646", "--cantidades", "100000",
                                                "--salida", str(salida)], capture_output=True,
                                     text=True, timeout=120, cwd=BASE)
            self.assertEqual(proceso.returncode, 0, proceso.stderr)
            carpetas.append(salida)
        evidencia = comparar(*carpetas, self.raiz / "comparacion-limite-operativo")
        self.assertEqual(evidencia["candidatos_por_lenguaje"], 300000)

    def test_fallo_de_exportacion_preserva_salida_anterior(self):
        from ape09.modelo import AceptacionRechazo, Experimento, GeneradorLCG, Parametros, escenarios_practica
        from ape09.vista import VistaResultados
        class GraficasConFallo:
            def guardar(self, resultados, destino):
                raise OSError("Fallo de escritura simulado")
        salida = self.raiz / "corrida previa"
        salida.mkdir()
        (salida / "resumen.csv").write_text("conservar")
        p = Parametros(cantidades=(1,))
        resultados = Experimento(AceptacionRechazo(), escenarios_practica(), GeneradorLCG).ejecutar(p)
        with self.assertRaises(OSError):
            VistaResultados(salida, GraficasConFallo()).presentar(p, resultados)
        self.assertEqual((salida / "resumen.csv").read_text(), "conservar")
        self.assertFalse((salida / "candidatos.csv").exists())


if __name__ == "__main__":
    unittest.main()
