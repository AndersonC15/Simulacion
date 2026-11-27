package ec.edu.simulacion.ape08.vista;

import ec.edu.simulacion.ape08.modelo.Resultado;
import java.io.IOException;
import java.nio.file.Path;

public interface Vista {
    void presentar(Resultado resultado, Path salida) throws IOException;
}
