import glob
import os

import matplotlib.pyplot as plt

BAR_COLOR = "#2a78d6"


def read_results(folder: str) -> dict[str, float]:
    """Collect 'key: value' lines from all part-* files into a dictionary."""
    result = {}
    for path in glob.glob(f"{folder}/part-*"):
        with open(path) as file:
            for line in file:
                key, value = line.strip().split(": ")
                result[key] = float(value)
    return result


def save_bar_chart(data: dict[str, float], title: str, xlabel: str,
                   ylabel: str, number_format: str, path: str) -> None:
    """Draw one bar per key and save the chart as an image."""
    keys = sorted(data)
    values = [data[key] for key in keys]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(keys, values, color=BAR_COLOR, width=0.6)
    ax.bar_label(bars, fmt=number_format, padding=3)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs("img", exist_ok=True)

    save_bar_chart(read_results("output/quality_distribution"),
                   title="Кількість вин за оцінкою якості",
                   xlabel="Оцінка якості",
                   ylabel="Кількість вин",
                   number_format="%d",
                   path="img/quality_distribution.png")

    save_bar_chart(read_results("output/type_analysis"),
                   title="Середній вміст алкоголю за типом вина",
                   xlabel="Тип вина",
                   ylabel="Алкоголь, % об.",
                   number_format="%.2f",
                   path="img/type_analysis.png")
