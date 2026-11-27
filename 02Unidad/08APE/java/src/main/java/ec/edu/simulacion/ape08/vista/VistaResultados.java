package ec.edu.simulacion.ape08.vista;

import ec.edu.simulacion.ape08.modelo.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;

public final class VistaResultados implements Vista {
    @Override public void presentar(Resultado resultado, Path salida) throws IOException {
        Files.createDirectories(salida);
        guardar(resultado, salida);
        new VistaGraficas().guardar(resultado, salida);
        System.out.println("APE 08 | Java | Transformada inversa | Varianza con divisor N");
        System.out.print(Files.readString(salida.resolve("resumen.csv")));
        System.out.println("\nPrimeras diez observaciones (i, estado, U, X por tasa):");
        try (var lineas = Files.lines(salida.resolve("muestras.csv"))) {
            lineas.limit(11).forEach(System.out::println);
        }
        System.out.println("Cantidad por distribución: " + resultado.parametros().cantidad()
                + ". Salida: " + salida.toAbsolutePath());
    }

    private void guardar(Resultado resultado, Path salida) throws IOException {
        Parametros p = resultado.parametros();
        List<double[]> valores = resultado.series().stream().map(Serie::valores).toList();
        try (var w = Files.newBufferedWriter(salida.resolve("muestras.csv"), StandardCharsets.UTF_8)) {
            w.write("i,estado,u");
            for (int j = 0; j < p.tasas().size(); j++) w.write(",x_" + j);
            w.newLine();
            for (int i = 0; i < p.cantidad(); i++) {
                double u = valores.getFirst()[i];
                w.write((i + 1) + "," + Math.round(u * Parametros.MODULO) + "," + u);
                for (int j = 1; j < valores.size(); j++) w.write("," + valores.get(j)[i]);
                w.newLine();
            }
        }
        try (var w = Files.newBufferedWriter(salida.resolve("resumen.csv"), StandardCharsets.UTF_8)) {
            w.write("distribucion,lambda,n,media_teorica,media_experimental,varianza_teorica,"
                    + "varianza_experimental,error_media_pct,error_varianza_pct\n");
            for (Serie s : resultado.series()) {
                Distribucion d = s.distribucion();
                Estadisticas e = s.estadisticas();
                w.write(d.nombre() + "," + (d.tasa() == null ? "" : d.tasa()) + "," + e.cantidad()
                        + "," + d.mediaTeorica() + "," + e.media() + "," + d.varianzaTeorica()
                        + "," + e.varianza() + "," + Estadisticas.errorPorcentual(e.media(), d.mediaTeorica())
                        + "," + Estadisticas.errorPorcentual(e.varianza(), d.varianzaTeorica()) + "\n");
            }
        }
        String huella;
        try {
            huella = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest(Files.readAllBytes(salida.resolve("muestras.csv"))));
        } catch (NoSuchAlgorithmException imposible) { throw new AssertionError(imposible); }
        String version = System.getProperty("java.version").replace("\\", "\\\\").replace("\"", "\\\"");
        String json = """
                {
                  "lenguaje": "Java", "version": "%s", "n": %d,
                  "semilla": %d, "a": %d, "c": 0, "m": %d,
                  "tasas": %s, "ddof": 0, "uniformes_compartidos": true,
                  "formula": "-log1p(-u)/lambda", "intervalo_u": "(0,1)",
                  "sha256_muestras": "%s"
                }
                """.formatted(version, p.cantidad(), p.semilla(), Parametros.MULTIPLICADOR,
                        Parametros.MODULO, p.tasas(), huella);
        Files.writeString(salida.resolve("entorno.json"), json, StandardCharsets.UTF_8);
    }
}
