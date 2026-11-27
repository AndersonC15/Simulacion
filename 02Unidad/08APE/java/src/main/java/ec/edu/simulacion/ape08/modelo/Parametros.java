package ec.edu.simulacion.ape08.modelo;

import java.util.List;
import java.util.HashSet;

public record Parametros(long semilla, int cantidad, List<Double> tasas) {
    public static final long MULTIPLICADOR = 16807;
    public static final long MODULO = 2147483647;

    public Parametros {
        if (semilla < 1 || semilla >= MODULO)
            throw new IllegalArgumentException("La semilla debe estar entre 1 y 2147483646.");
        if (cantidad < 2 || cantidad > 1000000)
            throw new IllegalArgumentException("La cantidad debe estar entre 2 y 1000000.");
        tasas = List.copyOf(tasas);
        if (tasas.isEmpty() || tasas.size() > 10 || new HashSet<>(tasas).size() != tasas.size())
            throw new IllegalArgumentException("Se requieren entre 1 y 10 tasas sin repetir.");
        tasas.forEach(Exponencial::new);
    }
}
