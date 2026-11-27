package ec.edu.simulacion.ape08;

import ec.edu.simulacion.ape08.controlador.ControladorExperimento;
import ec.edu.simulacion.ape08.modelo.*;
import ec.edu.simulacion.ape08.vista.VistaResultados;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;

public final class App {
    private App() { }

    public static void main(String[] argumentos) {
        try { ejecutar(argumentos); }
        catch (IllegalArgumentException | IOException error) {
            System.err.println("Error: " + error.getMessage());
            System.exit(2);
        }
    }

    private static void ejecutar(String[] argumentos) throws IOException {
        long semilla = 123457;
        int cantidad = 10000;
        List<Double> tasas = List.of(0.5, 1.0, 2.0);
        Path salida = Path.of("resultados/java");
        Set<String> vistas = new HashSet<>();
        for (int i = 0; i < argumentos.length; i++) {
            String opcion = argumentos[i];
            if (opcion.equals("--help")) {
                System.out.println("Uso: java -jar ape08.jar [--semilla 123457] [--cantidad 10000] "
                        + "[--tasas 0.5,1.0,2.0] [--salida RUTA]");
                return;
            }
            if (++i == argumentos.length) throw new IllegalArgumentException("Falta el valor de " + opcion);
            if (!vistas.add(opcion)) throw new IllegalArgumentException("Opción repetida: " + opcion);
            String valor = argumentos[i];
            switch (opcion) {
                case "--semilla" -> semilla = Long.parseLong(valor);
                case "--cantidad" -> cantidad = Integer.parseInt(valor);
                case "--tasas" -> tasas = Arrays.stream(valor.split(",", -1)).map(Double::parseDouble).toList();
                case "--salida" -> salida = Path.of(valor);
                default -> throw new IllegalArgumentException("Opción desconocida: " + opcion);
            }
        }
        var p = new Parametros(semilla, cantidad, tasas);
        List<Distribucion> distribuciones = new ArrayList<>();
        distribuciones.add(new Uniforme());
        tasas.forEach(t -> distribuciones.add(new Exponencial(t)));
        var controlador = new ControladorExperimento(new Experimento(distribuciones), new VistaResultados());
        controlador.ejecutar(p, new GeneradorLCG(semilla), salida);
    }
}
