package edu.unl.simulacion.vista;
import edu.unl.simulacion.modelo.Experimento.Resultado;
import java.nio.file.*;
import java.io.*;
import java.util.*;

public class Exportacion {
    public static void guardar(List<Resultado> resultados, Path salida, long semilla) throws IOException {
        try (BufferedWriter out=Files.newBufferedWriter(salida.resolve("comparacion.csv"))) {
            out.write("Distribucion,Muestras,Media_teorica,Media_experimental,Varianza_teorica,Varianza_experimental,Desv_std_teorica,Desv_std_experimental,Candidatos,Aceptados,Rechazados,Tasa_aceptacion,Eficiencia_teorica\n");
            System.out.println("Distribucion   Media teor.  Media exp.   Var. teor.   Var. exp.   Aceptacion (%)");
            for (Resultado r : resultados) {
                var s=r.estrategia();
                out.write(String.format(Locale.US,"%s,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%d,%d,%d,%.6f,50.0%n",
                    s.name(),r.valores().length,s.theoreticalMean(),r.media(),s.theoreticalVariance(),r.varianza(),
                    Math.sqrt(s.theoreticalVariance()),Math.sqrt(r.varianza()),r.candidatos(),r.valores().length,
                    r.candidatos()-r.valores().length,r.eficiencia()));
                System.out.printf(Locale.US,"%-13s %11.6f %11.6f %11.6f %11.6f %12.4f%n",s.name(),s.theoreticalMean(),r.media(),s.theoreticalVariance(),r.varianza(),r.eficiencia());
            }
        }
        Files.writeString(salida.resolve("resumen.txt"),"Semilla: "+semilla+"\nPropuesta g=f; envolvente 2*f. Aceptacion teorica 50%.\nEl rechazo es didactico, no una optimizacion.\nVarianza muestral con divisor N-1.\n");
    }
}
