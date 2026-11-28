package ec.edu.simulacion.ape09;

import ec.edu.simulacion.ape09.controlador.ControladorExperimento;
import ec.edu.simulacion.ape09.modelo.*;
import ec.edu.simulacion.ape09.vista.VistaGraficas;
import ec.edu.simulacion.ape09.vista.VistaResultados;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;

public final class App {
    private App() { }

    public static void main(String[] args) {
        try { ejecutar(args); }
        catch (IllegalArgumentException | IOException error) {
            System.err.println("Error: " + error.getMessage() + "\nConsulta --help para ver las opciones.");
            System.exit(2);
        }
    }

    private static long entero(String valor) {
        if (!valor.matches("-?[0-9]{1,10}"))
            throw new IllegalArgumentException("Se requiere un entero decimal de hasta diez dígitos.");
        return Long.parseLong(valor);
    }

    private static int cantidad(String valor) {
        long n = entero(valor);
        if (n < 1 || n > 100000)
            throw new IllegalArgumentException("Cada N debe estar entre 1 y 100000.");
        return (int) n;
    }

    private static void ejecutar(String[] args) throws IOException {
        if (Arrays.asList(args).contains("--help") || Arrays.asList(args).contains("-h")) {
            System.out.println("APE 09 · N cuenta candidatos, no aceptados.\n"
                    + "Uso: java -jar ape09.jar [--semilla 123457] [--cantidades 1000,5000,10000] [--salida RUTA]\n"
                    + "Semilla: 1..2147483646. De 1 a 8 cantidades distintas y crecientes; suma <=100000.\n"
                    + "Salida predeterminada: resultados/java. Genera CSV y PNG sin abrir ventanas.");
            return;
        }
        Map<String, String> opciones = new HashMap<>();
        for (int i = 0; i < args.length; i++) {
            String opcion = args[i];
            if (!Set.of("--semilla", "--cantidades", "--salida").contains(opcion))
                throw new IllegalArgumentException("Opción desconocida: " + opcion);
            if (opciones.containsKey(opcion)) throw new IllegalArgumentException("Opción repetida: " + opcion);
            if (++i == args.length) throw new IllegalArgumentException("Falta el valor de " + opcion);
            opciones.put(opcion, args[i]);
        }
        long semilla = entero(opciones.getOrDefault("--semilla", "123457"));
        List<Integer> cantidades = Arrays.stream(opciones.getOrDefault("--cantidades", "1000,5000,10000")
                .split(",", -1)).map(String::strip).map(App::cantidad).toList();
        String ruta = opciones.getOrDefault("--salida", "resultados/java");
        if (ruta.isBlank()) throw new IllegalArgumentException("La ruta de salida no puede estar vacía.");
        var parametros = new Parametros(semilla, cantidades);
        var experimento = new Experimento(new AceptacionRechazo(), Escenario.practica(), GeneradorLCG::new);
        new ControladorExperimento(experimento, new VistaResultados(Path.of(ruta), new VistaGraficas()))
                .ejecutar(parametros);
    }
}
