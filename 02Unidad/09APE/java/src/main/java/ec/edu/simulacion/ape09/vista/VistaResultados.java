package ec.edu.simulacion.ape09.vista;

import ec.edu.simulacion.ape09.controlador.Vista;
import ec.edu.simulacion.ape09.modelo.*;
import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;

public final class VistaResultados implements Vista {
    private final Path salida;
    private final VistaGraficas graficas;

    public VistaResultados(Path salida, VistaGraficas graficas) {
        this.salida = salida.toAbsolutePath();
        this.graficas = graficas;
    }

    @Override public void presentar(Parametros p, List<Resultado> resultados) throws IOException {
        Files.createDirectories(salida.getParent());
        Path temporal = Files.createTempDirectory(salida.getParent(), ".ape09-");
        try {
            candidatos(resultados, temporal.resolve("candidatos.csv"));
            resumen(resultados, temporal.resolve("resumen.csv"));
            graficas.guardar(resultados, temporal);
            Map<String, String> archivos = new TreeMap<>();
            try (var rutas = Files.list(temporal)) {
                for (Path archivo : rutas.sorted().toList()) archivos.put(archivo.getFileName().toString(), huella(archivo));
            }
            Map<String, Object> meta = new LinkedHashMap<>();
            meta.put("esquema", 1);
            meta.put("lenguaje", "java");
            meta.put("version", System.getProperty("java.version"));
            meta.put("semilla", p.semilla());
            meta.put("cantidades", p.cantidades());
            meta.put("generador", Map.of("a", GeneradorLCG.MULTIPLICADOR, "c", 0, "m", GeneradorLCG.MODULO));
            meta.put("reinicio_por_corrida", true);
            meta.put("uniformes_por_candidato", 2);
            meta.put("divisor_varianza", "NA");
            meta.put("escenarios", resultados.stream().filter(r -> r.n() == p.cantidades().getFirst())
                    .map(r -> Map.of("clave", r.escenario().clave(), "objetivo_a", ((Potencia) r.escenario().objetivo()).a(),
                            "propuesta_a", ((Potencia) r.escenario().propuesta()).a(), "m", r.escenario().m())).toList());
            meta.put("archivos", archivos);
            Files.writeString(temporal.resolve("entorno.json"), Json.texto(meta) + "\n", StandardCharsets.UTF_8);
            Files.createDirectories(salida);
            try (var rutas = Files.list(temporal)) {
                for (Path archivo : rutas.sorted().toList())
                    Files.move(archivo, salida.resolve(archivo.getFileName()), StandardCopyOption.REPLACE_EXISTING);
            }
        } finally {
            try (var rutas = Files.walk(temporal)) {
                for (Path archivo : rutas.sorted(Comparator.reverseOrder()).toList()) Files.deleteIfExists(archivo);
            }
        }
        System.out.println("APE 09 · Java · aceptación-rechazo de Von Neumann");
        System.out.println("Semilla=" + p.semilla() + "; se reinicia por escenario y N.");
        System.out.println("Escenario | N | Aceptados | Rechazados | E (%) | Teoría (%)");
        for (Resultado r : resultados)
            System.out.println(r.escenario().clave() + " | " + r.n() + " | " + r.aceptados() + " | "
                    + r.rechazados() + " | " + r.eficiencia() + " | " + r.escenario().eficienciaTeorica());
        System.out.println("CSV, metadatos y gráficas: " + salida);
    }

    private static String huella(Path archivo) throws IOException {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(archivo)));
        } catch (NoSuchAlgorithmException error) { throw new IllegalStateException(error); }
    }

    private static void fila(BufferedWriter writer, Object... valores) throws IOException {
        for (int i = 0; i < valores.length; i++) {
            if (i > 0) writer.write(',');
            if (valores[i] != null) writer.write(valores[i].toString());
        }
        writer.newLine();
    }

    private static void candidatos(List<Resultado> resultados, Path archivo) throws IOException {
        try (var writer = Files.newBufferedWriter(archivo, StandardCharsets.UTF_8)) {
            fila(writer, "escenario", "n", "i", "v", "x", "u", "razon", "aceptado");
            for (Resultado r : resultados) for (Candidato c : r.candidatos())
                fila(writer, r.escenario().clave(), r.n(), c.i(), c.v(), c.x(), c.u(), c.razon(), c.aceptado() ? 1 : 0);
        }
    }

    private static void resumen(List<Resultado> resultados, Path archivo) throws IOException {
        try (var writer = Files.newBufferedWriter(archivo, StandardCharsets.UTF_8)) {
            fila(writer, "escenario", "n", "aceptados", "rechazados", "eficiencia", "teorica", "diferencia_pp",
                    "m", "media", "media_teorica", "varianza", "varianza_teorica");
            for (Resultado r : resultados) {
                Escenario e = r.escenario();
                fila(writer, e.clave(), r.n(), r.aceptados(), r.rechazados(), r.eficiencia(), e.eficienciaTeorica(),
                        r.eficiencia() - e.eficienciaTeorica(), e.m(), r.estadisticas().media(), e.objetivo().media(),
                        r.estadisticas().varianza(), e.objetivo().varianza());
            }
        }
    }
}
