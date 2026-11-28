package ec.edu.simulacion.ape09.modelo;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.function.LongFunction;

public final class Experimento {
    private final AceptacionRechazo algoritmo;
    private final List<Escenario> escenarios;
    private final LongFunction<FuenteUniforme> crearFuente;

    public Experimento(AceptacionRechazo algoritmo, List<Escenario> escenarios,
                       LongFunction<FuenteUniforme> crearFuente) {
        if (escenarios == null || escenarios.isEmpty()
                || new HashSet<>(escenarios.stream().map(Escenario::clave).toList()).size() != escenarios.size())
            throw new IllegalArgumentException("Se requieren escenarios con identificadores distintos.");
        this.algoritmo = algoritmo;
        this.escenarios = List.copyOf(escenarios);
        this.crearFuente = crearFuente;
    }

    public List<Resultado> ejecutar(Parametros p) {
        var resultados = new ArrayList<Resultado>();
        for (Escenario e : escenarios)
            for (int n : p.cantidades())
                resultados.add(algoritmo.ejecutar(e, n, crearFuente.apply(p.semilla())));
        return List.copyOf(resultados);
    }
}
