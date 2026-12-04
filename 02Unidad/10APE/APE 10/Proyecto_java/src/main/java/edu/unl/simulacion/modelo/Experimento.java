package edu.unl.simulacion.modelo;
import org.apache.commons.math3.random.RandomGenerator;

public class Experimento {
    public record Resultado(DistributionStrategy estrategia, double[] valores, double media,
                            double varianza, int candidatos) {
        public double eficiencia() { return valores.length*100.0/candidatos; }
    }
    public static Resultado simular(DistributionStrategy estrategia, int n, RandomGenerator rng) {
        if (n < 2 || n > 1000000) { throw new IllegalArgumentException("Cantidad entre 2 y 1000000."); }
        double[] valores = new double[n];
        int aceptados = 0;
        int candidatos = 0;
        // Propuesta g=f y M=2: se acepta con probabilidad 1/2.
        while (aceptados < n) {
            double candidato = estrategia.sample(rng);
            candidatos++;
            if (rng.nextDouble() <= 0.5) { valores[aceptados++] = candidato; }
        }
        double suma = 0;
        for (double x : valores) { suma += x; }
        double media = suma/n;
        double cuadrados = 0;
        for (double x : valores) { cuadrados += (x-media)*(x-media); }
        return new Resultado(estrategia, valores, media, cuadrados/(n-1), candidatos);
    }
}
