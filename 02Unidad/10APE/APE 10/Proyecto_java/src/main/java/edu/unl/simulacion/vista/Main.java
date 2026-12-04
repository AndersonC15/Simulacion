package edu.unl.simulacion.vista;
import edu.unl.simulacion.controlador.Controlador;
import java.nio.file.Path;
import java.io.IOException;

public class Main {
    public static void main(String[] args) {
        try {
            int cantidad=10000; long semilla=42; Path salida=Path.of("results");
            for (int i=0;i<args.length;i++) {
                if (i+1>=args.length) { throw new IllegalArgumentException("Falta el valor de "+args[i]); }
                switch(args[i]) {
                    case "--cantidad": cantidad=Integer.parseInt(args[++i]); break;
                    case "--semilla": semilla=Long.parseLong(args[++i]); break;
                    case "--salida": salida=Path.of(args[++i]); break;
                    default: throw new IllegalArgumentException("Opcion desconocida: "+args[i]);
                }
            }
            Controlador.ejecutar(cantidad,semilla,salida);
            System.out.println("CSV y graficos: "+salida.toAbsolutePath());
        } catch (IllegalArgumentException | IOException | SecurityException e) {
            System.err.println("No se pudo ejecutar: "+e.getMessage()); System.exit(1);
        }
    }
}
