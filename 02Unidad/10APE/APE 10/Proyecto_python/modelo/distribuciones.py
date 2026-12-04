from abc import ABC, abstractmethod
from dataclasses import dataclass
import numpy as np
from scipy import stats

@dataclass
class Theoretical:
    mean: float
    variance: float
    scipy_distribution: object
    discrete: bool = False

class DistributionStrategy(ABC):
    name: str
    @abstractmethod
    def sample(self, n: int, rng: np.random.Generator) -> np.ndarray: ...
    @abstractmethod
    def theoretical(self) -> Theoretical: ...

class UniformStrategy(DistributionStrategy):
    name = "Uniforme"
    def sample(self, n, rng): return rng.uniform(0, 10, n)
    def theoretical(self): return Theoretical(5, 100/12, stats.uniform(loc=0, scale=10))

class BetaStrategy(DistributionStrategy):
    name = "Beta"
    def sample(self, n, rng): return rng.beta(2, 5, n)
    def theoretical(self): return Theoretical(2/7, 10/(49*8), stats.beta(2, 5))

class ErlangStrategy(DistributionStrategy):
    name = "Erlang"
    def sample(self, n, rng): return rng.gamma(shape=3, scale=1/2, size=n)
    def theoretical(self): return Theoretical(3/2, 3/4, stats.gamma(a=3, scale=1/2))

class TriangularStrategy(DistributionStrategy):
    name = "Triangular"
    def sample(self, n, rng): return rng.triangular(0, 5, 10, n)
    def theoretical(self): return Theoretical(5, 25/6, stats.triang(c=0.5, loc=0, scale=10))

class ExponentialStrategy(DistributionStrategy):
    name = "Exponencial"
    def sample(self, n, rng): return rng.exponential(scale=1/1.5, size=n)
    def theoretical(self): return Theoretical(1/1.5, 1/(1.5**2), stats.expon(scale=1/1.5))

class GammaStrategy(DistributionStrategy):
    name = "Gamma"
    def sample(self, n, rng): return rng.gamma(shape=2, scale=2, size=n)
    def theoretical(self): return Theoretical(4, 8, stats.gamma(a=2, scale=2))

class PoissonStrategy(DistributionStrategy):
    name = "Poisson"
    def sample(self, n, rng): return rng.poisson(lam=4, size=n)
    def theoretical(self): return Theoretical(4, 4, stats.poisson(mu=4), discrete=True)

class JohnsonStrategy(DistributionStrategy):
    name = "Johnson"
    def sample(self, n, rng):
        z = rng.normal(0, 1, n)
        return np.sinh(z)  # Johnson SU: gamma=0, delta=1, xi=0, lambda=1
    def theoretical(self):
        variance = (np.exp(2) - 1) / 2
        return Theoretical(0, variance, stats.johnsonsu(a=0, b=1, loc=0, scale=1))

class NormalStrategy(DistributionStrategy):
    name = "Normal"
    def sample(self, n, rng): return rng.normal(0, 1, n)
    def theoretical(self): return Theoretical(0, 1, stats.norm(loc=0, scale=1))

class DistributionFactory:
    @staticmethod
    def create_all():
        return [UniformStrategy(), BetaStrategy(), ErlangStrategy(),
                TriangularStrategy(), ExponentialStrategy(), GammaStrategy(),
                PoissonStrategy(), JohnsonStrategy(), NormalStrategy()]
