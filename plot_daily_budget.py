"""Plot daily imaging time and generated data for the mission study."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RESULTS = Path(__file__).parent / "results" / "imaging"


def make_plot(days, values, title, ylabel, filename, color):
    fig, ax = plt.subplots(figsize=(11, 5), constrained_layout=True)
    ax.bar(days, values, color=color, width=0.8)
    ax.set_title(title)
    ax.set_xlabel("Simulation day")
    ax.set_ylabel(ylabel)
    ax.set_xticks(days)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    ax.set_ylim(bottom=0)
    fig.savefig(RESULTS / filename, dpi=180)
    plt.close(fig)


def main():
    daily = pd.read_csv(RESULTS / "daily_data_budget.csv")
    make_plot(daily.day, daily.imaging_duration_s / 60,
              "Daily imaging duration", "Imaging duration (minutes)",
              "daily_imaging_duration.png", "#237a57")
    make_plot(daily.day, daily.data_mb,
              "Daily uncompressed data generation", "Data generated (MB)",
              "daily_data_generation.png", "#396ba1")
    print(f"Daily plots saved in {RESULTS}")


if __name__ == "__main__":
    main()
