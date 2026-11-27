package ec.edu.simulacion.ape08.modelo;

public record Estadisticas(int cantidad, double media, double varianza) {
    public static Estadisticas calcular(double[] valores) {
        if (valores.length < 2) throw new IllegalArgumentException("Se requieren dos observaciones.");
        double media = 0, m2 = 0;
        int n = 0;
        for (double x : valores) {
            if (!Double.isFinite(x)) throw new IllegalArgumentException("La muestra debe ser finita.");
            double delta = x - media;
            media += delta / ++n;
            m2 += delta * (x - media);
        }
        double varianza = m2 / n; // Welford, varianza descriptiva: divisor N (ddof=0).
        if (!Double.isFinite(varianza)) throw new IllegalArgumentException("La varianza no es representable.");
        return new Estadisticas(n, media, varianza);
    }

    public static double errorPorcentual(double experimental, double teorico) {
        return Math.abs(experimental / teorico - 1) * 100;
    }
}
