package ec.edu.simulacion.ape08.modelo;

public final class GeneradorLCG implements FuenteUniforme {
    private long estado;

    public GeneradorLCG(long semilla) {
        if (semilla < 1 || semilla >= Parametros.MODULO)
            throw new IllegalArgumentException("La semilla debe estar entre 1 y 2147483646.");
        estado = semilla;
    }

    @Override public double siguiente() {
        // El producto máximo cabe en long; no hay desbordamiento entero.
        estado = Parametros.MULTIPLICADOR * estado % Parametros.MODULO;
        return (double) estado / Parametros.MODULO;
    }
}
