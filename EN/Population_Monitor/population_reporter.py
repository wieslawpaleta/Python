from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

from population_analyzer import load_population_df, summarize_population

REPORTS_DIR = Path("reports")

def plot_population_curve(df: pd.DataFrame, output_dir: Path = REPORTS_DIR) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / "population_curve.png"

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df["year"], df["population"] / 1e9, linewidth=2.2)
    ax.set_title("World Population Over Time")
    ax.set_xlabel("Year")
    ax.set_ylabel("Population (Billions)")
    ax.grid(True, linestyle="--", alpha=0.4)

    