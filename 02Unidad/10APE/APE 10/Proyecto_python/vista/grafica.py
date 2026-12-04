import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def guardar_grafica(name, sample, theory, experimental_mean, graph_dir):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    if theory.discrete:
        values, counts = np.unique(sample, return_counts=True)
        ax.bar(values, counts / len(sample), alpha=0.6, label="Frecuencia relativa")
        x = np.arange(max(0, int(sample.min()) - 1), int(sample.max()) + 2)
        ax.plot(x, theory.scipy_distribution.pmf(x), "o-", label="Masa teórica")
    else:
        ax.hist(sample, bins=45, density=True, alpha=0.55, label="Histograma")
        low, high = np.quantile(sample, [0.001, 0.999])
        x = np.linspace(low, high, 500)
        ax.plot(x, theory.scipy_distribution.pdf(x), linewidth=2, label="Densidad teórica")
    ax.axvline(experimental_mean, linestyle="--", label=f"Media experimental = {experimental_mean:.3f}")
    ax.axvline(theory.mean, linestyle=":", linewidth=2, label=f"Media teórica = {theory.mean:.3f}")
    ax.set_title(f"Distribución {name} – n={len(sample):,}")
    ax.set_xlabel("Valor")
    ax.set_ylabel("Densidad / probabilidad")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    filename = name.lower().replace(" ", "_")
    fig.savefig(graph_dir / f"{filename}.png", dpi=140)
    plt.close(fig)
