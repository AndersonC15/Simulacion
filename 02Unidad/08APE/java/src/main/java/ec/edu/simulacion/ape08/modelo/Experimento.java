package ec.edu.simulacion.ape08.modelo;

import java.util.ArrayList;
import java.util.List;

public final class Experimento {
    private final List<Distribucion> distribuciones;

    public Experimento(List<Distribucion> distribuciones) {
        this.distribuciones = List.copyOf(distribuciones);
    }

    public Resultado ejecutar(Parametros p, FuenteUniforme fuente) {
        if (distribuciones.isEmpty() || !(distribuciones.getFirst() instanceof Uniforme))
            throw new IllegalArgumentException("La primera estrategia debe ser Uniforme.");
        if (!distribuciones.stream().skip(1).map(Distribucion::tasa).toList().equals(p.tasas()))
            throw new IllegalArgumentException("Las estrategias deben corresponder a las tasas configuradas.");
        double[] u = new double[p.cantidad()];
        for (int i = 0; i < u.length; i++) u[i] = fuente.siguiente();
        var series = new ArrayList<Serie>();
        for (Distribucion distribucion : distribuciones) {
            double[] x = new double[u.length];
            for (int i = 0; i < x.length; i++) x[i] = distribucion.inversa(u[i]);
            series.add(new Serie(distribucion, x, Estadisticas.calcular(x)));
        }
        return new Resultado(p, series);
    }
}
