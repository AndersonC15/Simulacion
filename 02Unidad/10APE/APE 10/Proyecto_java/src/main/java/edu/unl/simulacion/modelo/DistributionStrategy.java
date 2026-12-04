package edu.unl.simulacion.modelo;

import org.apache.commons.math3.random.RandomGenerator;

public interface DistributionStrategy {
    String name();
    double sample(RandomGenerator random);
    double theoreticalMean();
    double theoreticalVariance();
    boolean discrete();
    double densityOrMass(double x);
}
