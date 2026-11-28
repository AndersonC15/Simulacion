package ec.edu.simulacion.ape09.vista;

import ec.edu.simulacion.ape09.modelo.*;
import java.awt.*;
import java.awt.geom.Path2D;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import javax.imageio.ImageIO;

/** Java2D: gráficas autónomas, sin servidor gráfico ni proceso Python. */
public final class VistaGraficas {
    private static final Color TINTA = new Color(22, 45, 69);
    private static final Color ACEPTADO = new Color(20, 126, 136);
    private static final Color RECHAZADO = new Color(188, 89, 68);
    private static final int ANCHO = 1320, FILA = 400, BINS = 30;

    private record Ejes(int izquierda, int arriba, int ancho, int alto, double ymax) {
        int x(double x) { return izquierda + (int) (x * ancho); }
        int y(double y) { return arriba + alto - (int) (y / ymax * alto); }
    }

    public void guardar(List<Resultado> resultados, Path destino) throws IOException {
        Map<String, List<Resultado>> grupos = new LinkedHashMap<>();
        for (Resultado r : resultados)
            grupos.computeIfAbsent(r.escenario().clave(), clave -> resultados.stream()
                    .filter(t -> t.escenario().clave().equals(clave)).toList());
        for (var entrada : grupos.entrySet()) escenario(entrada.getKey(), entrada.getValue(), destino);
        eficiencia(grupos, destino.resolve("eficiencia.png"));
    }

    private static Graphics2D iniciar(BufferedImage imagen) {
        Graphics2D g = imagen.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g.setColor(Color.WHITE);
        g.fillRect(0, 0, imagen.getWidth(), imagen.getHeight());
        g.setColor(TINTA);
        return g;
    }

    private static void guardar(BufferedImage imagen, Path archivo) throws IOException {
        if (!ImageIO.write(imagen, "png", archivo.toFile())) throw new IOException("No se pudo escribir PNG.");
    }

    private void escenario(String clave, List<Resultado> grupo, Path destino) throws IOException {
        var imagen = new BufferedImage(ANCHO, 65 + FILA * grupo.size(), BufferedImage.TYPE_INT_RGB);
        Graphics2D g = iniciar(imagen);
        try {
            g.setFont(new Font("SansSerif", Font.BOLD, 22));
            g.drawString(clave.replace('_', ' ') + " · aceptación-rechazo", 65, 35);
            for (int fila = 0; fila < grupo.size(); fila++) {
                Resultado r = grupo.get(fila);
                int top = 65 + FILA * fila;
                g.setColor(TINTA);
                g.setFont(new Font("SansSerif", Font.BOLD, 15));
                g.drawString("N=" + r.n() + "; aceptados=" + r.aceptados() + "; rechazados=" + r.rechazados(), 75, top + 20);
                g.drawString("E=" + r.eficiencia() + " %", 750, top + 20);
                g.setFont(new Font("SansSerif", Font.PLAIN, 13));
                g.drawString("Teoría=" + r.escenario().eficienciaTeorica() + " %", 750, top + 43);
                Ejes puntos = new Ejes(80, top + 75, 535, 245, 1);
                ejes(g, puntos, "Candidato X", "Uniforme U");
                for (boolean aceptar : List.of(false, true)) {
                    g.setColor(aceptar ? new Color(20, 126, 136, 105) : new Color(188, 89, 68, 105));
                    for (Candidato c : r.candidatos()) if (c.aceptado() == aceptar) {
                        int x = puntos.x(c.x()), y = puntos.y(c.u());
                        if (aceptar) g.fillOval(x - 1, y - 1, 3, 3);
                        else { g.drawLine(x - 2, y - 2, x + 2, y + 2); g.drawLine(x - 2, y + 2, x + 2, y - 2); }
                    }
                }
                curva(g, puntos, x -> x == 0 ? 0 : x == 1 ? 1 : r.escenario().razon(x));
                g.setFont(new Font("SansSerif", Font.PLAIN, 12));
                g.setColor(ACEPTADO); g.drawString("• Aceptados", 85, top + 44);
                g.setColor(RECHAZADO); g.drawString("× Rechazados", 205, top + 44);
                g.setColor(TINTA); g.drawString("— f(x)/(M g(x))", 350, top + 44);
                histograma(g, r, top);
            }
        } finally { g.dispose(); }
        guardar(imagen, destino.resolve(clave + ".png"));
    }

    private static void ejes(Graphics2D g, Ejes e, String x, String y) {
        g.setFont(new Font("SansSerif", Font.PLAIN, 12));
        for (int i = 0; i <= 4; i++) {
            double fraccion = i / 4.0;
            g.setColor(new Color(229, 234, 238));
            g.drawLine(e.x(0), e.y(e.ymax * fraccion), e.x(1), e.y(e.ymax * fraccion));
            g.setColor(TINTA);
            g.drawString(Double.toString(fraccion), e.x(fraccion) - 13, e.y(0) + 23);
            g.drawString(Double.toString(e.ymax * fraccion), e.x(0) - 43, e.y(e.ymax * fraccion) + 4);
        }
        g.drawLine(e.x(0), e.y(0), e.x(1), e.y(0));
        g.drawLine(e.x(0), e.y(0), e.x(0), e.y(e.ymax));
        g.drawString(x, e.x(0.4), e.y(0) + 47);
        g.drawString(y, e.x(0), e.arriba - 9);
    }

    private static void curva(Graphics2D g, Ejes e, java.util.function.DoubleUnaryOperator funcion) {
        var camino = new Path2D.Double();
        for (int i = 0; i <= 300; i++) {
            double x = i / 300.0;
            if (i == 0) camino.moveTo(e.x(x), e.y(funcion.applyAsDouble(x)));
            else camino.lineTo(e.x(x), e.y(funcion.applyAsDouble(x)));
        }
        g.setColor(TINTA); g.setStroke(new BasicStroke(2)); g.draw(camino); g.setStroke(new BasicStroke(1));
    }

    private static void histograma(Graphics2D g, Resultado r, int top) {
        double[] bins = new double[BINS];
        for (Candidato c : r.candidatos()) if (c.aceptado()) bins[Math.min(BINS - 1, (int) (c.x() * BINS))]++;
        double ymax = r.escenario().objetivo().densidad(1);
        if (r.aceptados() > 0) for (int i = 0; i < BINS; i++) {
            bins[i] /= (double) r.aceptados() / BINS;
            ymax = Math.max(ymax, bins[i]);
        }
        // Se ajusta solo el límite del eje; nunca se redondean datos o estadísticas.
        Ejes e = new Ejes(750, top + 75, 490, 245, Math.ceil(ymax + 0.5));
        ejes(g, e, "Valores aceptados X", "Densidad");
        g.setColor(new Color(107, 181, 189));
        for (int i = 0; i < BINS; i++) {
            int x0 = e.x((double) i / BINS), x1 = e.x((double) (i + 1) / BINS);
            g.fillRect(x0, e.y(bins[i]), x1 - x0 - 1, e.y(0) - e.y(bins[i]));
        }
        curva(g, e, r.escenario().objetivo()::densidad);
        g.setFont(new Font("SansSerif", Font.PLAIN, 12));
        g.drawString("Barras: densidad de aceptados · Curva: f(x)", 810, top + 60);
        if (r.aceptados() == 0) g.drawString("Sin aceptados: histograma no definido", 800, top + 230);
    }

    private static void eficiencia(Map<String, List<Resultado>> grupos, Path destino) throws IOException {
        var imagen = new BufferedImage(1200, 620, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = iniciar(imagen);
        try {
            g.setFont(new Font("SansSerif", Font.BOLD, 21));
            g.drawString("Eficiencia: efecto del objetivo y de la propuesta", 75, 35);
            int top = 90, left = 90, width = 1000, height = 350, leyenda = 0;
            int minN = grupos.values().iterator().next().getFirst().n();
            int maxN = grupos.values().iterator().next().getLast().n();
            Color[] colores = {ACEPTADO, RECHAZADO, new Color(119, 76, 166)};
            g.setFont(new Font("SansSerif", Font.PLAIN, 14));
            for (int i = 0; i <= 4; i++) {
                int y = top + height - i * height / 4;
                g.setColor(new Color(229, 234, 238)); g.drawLine(left, y, left + width, y);
                g.setColor(TINTA); g.drawString(Integer.toString(i * 25), 45, y + 4);
            }
            for (var entrada : grupos.entrySet()) {
                Color color = colores[leyenda]; g.setColor(color);
                int anteriorX = -1, anteriorY = 0;
                for (Resultado r : entrada.getValue()) {
                    int x = left + (maxN == minN ? width / 2 : (int) ((double) (r.n() - minN) / (maxN - minN) * width));
                    int y = top + height - (int) (r.eficiencia() / 100 * height);
                    g.fillOval(x - 4, y - 4, 8, 8);
                    if (anteriorX >= 0) g.drawLine(anteriorX, anteriorY, x, y);
                    anteriorX = x; anteriorY = y;
                    if (leyenda == 0) { g.setColor(TINTA); g.drawString(Integer.toString(r.n()), x - 18, top + height + 25); g.setColor(color); }
                }
                g.setStroke(new BasicStroke(1.5f, BasicStroke.CAP_BUTT, BasicStroke.JOIN_MITER, 10, new float[]{7, 5}, 0));
                int y = top + height - (int) (entrada.getValue().getFirst().escenario().eficienciaTeorica() / 100 * height);
                g.drawLine(left, y, left + width, y); g.setStroke(new BasicStroke(1));
                g.drawString(entrada.getKey() + " · línea continua: experimento; discontinua: teoría", 150, 520 + 26 * leyenda);
                leyenda++;
            }
            g.setColor(TINTA); g.drawString("Aceptación (%)", 80, 70); g.drawString("Candidatos N", 530, 495);
        } finally { g.dispose(); }
        guardar(imagen, destino);
    }
}
