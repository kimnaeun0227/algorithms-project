"""Create benchmark comparison plots and representative hull figures."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.convex_hull import andrew_monotone_chain
from src.data_generator import DEFAULT_SEED, DISTRIBUTIONS, generate_points

ALGORITHMS = (
    ("jarvis_march", "Jarvis March"),
    ("graham_scan", "Graham Scan"),
    ("andrew_monotone_chain", "Andrew's Monotone Chain"),
)
COLORS = ("tab:blue", "tab:orange", "tab:green")


def _read_summary(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def _plot_metric(rows: list[dict[str, str]], distribution: str,
                 metric: str, ylabel: str, filename: str,
                 output_dir: Path) -> None:
    selected = [row for row in rows if row["distribution"] == distribution]
    if not selected:
        raise ValueError(f"No summary rows found for distribution {distribution}")

    fig, axis = plt.subplots(figsize=(8, 5))
    for (algorithm, label), color in zip(ALGORITHMS, COLORS):
        algorithm_rows = sorted(
            (row for row in selected if row["algorithm"] == algorithm),
            key=lambda row: int(row["input_size"]),
        )
        if algorithm_rows:
            axis.plot(
                [int(row["input_size"]) for row in algorithm_rows],
                [float(row[metric]) for row in algorithm_rows],
                marker="o", label=label, color=color,
            )
    axis.set_title(f"{distribution.replace('_', ' ').title()}: {ylabel}")
    axis.set_xlabel("Input size (points)")
    axis.set_ylabel(ylabel)
    axis.legend()
    axis.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_dir / filename, dpi=300)
    plt.close(fig)


def _plot_hull(distribution: str, output_dir: Path, size: int,
               seed: int) -> None:
    points = generate_points(distribution, size, seed)
    hull = andrew_monotone_chain(points).hull
    fig, axis = plt.subplots(figsize=(7, 7))
    if points:
        axis.scatter(
            [point[0] for point in points],
            [point[1] for point in points],
            s=10, alpha=0.45, label="Input points",
        )
    if hull:
        outline = list(hull)
        if len(outline) > 2:
            outline.append(outline[0])
        axis.plot(
            [point[0] for point in outline],
            [point[1] for point in outline],
            color="tab:red", linewidth=2, marker="o", markersize=3,
            label=f"Convex hull ({len(hull)} vertices)",
        )
    axis.set_title(f"{distribution.replace('_', ' ').title()} distribution "
                   f"and convex hull")
    axis.set_xlabel("X coordinate")
    axis.set_ylabel("Y coordinate")
    axis.legend()
    axis.set_aspect("equal", adjustable="datalim")
    fig.tight_layout()
    fig.savefig(output_dir / f"{distribution}_hull.png", dpi=300)
    plt.close(fig)


def create_visualizations(results_dir: Path, output_dir: Path,
                          hull_size: int, seed: int) -> None:
    rows = _read_summary(results_dir / "summary.csv")
    output_dir.mkdir(parents=True, exist_ok=True)
    for distribution in DISTRIBUTIONS:
        _plot_metric(
            rows, distribution, "mean_runtime_ms", "Mean runtime (ms)",
            f"{distribution}_runtime.png", output_dir,
        )
        _plot_metric(
            rows, distribution, "mean_cross_products",
            "Mean cross product calls (calls)",
            f"{distribution}_cross_products.png", output_dir,
        )
        _plot_hull(distribution, output_dir, hull_size, seed)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--output-dir", type=Path, default=Path("figures"))
    parser.add_argument("--hull-size", type=int, default=1_000)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    if args.hull_size < 0:
        raise ValueError("--hull-size must be non-negative")
    create_visualizations(
        args.results_dir, args.output_dir, args.hull_size, args.seed,
    )
    print(f"Saved 12 figures to {args.output_dir}")
