package ec.edu.simulacion.ape08.modelo;

public final class Exponencial implements Distribucion {
    private final double tasa;

    public Exponencial(double tasa) {
        if (!Double.isFinite(tasa) || tasa <= 0)
            throw new IllegalArgumentException("Lambda debe ser positivo y finito.");
        double media = 1.0 / tasa;
        if (!Double.isFinite(media * media) || media * media <= 0)
            throw new IllegalArgumentException("Los momentos de lambda no son representables en doble precisión.");
        this.tasa = tasa;
    }

    public String nombre() { return "exponencial"; }
    public Double tasa() { return tasa; }
    public double mediaTeorica() { return 1.0 / tasa; }
    public double varianzaTeorica() { return mediaTeorica() * mediaTeorica(); }
    public double inversa(double u) {
        Distribucion.validarUniforme(u);
        double x = -Math.log1p(-u) / tasa;
        if (!Double.isFinite(x) || x <= 0)
            throw new IllegalArgumentException("La transformación no es representable en doble precisión.");
        return x;
    }
    public double densidad(double x) { return x >= 0 ? tasa * Math.exp(-tasa * x) : 0; }
}
