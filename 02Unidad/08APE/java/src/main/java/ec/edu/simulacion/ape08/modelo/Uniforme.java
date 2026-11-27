package ec.edu.simulacion.ape08.modelo;

public final class Uniforme implements Distribucion {
    public String nombre() { return "uniforme"; }
    public Double tasa() { return null; }
    public double mediaTeorica() { return 0.5; }
    public double varianzaTeorica() { return 1.0 / 12; }
    public double inversa(double u) { Distribucion.validarUniforme(u); return u; }
    public double densidad(double x) { return x >= 0 && x <= 1 ? 1 : 0; }
}
