package ec.edu.simulacion.ape08.modelo;

public record Serie(Distribucion distribucion, double[] valores, Estadisticas estadisticas) {
    public Serie { valores = valores.clone(); }
    @Override public double[] valores() { return valores.clone(); }
}
