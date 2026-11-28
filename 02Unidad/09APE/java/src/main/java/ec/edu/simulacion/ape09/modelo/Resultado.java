package ec.edu.simulacion.ape09.modelo;

import java.util.List;

public record Resultado(Escenario escenario, List<Candidato> candidatos, Estadisticas estadisticas) {
    public Resultado { candidatos = List.copyOf(candidatos); }
    public int n() { return candidatos.size(); }
    public int aceptados() { return estadisticas.cantidad(); }
    public int rechazados() { return n() - aceptados(); }
    public double eficiencia() { return 100.0 * aceptados() / n(); }
}
