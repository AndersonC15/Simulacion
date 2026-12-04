package edu.unl.simulacion.vista;
import edu.unl.simulacion.modelo.Experimento.Resultado;
import java.nio.file.*;
import java.io.*;
import java.util.*;

public class Exportacion {
    private static final double EFICIENCIA_TEORICA = 50.0;

    public static void guardar(List<Resultado> resultados, Path salida, long semilla) throws IOException {
        try (BufferedWriter out=Files.newBufferedWriter(salida.resolve("comparacion.csv"))) {
            out.write("Distribucion,Muestras,Media_teorica,Media_experimental,Varianza_teorica,Varianza_experimental,Desv_std_teorica,Desv_std_experimental,Candidatos,Aceptados,Rechazados,Tasa_aceptacion,Eficiencia_teorica\n");
            for (Resultado r : resultados) {
                var s=r.estrategia();
                out.write(String.format(Locale.US,"%s,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%d,%d,%d,%.6f,%.1f%n",
                    s.name(),r.valores().length,s.theoreticalMean(),r.media(),s.theoreticalVariance(),r.varianza(),
                    Math.sqrt(s.theoreticalVariance()),Math.sqrt(r.varianza()),r.candidatos(),r.valores().length,
                    r.candidatos()-r.valores().length,r.eficiencia(),EFICIENCIA_TEORICA));
            }
        }
        Files.writeString(salida.resolve("resumen.txt"),"Semilla: "+semilla+"\nPropuesta g=f; envolvente 2*f. Aceptacion teorica 50%.\nEl rechazo es didactico, no una optimizacion.\nVarianza muestral con divisor N-1.\n");
        mostrarTablas(resultados);
    }

    private static void mostrarTablas(List<Resultado> resultados) {
        System.out.println("\nAPE 10 - COMPARACION ESTADISTICA");
        System.out.printf("%12s %8s %13s %18s %16s %21s %16s %21s%n",
            "Distribucion", "Muestras", "Media_teorica", "Media_experimental",
            "Varianza_teorica", "Varianza_experimental", "Desv_std_teorica", "Desv_std_experimental");
        for (Resultado resultado : resultados) {
            var estrategia = resultado.estrategia();
            double varianzaTeorica = estrategia.theoreticalVariance();
            double varianzaExperimental = resultado.varianza();
            System.out.printf(Locale.US, "%12s %8d %13.6f %18.6f %16.6f %21.6f %16.6f %21.6f%n",
                estrategia.name(), resultado.valores().length, estrategia.theoreticalMean(), resultado.media(),
                varianzaTeorica, varianzaExperimental, Math.sqrt(varianzaTeorica), Math.sqrt(varianzaExperimental));
        }

        System.out.println("\nACEPTACION-RECHAZO (porcentajes)");
        System.out.printf("%12s %10s %9s %10s %15s %18s%n",
            "Distribucion", "Candidatos", "Aceptados", "Rechazados", "Tasa_aceptacion", "Eficiencia_teorica");
        for (Resultado resultado : resultados) {
            int candidatos = resultado.candidatos();
            int aceptados = resultado.valores().length;
            System.out.printf(Locale.US, "%12s %10d %9d %10d %15.4f %18.4f%n",
                resultado.estrategia().name(), candidatos, aceptados, candidatos - aceptados,
                resultado.eficiencia(), EFICIENCIA_TEORICA);
        }
    }
}
