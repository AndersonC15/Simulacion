package ec.edu.simulacion.ape09.modelo;

import java.util.List;

public record Parametros(long semilla, List<Integer> cantidades) {
    public static final List<Integer> CANTIDADES_GUIA = List.of(1000, 5000, 10000);

    public Parametros {
        if (semilla < 1 || semilla >= GeneradorLCG.MODULO)
            throw new IllegalArgumentException("La semilla debe estar entre 1 y 2147483646.");
        if (cantidades == null || cantidades.isEmpty() || cantidades.size() > 8)
            throw new IllegalArgumentException("Indica de 1 a 8 cantidades.");
        int anterior = 0;
        long suma = 0;
        for (Integer n : cantidades) {
            if (n == null || n < 1 || n > 100000)
                throw new IllegalArgumentException("Cada N debe estar entre 1 y 100000.");
            if (n <= anterior)
                throw new IllegalArgumentException("Las cantidades deben ser distintas y estar en orden creciente.");
            anterior = n;
            suma += n;
        }
        if (suma > 100000) throw new IllegalArgumentException("La suma de cantidades no puede superar 100000.");
        cantidades = List.copyOf(cantidades);
    }
}
