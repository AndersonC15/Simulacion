package ec.edu.simulacion.ape09.modelo;

/** Beta(a,1), a en {1,2,3}; estrategia de objetivo o propuesta. */
public record Potencia(int a) implements Propuesta {
    public Potencia {
        if (a < 1 || a > 3) throw new IllegalArgumentException("a debe ser 1, 2 o 3.");
    }

    @Override public double densidad(double x) {
        if (!Double.isFinite(x)) throw new IllegalArgumentException("x debe ser finito.");
        if (x < 0 || x > 1) return 0;
        return switch (a) {
            case 1 -> 1.0;
            case 2 -> 2.0 * x;
            default -> 3.0 * x * x;
        };
    }

    @Override public double generar(double v) {
        FuenteUniforme.validar(v);
        return switch (a) {
            case 1 -> v;
            case 2 -> Math.sqrt(v);
            default -> Math.cbrt(v);
        };
    }

    @Override public double media() { return (double) a / (a + 1); }
    @Override public double varianza() { return (double) a / ((a + 1) * (a + 1) * (a + 2)); }
}
