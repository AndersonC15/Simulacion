package ec.edu.simulacion.ape09.modelo;

import java.util.List;
import java.util.Objects;

public record Escenario(String clave, Densidad objetivo, Propuesta propuesta,
                        double m, double cotaDemostrada) {
    public Escenario {
        if (clave == null || !clave.matches("[a-z][a-z0-9_]*"))
            throw new IllegalArgumentException("El escenario necesita un identificador válido.");
        Objects.requireNonNull(objetivo);
        Objects.requireNonNull(propuesta);
        if (!Double.isFinite(m) || !Double.isFinite(cotaDemostrada)
                || cotaDemostrada < 1 || m < cotaDemostrada)
            throw new IllegalArgumentException("M debe cubrir la cota analítica finita, que debe ser >=1.");
    }

    public double razon(double x) {
        FuenteUniforme.validar(x);
        double f = objetivo.densidad(x), g = propuesta.densidad(x);
        if (!Double.isFinite(f) || !Double.isFinite(g) || f < 0 || g <= 0)
            throw new IllegalArgumentException("Las densidades deben ser finitas, f>=0 y g>0.");
        double r = f / (m * g);
        if (!Double.isFinite(r) || r < 0 || r > 1)
            throw new IllegalArgumentException("Envolvente inválida: f/(M*g) debe pertenecer a [0,1].");
        return r;
    }

    public double eficienciaTeorica() { return 100.0 / m; }

    public static List<Escenario> practica() {
        // Cotas demostradas: (a/b)x^(a-b) <= a/b en (0,1], para b<=a.
        return List.of(
            new Escenario("lineal_uniforme", new Potencia(2), new Potencia(1), 2, 2),
            new Escenario("cuadratica_uniforme", new Potencia(3), new Potencia(1), 3, 3),
            new Escenario("cuadratica_lineal", new Potencia(3), new Potencia(2), 1.5, 1.5));
    }
}
