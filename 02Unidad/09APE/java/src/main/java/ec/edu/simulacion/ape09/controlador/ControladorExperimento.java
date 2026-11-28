package ec.edu.simulacion.ape09.controlador;

import ec.edu.simulacion.ape09.modelo.Experimento;
import ec.edu.simulacion.ape09.modelo.Parametros;
import java.io.IOException;

public final class ControladorExperimento {
    private final Experimento experimento;
    private final Vista vista;

    public ControladorExperimento(Experimento experimento, Vista vista) {
        this.experimento = experimento;
        this.vista = vista;
    }

    public void ejecutar(Parametros parametros) throws IOException {
        vista.presentar(parametros, experimento.ejecutar(parametros));
    }
}
