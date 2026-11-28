import math
import unittest

from ape09.controlador import ControladorExperimento
from ape09.modelo import (AceptacionRechazo, Escenario, Estadisticas, Experimento,
                          GeneradorLCG, MODULO, Parametros, Potencia, escenarios_practica)


class FuenteFija:
    def __init__(self, valores):
        self.valores = iter(valores)
        self.consumidos = 0

    def siguiente(self):
        self.consumidos += 1
        return next(self.valores)


class ModeloTest(unittest.TestCase):
    def test_secuencia_minstd_conocida(self):
        fuente = GeneradorLCG(1)
        for estado in (16807, 282475249, 1622650073, 984943658, 1144108930):
            self.assertEqual(fuente.siguiente(), estado / MODULO)
            self.assertEqual(fuente.estado, estado)

    def test_semillas_limite_y_reproducibilidad(self):
        for semilla in (1, 123457, MODULO - 1):
            f1, f2 = GeneradorLCG(semilla), GeneradorLCG(semilla)
            for _ in range(1000):
                u = f1.siguiente()
                self.assertTrue(0 < u < 1)
                self.assertEqual(u, f2.siguiente())
        for semilla in (0, -1, MODULO, True, 1.5):
            with self.subTest(semilla=semilla), self.assertRaises(ValueError):
                GeneradorLCG(semilla)

    def test_parametros_adversos(self):
        for cantidades in ((), [1000], (0,), (-1,), (True,), (1.5,), (2, 1), (1, 1),
                           (100001,), (50000, 50001), tuple(range(1, 10))):
            with self.subTest(cantidades=cantidades), self.assertRaises(ValueError):
                Parametros(cantidades=cantidades)
        for semilla in (False, 0, MODULO, -20):
            with self.subTest(semilla=semilla), self.assertRaises(ValueError):
                Parametros(semilla=semilla)
        self.assertEqual(Parametros(cantidades=(100000,)).cantidades, (100000,))

    def test_densidades_soporte_y_momentos(self):
        for a, media, var in ((1, 0.5, 1 / 12), (2, 2 / 3, 1 / 18), (3, 3 / 4, 3 / 80)):
            d = Potencia(a)
            self.assertEqual(d.media, media)
            self.assertEqual(d.varianza, var)
            self.assertEqual(d.densidad(-0.1), 0)
            self.assertEqual(d.densidad(1.1), 0)
            self.assertEqual(d.densidad(1), a)
        self.assertEqual(Potencia(2).densidad(0), 0)
        self.assertEqual(Potencia(3).densidad(0.5), 0.75)
        for a in (0, 4, True, 2.0):
            with self.assertRaises(ValueError):
                Potencia(a)

    def test_generacion_de_propuestas(self):
        self.assertEqual(Potencia(1).generar(0.25), 0.25)
        self.assertEqual(Potencia(2).generar(0.25), 0.5)
        self.assertAlmostEqual(Potencia(3).generar(0.125), 0.5, delta=math.ulp(0.5))
        for x in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                Potencia(2).densidad(x)

    def test_cocientes_analiticos_y_cotas(self):
        for e in escenarios_practica():
            for x in (1e-9, 0.125, 0.5, math.nextafter(1, 0)):
                esperado = x * x if e.clave == "cuadratica_uniforme" else x
                self.assertAlmostEqual(e.razon(x), esperado, delta=2e-16)
            self.assertEqual(e.eficiencia_teorica, 100 / e.m)
        for m, cota in ((1.99, 2), (float("nan"), 2), (float("inf"), 2), (1, 0), (2, float("nan"))):
            with self.assertRaises(ValueError):
                Escenario("malo", Potencia(2), Potencia(1), m, cota)

    def test_frontera_acepta_igualdad_no_redondea(self):
        e = escenarios_practica()[0]
        fuente = FuenteFija((0.25, 0.25, 0.25, math.nextafter(0.25, 1)))
        r = AceptacionRechazo().ejecutar(e, 2, fuente)
        self.assertEqual([c.aceptado for c in r.candidatos], [True, False])
        self.assertEqual(fuente.consumidos, 4)
        self.assertEqual((r.aceptados, r.rechazados, r.eficiencia), (1, 1, 50))

    def test_frontera_cuadratica(self):
        r = AceptacionRechazo().ejecutar(escenarios_practica()[1], 1, FuenteFija((0.5, 0.25)))
        self.assertTrue(r.candidatos[0].aceptado)
        self.assertEqual(r.candidatos[0].razon, 0.25)

    def test_muestra_vacia_y_unitaria(self):
        r = AceptacionRechazo().ejecutar(escenarios_practica()[0], 1, FuenteFija((0.1, 0.9)))
        self.assertEqual((r.aceptados, r.rechazados, r.eficiencia), (0, 1, 0))
        self.assertIsNone(r.estadisticas.media)
        self.assertIsNone(r.estadisticas.varianza)
        self.assertEqual(Estadisticas.calcular([0.3]), Estadisticas(1, 0.3, 0))

    def test_welford_con_valores_conocidos(self):
        self.assertEqual(Estadisticas.calcular([1, 2, 3]), Estadisticas(3, 2, 2 / 3))
        with self.assertRaises(ValueError):
            Estadisticas.calcular([float("nan")])

    def test_fuentes_invalidas_y_n_invalido(self):
        for u in (0, 1, -1, 2, True, float("nan"), float("inf")):
            for pareja in ((u, 0.5), (0.5, u)):
                with self.subTest(pareja=pareja), self.assertRaises(ValueError):
                    AceptacionRechazo().ejecutar(escenarios_practica()[0], 1, FuenteFija(pareja))
        for n in (0, -1, 100001, True, 1.5):
            with self.assertRaises(ValueError):
                AceptacionRechazo().ejecutar(escenarios_practica()[0], n, GeneradorLCG(1))

    def test_envolvente_violation_no_se_recorta(self):
        class DensidadInvalida:
            def densidad(self, x):
                return 5.0
        e = Escenario("prueba", DensidadInvalida(), Potencia(1), 2, 2)
        with self.assertRaisesRegex(ValueError, "envolvente"):
            e.razon(0.5)
        class Constante:
            def __init__(self, valor):
                self.valor = valor
            def densidad(self, x):
                return self.valor
        for f, g in ((-1, 1), (math.nan, 1), (math.inf, 1), (1, 0), (1, -1), (1, math.inf)):
            with self.subTest(f=f, g=g), self.assertRaises(ValueError):
                Escenario("invalido", Constante(f), Constante(g), 2, 2).razon(0.5)

    def test_cantidad_de_candidatos_y_prefijos(self):
        resultados = Experimento(AceptacionRechazo(), escenarios_practica(), GeneradorLCG).ejecutar(
            Parametros(cantidades=(3, 17)))
        self.assertEqual(len(resultados), 6)
        for corto, largo in zip(resultados[::2], resultados[1::2]):
            self.assertEqual(corto.candidatos, largo.candidatos[:3])
            self.assertEqual(largo.aceptados + largo.rechazados, 17)
        self.assertEqual([c.v for c in resultados[0].candidatos], [c.v for c in resultados[4].candidatos])

    def test_escenarios_no_vacios_ni_duplicados(self):
        for escenarios in ((), (escenarios_practica()[0],) * 2):
            with self.assertRaises(ValueError):
                Experimento(AceptacionRechazo(), escenarios, GeneradorLCG)

    def test_controlador_inyecta_vista(self):
        recibidos = []
        class VistaMemoria:
            def presentar(self, p, resultados):
                recibidos.append((p, resultados))
        p = Parametros(cantidades=(1,))
        ControladorExperimento(Experimento(AceptacionRechazo(), escenarios_practica(), GeneradorLCG),
                               VistaMemoria()).ejecutar(p)
        self.assertEqual(recibidos[0][0], p)
        self.assertEqual(len(recibidos[0][1]), 3)


if __name__ == "__main__":
    unittest.main()
