package ec.edu.simulacion.ape09.modelo;

/** MINSTD; la multiplicación se realiza en long, antes de normalizar. */
public final class GeneradorLCG implements FuenteUniforme {
    public static final long MULTIPLICADOR = 16807;
    public static final long MODULO = 2147483647;
    private long estado;

    public GeneradorLCG(long semilla) {
        if (semilla < 1 || semilla >= MODULO)
            throw new IllegalArgumentException("La semilla debe estar entre 1 y 2147483646.");
        estado = semilla;
    }

    public long estado() { return estado; }

    @Override public double siguiente() {
        estado = MULTIPLICADOR * estado % MODULO;
        return (double) estado / MODULO;
    }
}
