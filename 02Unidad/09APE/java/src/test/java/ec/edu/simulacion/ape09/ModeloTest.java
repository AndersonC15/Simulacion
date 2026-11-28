package ec.edu.simulacion.ape09;

import ec.edu.simulacion.ape09.controlador.ControladorExperimento;
import ec.edu.simulacion.ape09.modelo.*;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ModeloTest {
    private static FuenteUniforme fija(double... valores) {
        var i = new AtomicInteger();
        return () -> valores[i.getAndIncrement()];
    }

    @Test void secuenciaMinstdConocida() {
        var g = new GeneradorLCG(1);
        for (long estado : new long[]{16807, 282475249, 1622650073, 984943658, 1144108930}) {
            assertEquals((double) estado / GeneradorLCG.MODULO, g.siguiente());
            assertEquals(estado, g.estado());
        }
    }

    @Test void semillasExtremasYReproducibilidad() {
        for (long semilla : new long[]{1, 123457, GeneradorLCG.MODULO - 1}) {
            var g1 = new GeneradorLCG(semilla);
            var g2 = new GeneradorLCG(semilla);
            for (int i = 0; i < 1000; i++) {
                double u = g1.siguiente();
                assertTrue(u > 0 && u < 1);
                assertEquals(u, g2.siguiente());
            }
        }
        for (long semilla : new long[]{0, -1, GeneradorLCG.MODULO, Long.MAX_VALUE})
            assertThrows(IllegalArgumentException.class, () -> new GeneradorLCG(semilla));
    }

    @Test void parametrosAdversos() {
        for (List<Integer> cantidades : List.of(List.<Integer>of(), List.of(0), List.of(-1),
                List.of(100001), List.of(2, 1), List.of(1, 1), List.of(50000, 50001),
                List.of(1, 2, 3, 4, 5, 6, 7, 8, 9)))
            assertThrows(IllegalArgumentException.class, () -> new Parametros(1, cantidades));
        assertThrows(IllegalArgumentException.class, () -> new Parametros(0, List.of(1)));
        assertThrows(IllegalArgumentException.class, () -> new Parametros(1, null));
        assertEquals(List.of(100000), new Parametros(1, List.of(100000)).cantidades());
    }

    @Test void parametrosDefensivos() {
        var entrada = new ArrayList<>(List.of(1, 2));
        var p = new Parametros(1, entrada);
        entrada.clear();
        assertEquals(List.of(1, 2), p.cantidades());
        assertThrows(UnsupportedOperationException.class, () -> p.cantidades().clear());
    }

    @Test void soporteDensidadesYMomentos() {
        assertEquals(0.5, new Potencia(1).media());
        assertEquals(2.0 / 3, new Potencia(2).media());
        assertEquals(1.0 / 18, new Potencia(2).varianza());
        assertEquals(0.75, new Potencia(3).media());
        assertEquals(3.0 / 80, new Potencia(3).varianza());
        for (int a : List.of(1, 2, 3)) {
            var p = new Potencia(a);
            assertEquals(0, p.densidad(-0.1));
            assertEquals(0, p.densidad(1.1));
            assertEquals(a, p.densidad(1));
            assertThrows(IllegalArgumentException.class, () -> p.densidad(Double.NaN));
        }
        assertThrows(IllegalArgumentException.class, () -> new Potencia(0));
        assertThrows(IllegalArgumentException.class, () -> new Potencia(4));
    }

    @Test void cuantilesDeLaPropuesta() {
        assertEquals(0.25, new Potencia(1).generar(0.25));
        assertEquals(0.5, new Potencia(2).generar(0.25));
        assertEquals(0.5, new Potencia(3).generar(0.125));
    }

    @Test void razonesYCotasAnaliticas() {
        for (Escenario e : Escenario.practica()) {
            for (double x : new double[]{1e-9, 0.125, 0.5, Math.nextDown(1.0)})
                assertEquals(e.clave().equals("cuadratica_uniforme") ? x * x : x, e.razon(x), 2e-16);
            assertEquals(100 / e.m(), e.eficienciaTeorica());
        }
        for (double m : new double[]{1.99, Double.NaN, Double.POSITIVE_INFINITY})
            assertThrows(IllegalArgumentException.class,
                    () -> new Escenario("malo", new Potencia(2), new Potencia(1), m, 2));
        assertThrows(IllegalArgumentException.class,
                () -> new Escenario("malo", new Potencia(2), new Potencia(1), 1, 0));
    }

    @Test void fronteraDeIgualdadSinRedondear() {
        Resultado r = new AceptacionRechazo().ejecutar(Escenario.practica().getFirst(), 2,
                fija(0.25, 0.25, 0.25, Math.nextUp(0.25)));
        assertTrue(r.candidatos().getFirst().aceptado());
        assertFalse(r.candidatos().getLast().aceptado());
        assertEquals(1, r.aceptados());
        assertEquals(1, r.rechazados());
        assertEquals(50, r.eficiencia());
    }

    @Test void fronteraCuadratica() {
        Resultado r = new AceptacionRechazo().ejecutar(Escenario.practica().get(1), 1, fija(0.5, 0.25));
        assertTrue(r.candidatos().getFirst().aceptado());
        assertEquals(0.25, r.candidatos().getFirst().razon());
    }

    @Test void consumoExactoDosN() {
        var contador = new AtomicInteger();
        FuenteUniforme fuente = () -> { contador.incrementAndGet(); return 0.5; };
        Resultado r = new AceptacionRechazo().ejecutar(Escenario.practica().getFirst(), 15, fuente);
        assertEquals(30, contador.get());
        assertEquals(15, r.n());
        assertEquals(15, r.aceptados() + r.rechazados());
    }

    @Test void muestraVaciaYUnitaria() {
        Resultado r = new AceptacionRechazo().ejecutar(Escenario.practica().getFirst(), 1, fija(0.1, 0.9));
        assertEquals(0, r.aceptados());
        assertEquals(1, r.rechazados());
        assertEquals(0, r.eficiencia());
        assertNull(r.estadisticas().media());
        assertNull(r.estadisticas().varianza());
        assertEquals(new Estadisticas(1, 0.3, 0.0), Estadisticas.calcular(List.of(0.3)));
    }

    @Test void welfordValoresConocidos() {
        assertEquals(new Estadisticas(3, 2.0, 2.0 / 3), Estadisticas.calcular(List.of(1.0, 2.0, 3.0)));
        assertThrows(IllegalArgumentException.class, () -> Estadisticas.calcular(List.of(Double.NaN)));
    }

    @Test void fuenteYNInvalidos() {
        for (double u : new double[]{0, 1, -1, 2, Double.NaN, Double.POSITIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class,
                    () -> new AceptacionRechazo().ejecutar(Escenario.practica().getFirst(), 1, fija(u, 0.5)));
            assertThrows(IllegalArgumentException.class,
                    () -> new AceptacionRechazo().ejecutar(Escenario.practica().getFirst(), 1, fija(0.5, u)));
        }
        for (int n : new int[]{0, -1, 100001})
            assertThrows(IllegalArgumentException.class,
                    () -> new AceptacionRechazo().ejecutar(Escenario.practica().getFirst(), n, new GeneradorLCG(1)));
    }

    @Test void envolventeInvalidaNoSeRecorta() {
        Densidad mala = new Densidad() {
            public double densidad(double x) { return 5; }
            public double media() { return 0; }
            public double varianza() { return 0; }
        };
        var e = new Escenario("malo", mala, new Potencia(1), 2, 2);
        assertThrows(IllegalArgumentException.class, () -> e.razon(0.5));
    }

    @Test void prefijosYReinicio() {
        var resultados = new Experimento(new AceptacionRechazo(), Escenario.practica(), GeneradorLCG::new)
                .ejecutar(new Parametros(123457, List.of(3, 17)));
        assertEquals(6, resultados.size());
        for (int i = 0; i < 6; i += 2)
            assertEquals(resultados.get(i).candidatos(), resultados.get(i + 1).candidatos().subList(0, 3));
        assertEquals(resultados.get(0).candidatos().getFirst().v(), resultados.get(4).candidatos().getFirst().v());
    }

    @Test void escenariosVaciosODuplicados() {
        for (List<Escenario> e : List.of(List.<Escenario>of(), List.of(Escenario.practica().getFirst(), Escenario.practica().getFirst())))
            assertThrows(IllegalArgumentException.class, () -> new Experimento(new AceptacionRechazo(), e, GeneradorLCG::new));
    }

    @Test void controladorPorDependencias() throws Exception {
        var recibidas = new AtomicInteger();
        var p = new Parametros(1, List.of(1));
        var controlador = new ControladorExperimento(
                new Experimento(new AceptacionRechazo(), Escenario.practica(), GeneradorLCG::new),
                (parametros, resultados) -> {
                    assertEquals(p, parametros);
                    assertEquals(3, resultados.size());
                    recibidas.incrementAndGet();
                });
        controlador.ejecutar(p);
        assertEquals(1, recibidas.get());
    }
}
