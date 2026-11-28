package ec.edu.simulacion.ape09.vista;

import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.StreamSupport;

/** Serializador del esquema de metadatos: sin bibliotecas durante la ejecución. */
final class Json {
    private Json() { }

    static String texto(Object valor) {
        if (valor == null) return "null";
        if (valor instanceof String s) return citar(s);
        if (valor instanceof Boolean || valor instanceof Number) return valor.toString();
        if (valor instanceof Map<?, ?> mapa)
            return mapa.entrySet().stream().map(e -> citar(e.getKey().toString()) + ":" + texto(e.getValue()))
                    .collect(Collectors.joining(",", "{", "}"));
        if (valor instanceof Iterable<?> lista)
            return StreamSupport.stream(lista.spliterator(), false).map(Json::texto)
                    .collect(Collectors.joining(",", "[", "]"));
        throw new IllegalArgumentException("Tipo no admitido en JSON.");
    }

    private static String citar(String texto) {
        var salida = new StringBuilder("\"");
        for (char c : texto.toCharArray()) {
            if (c == '"' || c == '\\') salida.append('\\').append(c);
            else if (c < 32) salida.append(String.format("\\u%04x", (int) c));
            else salida.append(c);
        }
        return salida.append('"').toString();
    }
}
