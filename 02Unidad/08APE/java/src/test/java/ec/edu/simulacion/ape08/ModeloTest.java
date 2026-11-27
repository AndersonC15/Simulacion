package ec.edu.simulacion.ape08;

import ec.edu.simulacion.ape08.modelo.*;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class ModeloTest {
    @Test void estadosMinstdConocidos() {
        var g = new GeneradorLCG(1);
        for (long esperado : new long[]{16807, 282475249, 1622650073, 984943658, 1144108930})
            assertEquals((double) esperado / Parametros.MODULO, g.siguiente());
    }

    @Test void reproducibilidadYExtremosDeSemilla() {
        for (long semilla : new long[]{1, 123457, 2147483646}) {
            var a = new GeneradorLCG(semilla);
            var b = new GeneradorLCG(semilla);
            for (int i = 0; i < 10000; i++) {
                double u = a.siguiente();
                assertEquals(u, b.siguiente());
                assertTrue(u > 0 && u < 1);
            }
        }
    }

    @Test void cuantilesConocidos() {
        assertEquals(2 * Math.log(2), new Exponencial(0.5).inversa(0.5), 1e-15);
        assertEquals(1, new Exponencial(2).inversa(1 - Math.exp(-2)), 1e-15);
        assertEquals(1e-15, new Exponencial(1).inversa(1e-15), 1e-29);
        assertTrue(Double.isFinite(new Exponencial(1).inversa(Math.nextDown(1.0))));
    }

    @Test void rechazaUniformesFueraDelIntervaloAbierto() {
        for (double u : new double[]{0, 1, -0.1, 1.1, Double.NaN, Double.POSITIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> new Uniforme().inversa(u));
            assertThrows(IllegalArgumentException.class, () -> new Exponencial(1).inversa(u));
        }
    }

    @Test void rechazaTasasInvalidasONoRepresentables() {
        for (double tasa : new double[]{0, -1, Double.NaN, Double.POSITIVE_INFINITY, 1e-300, 1e300})
            assertThrows(IllegalArgumentException.class, () -> new Exponencial(tasa));
    }

    @Test void rechazaParametrosInvalidos() {
        assertThrows(IllegalArgumentException.class, () -> new GeneradorLCG(0));
        assertThrows(IllegalArgumentException.class, () -> new Parametros(1, 1, List.of(1.0)));
        assertThrows(IllegalArgumentException.class, () -> new Parametros(2147483647L, 10, List.of(1.0)));
        assertThrows(IllegalArgumentException.class, () -> new Parametros(1, 1000001, List.of(1.0)));
        assertThrows(IllegalArgumentException.class, () -> new Parametros(1, 10, List.of()));
        assertThrows(IllegalArgumentException.class, () -> new Parametros(1, 10, List.of(1.0, 1.0)));
    }

    @Test void estadisticasConDatosCalculablesAMano() {
        var s = Estadisticas.calcular(new double[]{1, 2, 3, 4});
        assertEquals(2.5, s.media());
        assertEquals(1.25, s.varianza());
        assertEquals(10, Estadisticas.errorPorcentual(2.2, 2), 1e-12);
        assertEquals(0, Estadisticas.calcular(new double[]{5, 5}).varianza());
        assertThrows(IllegalArgumentException.class, () -> Estadisticas.calcular(new double[]{1, Double.NaN}));
    }

    @Test void estrategiasConsumenUnaSolaMuestraUniforme() {
        var p = new Parametros(1, 4, List.of(0.5, 1.0, 2.0));
        var llamadas = new AtomicInteger();
        double[] valores = {0.25, 0.5, 0.75, 0.9};
        var e = new Experimento(List.of(new Uniforme(), new Exponencial(0.5), new Exponencial(1), new Exponencial(2)));
        var r = e.ejecutar(p, () -> valores[llamadas.getAndIncrement()]);
        assertEquals(4, llamadas.get());
        assertArrayEquals(valores, r.series().getFirst().valores());
        double[] x05 = r.series().get(1).valores(), x2 = r.series().get(3).valores();
        for (int i = 0; i < 4; i++) assertEquals(x05[i], 4 * x2[i]);
        assertEquals(r.series().get(1).estadisticas().varianza(),
                16 * r.series().get(3).estadisticas().varianza(), 1e-14);
    }

    @Test void rechazaFuenteInvalidaYEstrategiasIncoherentes() {
        var p = new Parametros(1, 2, List.of(1.0));
        var e = new Experimento(List.of(new Uniforme(), new Exponencial(1)));
        assertThrows(IllegalArgumentException.class, () -> e.ejecutar(p, () -> 1));
        var otro = new Experimento(List.of(new Uniforme(), new Exponencial(2)));
        assertThrows(IllegalArgumentException.class, () -> otro.ejecutar(p, new GeneradorLCG(1)));
    }

    @Test void resultadoNoExponeArreglosMutables() {
        double[] x = {0.1, 0.2};
        var s = new Serie(new Uniforme(), x, Estadisticas.calcular(x));
        x[0] = 10;
        double[] copia = s.valores();
        copia[1] = 20;
        assertArrayEquals(new double[]{0.1, 0.2}, s.valores());
    }
}
