package edu.unl.simulacion.modelo;

import java.util.List;

public final class DistributionFactory {
    private DistributionFactory() {}
    public static List<DistributionStrategy> createAll() {
        return List.of(
            new Strategies.Uniform(), new Strategies.Beta(), new Strategies.Erlang(),
            new Strategies.Triangular(), new Strategies.Exponential(), new Strategies.Gamma(),
            new Strategies.Poisson(), new Strategies.Johnson(), new Strategies.Normal()
        );
    }
}
