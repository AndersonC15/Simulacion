package edu.unl.simulacion.modelo;

import org.apache.commons.math3.distribution.*;
import org.apache.commons.math3.random.RandomGenerator;

final class Strategies {
    private Strategies() {}

    static class Uniform implements DistributionStrategy {
        public String name(){ return "Uniforme"; }
        public double sample(RandomGenerator r){ return r.nextDouble()*10.0; }
        public double theoreticalMean(){ return 5.0; }
        public double theoreticalVariance(){ return 100.0/12.0; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){ if (x >= 0 && x <= 10) { return 0.1; }
            return 0; }
    }
    static class Beta implements DistributionStrategy {
        private final BetaDistribution d = new BetaDistribution(2,5);
        public String name(){ return "Beta"; }
        public double sample(RandomGenerator r){ return d.inverseCumulativeProbability(Math.max(1e-12, Math.min(1-1e-12, r.nextDouble()))); }
        public double theoreticalMean(){ return 2.0/7.0; }
        public double theoreticalVariance(){ return 10.0/392.0; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){ return d.density(x); }
    }
    static class Erlang implements DistributionStrategy {
        private final GammaDistribution d = new GammaDistribution(3,0.5);
        public String name(){ return "Erlang"; }
        public double sample(RandomGenerator r){ return d.inverseCumulativeProbability(Math.max(1e-12, Math.min(1-1e-12, r.nextDouble()))); }
        public double theoreticalMean(){ return 1.5; }
        public double theoreticalVariance(){ return 0.75; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){ return d.density(x); }
    }
    static class Triangular implements DistributionStrategy {
        public String name(){ return "Triangular"; }
        public double sample(RandomGenerator r){
            double u=r.nextDouble();
            if (u < 0.5) { return 5*Math.sqrt(2*u); }
            return 10-5*Math.sqrt(2*(1-u));
        }
        public double theoreticalMean(){ return 5; }
        public double theoreticalVariance(){ return 25.0/6.0; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){
            if(x<0 || x>10) return 0;
            if (x <= 5) { return x/25.0; }
            return (10-x)/25.0;
        }
    }
    static class Exponential implements DistributionStrategy {
        private final ExponentialDistribution d = new ExponentialDistribution(1.0/1.5);
        public String name(){ return "Exponencial"; }
        public double sample(RandomGenerator r){ return d.inverseCumulativeProbability(Math.max(1e-12, Math.min(1-1e-12, r.nextDouble()))); }
        public double theoreticalMean(){ return 1.0/1.5; }
        public double theoreticalVariance(){ return 1.0/2.25; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){ return d.density(x); }
    }
    static class Gamma implements DistributionStrategy {
        private final GammaDistribution d = new GammaDistribution(2,2);
        public String name(){ return "Gamma"; }
        public double sample(RandomGenerator r){ return d.inverseCumulativeProbability(Math.max(1e-12, Math.min(1-1e-12, r.nextDouble()))); }
        public double theoreticalMean(){ return 4; }
        public double theoreticalVariance(){ return 8; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){ return d.density(x); }
    }
    static class Poisson implements DistributionStrategy {
        private final PoissonDistribution d = new PoissonDistribution(4);
        public String name(){ return "Poisson"; }
        public double sample(RandomGenerator r){ return d.inverseCumulativeProbability(Math.max(1e-12, Math.min(1-1e-12, r.nextDouble()))); }
        public double theoreticalMean(){ return 4; }
        public double theoreticalVariance(){ return 4; }
        public boolean discrete(){ return true; }
        public double densityOrMass(double x){ if (x >= 0 && x == Math.rint(x)) { return d.probability((int)x); }
            return 0; }
    }
    static class Johnson implements DistributionStrategy {
        public String name(){ return "Johnson"; }
        public double sample(RandomGenerator r){ return Math.sinh(r.nextGaussian()); }
        public double theoreticalMean(){ return 0; }
        public double theoreticalVariance(){ return (Math.exp(2)-1)/2.0; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){
            if (!Double.isFinite(x)) return 0;
            double z=Math.log(x + Math.sqrt(x*x + 1.0));
            return Math.exp(-z*z/2.0)/(Math.sqrt(2*Math.PI)*Math.sqrt(1+x*x));
        }
    }
    static class Normal implements DistributionStrategy {
        private final NormalDistribution d = new NormalDistribution(0,1);
        public String name(){ return "Normal"; }
        public double sample(RandomGenerator r){ return r.nextGaussian(); }
        public double theoreticalMean(){ return 0; }
        public double theoreticalVariance(){ return 1; }
        public boolean discrete(){ return false; }
        public double densityOrMass(double x){ return d.density(x); }
    }
}
