package ec.edu.simulacion.ape09.modelo;

import java.util.ArrayList;

public final class AceptacionRechazo {
    public Resultado ejecutar(Escenario escenario, int n, FuenteUniforme fuente) {
        if (n < 1 || n > 100000) throw new IllegalArgumentException("N debe estar entre 1 y 100000.");
        var candidatos = new ArrayList<Candidato>(n);
        var aceptados = new ArrayList<Double>();
        for (int i = 1; i <= n; i++) {
            double v = fuente.siguiente(), u = fuente.siguiente();
            FuenteUniforme.validar(v);
            FuenteUniforme.validar(u);
            double x = escenario.propuesta().generar(v), razon = escenario.razon(x);
            boolean aceptar = u <= razon;
            candidatos.add(new Candidato(i, v, x, u, razon, aceptar));
            if (aceptar) aceptados.add(x);
        }
        return new Resultado(escenario, candidatos, Estadisticas.calcular(aceptados));
    }
}
