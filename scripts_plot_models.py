from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_model_comparison(
    source: str = "models/model_comparison.csv",
    output: str = "reports/figures/model_comparison.png",
) -> None:
    results = pd.read_csv(source).sort_values("mae")
    colors = ["#238b45" if name == "random_forest" else "#969696" if name.startswith("baseline") else "#2c7fb8" for name in results["model"]]
    ax = results.plot.bar(x="model", y="mae", legend=False, color=colors, figsize=(9, 5))
    ax.set_title("Baseline and Candidate Model Comparison")
    ax.set_ylabel("Mean Absolute Error (lower is better)")
    ax.set_xlabel("")
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f", padding=3)
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output, dpi=160)
    plt.close()


if __name__ == "__main__":
    plot_model_comparison()
