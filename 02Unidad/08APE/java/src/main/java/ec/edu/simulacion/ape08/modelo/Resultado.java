package ec.edu.simulacion.ape08.modelo;

import java.util.List;

public record Resultado(Parametros parametros, List<Serie> series) {
    public Resultado { series = List.copyOf(series); }
}
