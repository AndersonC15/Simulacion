import math
import unittest

from ape08.modelo import (Estadisticas, Experimento, Exponencial, GeneradorLCG,
                          Parametros, Uniforme, error_porcentual)


class ModeloTest(unittest.TestCase):
    def test_estados_referencia_minstd(self):
        g = GeneradorLCG(1)
        estados = []
        for _ in range(5):
            g.siguiente()
            estados.append(g.estado)
        self.assertEqual(estados, [16807, 282475249, 1622650073, 984943658, 1144108930])

    def test_reproducibilidad_y_extremos_semilla(self):
        for semilla in (1, 123457, 2147483646):
            a, b = GeneradorLCG(semilla), GeneradorLCG(semilla)
            for _ in range(10000):
                u = a.siguiente()
                self.assertEqual(u, b.siguiente())
                self.assertTrue(0 < u < 1)

    def test_cuantiles_y_precision_cerca_de_cero(self):
        self.assertAlmostEqual(Exponencial(0.5).inversa(0.5), 2 * math.log(2))
        self.assertAlmostEqual(Exponencial(2).inversa(1 - math.exp(-2)), 1)
        self.assertTrue(math.isclose(Exponencial(1).inversa(1e-15), 1e-15, rel_tol=1e-14))
        self.assertTrue(math.isfinite(Exponencial(1).inversa(math.nextafter(1, 0))))

    def test_rangos_invalidos(self):
        for u in (0, 1, -0.1, 1.1, math.nan, math.inf, -math.inf):
            for d in (Uniforme(), Exponencial(0.5)):
                with self.subTest(u=u, distribucion=d), self.assertRaises(ValueError):
                    d.inversa(u)
        for tasa in (0, -1, math.nan, math.inf, 1e-300, 1e300, True):
            with self.subTest(tasa=tasa), self.assertRaises(ValueError):
                Exponencial(tasa)

    def test_parametros_invalidos(self):
        casos = ({"semilla": 0}, {"semilla": 2147483647}, {"semilla": True},
                 {"cantidad": 1}, {"cantidad": 1000001}, {"cantidad": 2.5},
                 {"tasas": ()}, {"tasas": (1.0, 1.0)}, {"tasas": (0.0,)})
        for caso in casos:
            with self.subTest(caso=caso), self.assertRaises(ValueError):
                Parametros(**caso)

    def test_estadisticas_con_datos_calculables_a_mano(self):
        s = Estadisticas.calcular((1.0, 2.0, 3.0, 4.0))
        self.assertEqual((s.media, s.varianza), (2.5, 1.25))
        self.assertAlmostEqual(error_porcentual(2.2, 2), 10)
        self.assertEqual(Estadisticas.calcular((5.0, 5.0)).varianza, 0)
        with self.assertRaises(ValueError):
            Estadisticas.calcular((1.0, math.inf))

    def test_estrategias_comparten_la_misma_muestra(self):
        class FuenteControlada:
            llamadas = 0

            def siguiente(self):
                self.llamadas += 1
                return (0.25, 0.5, 0.75, 0.9)[self.llamadas - 1]

        p = Parametros(cantidad=4)
        f = FuenteControlada()
        r = Experimento((Uniforme(), *(Exponencial(t) for t in p.tasas))).ejecutar(p, f)
        self.assertEqual(f.llamadas, 4)
        self.assertEqual(r.series[0].valores, (0.25, 0.5, 0.75, 0.9))
        for i in range(4):
            self.assertEqual(r.series[1].valores[i], 4 * r.series[3].valores[i])
        self.assertAlmostEqual(r.series[1].estadisticas.varianza, 16 * r.series[3].estadisticas.varianza)

    def test_fuente_invalida_y_estrategias_incoherentes(self):
        class FuenteInvalida:
            def siguiente(self): return 1.0

        p = Parametros(cantidad=2, tasas=(1.0,))
        with self.assertRaises(ValueError):
            Experimento((Uniforme(), Exponencial(1))).ejecutar(p, FuenteInvalida())
        with self.assertRaises(ValueError):
            Experimento((Uniforme(), Exponencial(2))).ejecutar(p, GeneradorLCG(1))


if __name__ == "__main__":
    unittest.main()
