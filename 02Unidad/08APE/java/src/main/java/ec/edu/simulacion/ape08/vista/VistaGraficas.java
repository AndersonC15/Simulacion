package ec.edu.simulacion.ape08.vista;

import ec.edu.simulacion.ape08.modelo.*;
import java.awt.*;
import java.awt.geom.Path2D;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Path;
import java.util.List;
import java.util.Locale;
import javax.imageio.ImageIO;

/** Java2D: gráficos independientes de Python y sin requerir una pantalla. */
public final class VistaGraficas {
    private static final int ANCHO = 1200, PANEL = 400, BINS = 40;

    public void guardar(Resultado r, Path salida) throws IOException {
        imagen(List.of(r.series().getFirst()), salida.resolve("uniformes.png"),
                "Uniforme U(0,1) · N = " + r.parametros().cantidad(), 1);
        Serie primera = r.series().get(1);
        imagen(List.of(primera), salida.resolve("exponencial.png"),
                "Transformada inversa · Exponencial lambda = " + primera.distribucion().tasa(),
                maximo(primera.valores()));
        List<Serie> exponenciales = r.series().subList(1, r.series().size());
        double xmax = exponenciales.stream().mapToDouble(s -> maximo(s.valores())).max().orElseThrow();
        imagen(exponenciales, salida.resolve("comparacion_lambdas.png"),
                "Efecto de lambda · mismos uniformes y escalas en todos los paneles", xmax);
    }

    private static double maximo(double[] x) {
        double max = 0;
        for (double v : x) max = Math.max(max, v);
        return max;
    }

    private static double[] histograma(double[] x, double xmax) {
        double[] densidades = new double[BINS];
        for (double v : x) {
            int indice = Math.min(BINS - 1, (int) (v / xmax * BINS));
            densidades[indice]++;
        }
        for (int i = 0; i < BINS; i++) densidades[i] /= x.length * (xmax / BINS);
        return densidades;
    }

    private void imagen(List<Serie> series, Path destino, String titulo, double xmax) throws IOException {
        int alto = 60 + PANEL * series.size();
        BufferedImage imagen = new BufferedImage(ANCHO, alto, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = imagen.createGraphics();
        try {
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g.setColor(Color.WHITE);
            g.fillRect(0, 0, ANCHO, alto);
            g.setColor(new Color(30, 45, 65));
            g.setFont(new Font("SansSerif", Font.BOLD, 22));
            g.drawString(titulo, 90, 35);
            List<double[]> histogramas = series.stream().map(s -> histograma(s.valores(), xmax)).toList();
            double ymax = 0;
            for (int i = 0; i < series.size(); i++) {
                ymax = Math.max(ymax, maximo(histogramas.get(i)));
                ymax = Math.max(ymax, series.get(i).distribucion().densidad(0));
            }
            ymax *= 1.15;
            for (int i = 0; i < series.size(); i++)
                panel(g, series.get(i), histogramas.get(i), 60 + i * PANEL, xmax, ymax);
        } finally { g.dispose(); }
        if (!ImageIO.write(imagen, "png", destino.toFile())) throw new IOException("No se pudo escribir PNG.");
    }

    private void panel(Graphics2D g, Serie serie, double[] hist, int top, double xmax, double ymax) {
        int left = 100, width = 1030, ytop = top + 40, height = 270, bottom = ytop + height;
        Distribucion d = serie.distribucion();
        g.setColor(new Color(30, 45, 65));
        g.setFont(new Font("SansSerif", Font.BOLD, 18));
        String detalle = d.tasa() == null ? "Uniforme" : "lambda = " + d.tasa();
        g.drawString(detalle + " · Media teorica = " + d.mediaTeorica()
                + " · Varianza teorica = " + String.format(Locale.ROOT, "%.5g", d.varianzaTeorica()), left, top + 23);
        g.setFont(new Font("SansSerif", Font.PLAIN, 14));
        for (int i = 0; i <= 5; i++) {
            int x = left + i * width / 5, y = bottom - i * height / 5;
            g.setColor(new Color(225, 230, 235));
            g.drawLine(left, y, left + width, y);
            g.setColor(Color.DARK_GRAY);
            g.drawString(String.format(Locale.ROOT, "%.3g", ymax * i / 5), left - 65, y + 4);
            g.drawString(String.format(Locale.ROOT, "%.3g", xmax * i / 5), x - 10, bottom + 23);
        }
        g.setColor(new Color(116, 173, 211));
        for (int i = 0; i < BINS; i++) {
            int x0 = left + i * width / BINS, x1 = left + (i + 1) * width / BINS;
            int h = (int) (hist[i] / ymax * height);
            g.fillRect(x0, bottom - h, x1 - x0 - 1, h);
        }
        Path2D curva = new Path2D.Double();
        for (int i = 0; i <= 500; i++) {
            double x = xmax * i / 500;
            double px = left + width * (x / xmax), py = bottom - height * (d.densidad(x) / ymax);
            if (i == 0) curva.moveTo(px, py); else curva.lineTo(px, py);
        }
        g.setStroke(new BasicStroke(2.5f));
        g.setColor(new Color(188, 70, 45));
        g.draw(curva);
        g.setColor(Color.DARK_GRAY);
        g.setStroke(new BasicStroke(1));
        g.drawLine(left, bottom, left + width, bottom);
        g.drawLine(left, ytop, left, bottom);
        g.drawString("Valor", left + width / 2, bottom + 47);
        g.drawString("Densidad", 14, ytop - 9);
        g.setColor(new Color(116, 173, 211));
        g.fillRect(left + 610, ytop + 10, 20, 14);
        g.setColor(Color.DARK_GRAY);
        g.drawString("Muestra (densidad)", left + 640, ytop + 23);
        g.setColor(new Color(188, 70, 45));
        g.drawLine(left + 810, ytop + 17, left + 840, ytop + 17);
        g.setColor(Color.DARK_GRAY);
        g.drawString("Teoria", left + 850, ytop + 23);
    }
}
