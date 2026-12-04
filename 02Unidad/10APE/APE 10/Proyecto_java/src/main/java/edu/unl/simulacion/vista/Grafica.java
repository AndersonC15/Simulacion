package edu.unl.simulacion.vista;
import edu.unl.simulacion.modelo.DistributionStrategy;
import org.knowm.xchart.style.markers.SeriesMarkers;

import java.io.IOException;
import java.nio.file.Path;
import org.knowm.xchart.*;
import org.knowm.xchart.style.Styler;

public class Grafica {
    public static void guardar(DistributionStrategy strategy, double[] values, double experimentalMean, Path graphs) throws IOException {
        XYChart chart = new XYChartBuilder().width(900).height(560)
            .title("Distribución " + strategy.name() + " – n=" + values.length)
            .xAxisTitle("Valor").yAxisTitle("Densidad / probabilidad").build();
        chart.getStyler().setLegendPosition(Styler.LegendPosition.OutsideE);
        chart.getStyler().setDefaultSeriesRenderStyle(XYSeries.XYSeriesRenderStyle.Line);
        chart.getStyler().setPlotGridLinesVisible(true);
        if(strategy.discrete()) {
            int max=0; for(double v:values) max=Math.max(max,(int)v);
            double[] x=new double[max+1], y=new double[max+1], freq=new double[max+1];
            for(double v:values) freq[(int)v]++;
            for(int i=0;i<=max;i++){ x[i]=i; y[i]=freq[i]/values.length; }
            double[] bx=new double[4*x.length], by=new double[4*x.length];
            for (int i=0;i<x.length;i++) {
                bx[4*i]=x[i]-0.4; bx[4*i+1]=x[i]-0.4;
                bx[4*i+2]=x[i]+0.4; bx[4*i+3]=x[i]+0.4;
                by[4*i+1]=y[i]; by[4*i+2]=y[i];
            }
            chart.addSeries("Frecuencia relativa",bx,by)
                .setXYSeriesRenderStyle(XYSeries.XYSeriesRenderStyle.Area).setMarker(SeriesMarkers.NONE);
            double[] pmf=new double[max+1];
            for(int i=0;i<=max;i++) pmf[i]=strategy.densityOrMass(i);
            chart.addSeries("Masa teórica",x,pmf);
        } else {
            int bins=45;
            double min=values[0], max=values[0];
            for(double v:values){ min=Math.min(min,v); max=Math.max(max,v); }
            double width=(max-min)/bins;
            if(width==0) width=1;
            double[] centers=new double[bins], density=new double[bins];
            for(int i=0;i<bins;i++) centers[i]=min+(i+0.5)*width;
            for(double v:values){
                int idx=(int)((v-min)/width);
                if(idx>=bins) idx=bins-1;
                if(idx>=0) density[idx]++;
            }
            for(int i=0;i<bins;i++) density[i]/=(values.length*width);
            double[] hx = new double[2*bins+2], hy = new double[2*bins+2];
            hx[0] = min;
            for (int i=0;i<bins;i++) {
                hx[2*i+1] = min+i*width; hy[2*i+1] = density[i];
                hx[2*i+2] = min+(i+1)*width; hy[2*i+2] = density[i];
            }
            hx[hx.length-1] = max;
            chart.addSeries("Histograma (densidad)",hx,hy)
                .setXYSeriesRenderStyle(XYSeries.XYSeriesRenderStyle.Area).setMarker(SeriesMarkers.NONE);
            int points=250;
            double[] tx=new double[points], ty=new double[points];
            for(int i=0;i<points;i++){
                tx[i]=min+(max-min)*i/(points-1.0);
                ty[i]=strategy.densityOrMass(tx[i]);
            }
            chart.addSeries("Densidad teórica",tx,ty).setMarker(SeriesMarkers.NONE);
        }
        chart.addSeries("Media experimental",new double[]{experimentalMean,experimentalMean},
            new double[]{0, maxY(strategy,values)*1.05});
        chart.addSeries("Media teórica",new double[]{strategy.theoreticalMean(),strategy.theoreticalMean()},
            new double[]{0, maxY(strategy,values)*1.05});
        String file=strategy.name().toLowerCase().replace(" ","_")+".png";
        BitmapEncoder.saveBitmap(chart, graphs.resolve(file).toString(), BitmapEncoder.BitmapFormat.PNG);
    }

    private static double maxY(DistributionStrategy s,double[] values) {
        double max=0;
        if(s.discrete()){
            for(int i=0;i<=20;i++) max=Math.max(max,s.densityOrMass(i));
        } else {
            double low=values[0], high=values[0];
            for (double v : values) { low=Math.min(low,v); high=Math.max(high,v); }
            for(int i=0;i<200;i++){
                double x=low+(high-low)*i/199.0;
                max=Math.max(max,s.densityOrMass(x));
            }
        }
        return Math.max(max,0.01);
    }
}
