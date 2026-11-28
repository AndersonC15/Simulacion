package ec.edu.simulacion.ape09.modelo;

@FunctionalInterface
public interface FuenteUniforme {
    double siguiente();

    static void validar(double u) {
        if (!Double.isFinite(u) || u <= 0 || u >= 1)
            throw new IllegalArgumentException("La fuente debe devolver números finitos en (0,1).");
    }
}
