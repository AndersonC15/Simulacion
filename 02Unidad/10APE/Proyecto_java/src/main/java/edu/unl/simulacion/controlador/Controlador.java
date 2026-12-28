package edu.unl.simulacion.controlador;
import edu.unl.simulacion.modelo.*;
import edu.unl.simulacion.vista.*;
import org.apache.commons.math3.random.Well19937c;
import java.nio.file.*;
import java.io.IOException;
import java.util.*;

public class Controlador {
    public static void ejecutar(int n,long semilla,Path salida) throws IOException {
        if (n<2 || n>1000000) { throw new IllegalArgumentException("Cantidad entre 2 y 1000000."); }
        if (semilla<0 || semilla>4294967295L) { throw new IllegalArgumentException("Semilla entre 0 y 4294967295."); }
        Path graficos=salida.resolve("graficos");
        Files.createDirectories(graficos);
        var rng=new Well19937c(semilla);
        List<Experimento.Resultado> resultados=new ArrayList<>();
        for (var estrategia : DistributionFactory.createAll()) {
            var r=Experimento.simular(estrategia,n,rng);
            Grafica.guardar(estrategia,r.valores(),r.media(),graficos);
            resultados.add(r);
        }
        Exportacion.guardar(resultados,salida,semilla);
    }
}
