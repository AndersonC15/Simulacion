package ec.edu.simulacion.ape09.controlador;

import ec.edu.simulacion.ape09.modelo.Parametros;
import ec.edu.simulacion.ape09.modelo.Resultado;
import java.io.IOException;
import java.util.List;

public interface Vista {
    void presentar(Parametros parametros, List<Resultado> resultados) throws IOException;
}
