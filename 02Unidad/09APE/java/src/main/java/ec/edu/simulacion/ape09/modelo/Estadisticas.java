package ec.edu.simulacion.ape09.modelo;

import java.util.List;

/** Welford; varianza descriptiva con divisor NA. Null para una muestra vacía. */
public record Estadisticas(int cantidad, Double media, Double varianza) {
    public static Estadisticas calcular(List<Double> valores) {
        int n = 0;
        double media = 0, m2 = 0;
        for (double x : valores) {
            if (!Double.isFinite(x)) throw new IllegalArgumentException("Las observaciones deben ser finitas.");
            n++;
            double delta = x - media;
            media += delta / n;
            m2 += delta * (x - media);
        }
        return new Estadisticas(n, n == 0 ? null : media, n == 0 ? null : m2 / n);
    }
}
