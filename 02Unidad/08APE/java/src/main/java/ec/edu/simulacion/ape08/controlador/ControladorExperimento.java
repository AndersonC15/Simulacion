package ec.edu.simulacion.ape08.controlador;

import ec.edu.simulacion.ape08.modelo.*;
import ec.edu.simulacion.ape08.vista.Vista;
import java.io.IOException;
import java.nio.file.Path;

public final class ControladorExperimento {
    private final Experimento experimento;
    private final Vista vista;

    public ControladorExperimento(Experimento experimento, Vista vista) {
        this.experimento = experimento;
        this.vista = vista;
    }

    public Resultado ejecutar(Parametros p, FuenteUniforme fuente, Path salida) throws IOException {
        Resultado resultado = experimento.ejecutar(p, fuente);
        vista.presentar(resultado, salida);
        return resultado;
    }
}
