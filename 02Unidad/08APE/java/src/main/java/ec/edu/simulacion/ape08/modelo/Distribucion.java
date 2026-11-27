package ec.edu.simulacion.ape08.modelo;

/** Strategy: una inversa y sus referencias teóricas. */
public interface Distribucion {
    String nombre();
    Double tasa();
    double mediaTeorica();
    double varianzaTeorica();
    double inversa(double u);
    double densidad(double x);

    static void validarUniforme(double u) {
        if (!Double.isFinite(u) || u <= 0 || u >= 1)
            throw new IllegalArgumentException("U debe ser finito y pertenecer a (0,1).");
    }
}
