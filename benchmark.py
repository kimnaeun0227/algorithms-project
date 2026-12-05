"""Run the convex hull benchmark and save raw and aggregated CSV results."""

from __future__ import annotations

import argparse
import csv
import statistics
import time
from collections.abc import Callable, Iterable
from collections import defaultdict
from pathlib import Path

from src.convex_hull import (
    HullResult,
    Point,
    andrew_monotone_chain,
    graham_scan,
    jarvis_march,
)
from src.data_generator import (
    DEFAULT_SEED,
    DEFAULT_SIZES,
    DISTRIBUTIONS,
    generate_points,
)

ALGORITHMS: tuple[
    tuple[str, Callable[[Iterable[Point]], HullResult]], ...
] = (
    ("jarvis_march", jarvis_march),
    ("graham_scan", graham_scan),
    ("andrew_monotone_chain", andrew_monotone_chain),
)
RUN_FIELDS = (
    "distribution", "input_size", "repetition", "seed", "algorithm",
    "runtime_ms", "cross_products", "hull_vertices",
)
SUMMARY_FIELDS = (
    "distribution", "input_size", "algorithm", "repeats",
    "mean_runtime_ms", "stddev_runtime_ms", "mean_cross_products",
    "mean_hull_vertices",
)


def _seed_for(base_seed: int, distribution_index: int,
              size_index: int, repetition: int) -> int:
    return base_seed + distribution_index * 1_000_000 + size_index * 10_000 + repetition


def _write_csv(path: Path, fields: tuple[str, ...],
               rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_benchmark(distributions: tuple[str, ...], sizes: tuple[int, ...],
                  repeats: int, base_seed: int, output_dir: Path) -> tuple[int, int]:
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    if not distributions or not sizes:
        raise ValueError("at least one distribution and size are required")
    if any(distribution not in DISTRIBUTIONS for distribution in distributions):
        raise ValueError("all distributions must be supported")
    if any(size < 0 for size in sizes):
        raise ValueError("sizes must be non-negative")

    raw_rows: list[dict[str, object]] = []
    grouped: dict[tuple[str, int, str], list[dict[str, object]]] = defaultdict(list)
    total_datasets = len(distributions) * len(sizes) * repeats
    total_runs = total_datasets * len(ALGORITHMS)
    completed_datasets = 0
    completed_runs = 0
    print(
        f"Starting benchmark: {total_runs} algorithm runs "
        f"({total_datasets} datasets, {repeats} repeats per condition).",
        flush=True,
    )
    for distribution_index, distribution in enumerate(distributions):
        for size_index, size in enumerate(sizes):
            for repetition in range(repeats):
                print(
                    f"Dataset {completed_datasets + 1}/{total_datasets}: "
                    f"{distribution}, n={size}, repeat={repetition + 1}/{repeats}",
                    flush=True,
                )
                seed = _seed_for(base_seed, distribution_index, size_index, repetition)
                points = generate_points(distribution, size, seed)
                results: list[tuple[str, HullResult, float]] = []
                for name, algorithm in ALGORITHMS:
                    start = time.perf_counter()
                    result = algorithm(points)
                    elapsed_ms = (time.perf_counter() - start) * 1_000
                    results.append((name, result, elapsed_ms))
                    completed_runs += 1
                    print(
                        f"  Run {completed_runs}/{total_runs}: {name} "
                        f"completed in {elapsed_ms:.3f} ms.",
                        flush=True,
                    )

                expected_hull = set(results[0][1].hull)
                for name, result, _ in results[1:]:
                    if set(result.hull) != expected_hull:
                        raise AssertionError(
                            f"Hull mismatch for {distribution}, n={size}, "
                            f"repetition={repetition}, algorithm={name}"
                        )

                for name, result, elapsed_ms in results:
                    row: dict[str, object] = {
                        "distribution": distribution,
                        "input_size": size,
                        "repetition": repetition + 1,
                        "seed": seed,
                        "algorithm": name,
                        "runtime_ms": elapsed_ms,
                        "cross_products": result.cross_products,
                        "hull_vertices": len(result.hull),
                    }
                    raw_rows.append(row)
                    grouped[(distribution, size, name)].append(row)
                completed_datasets += 1

    summary_rows: list[dict[str, object]] = []
    for (distribution, size, algorithm), rows in grouped.items():
        runtimes = [float(row["runtime_ms"]) for row in rows]
        cross_products = [int(row["cross_products"]) for row in rows]
        hull_counts = [int(row["hull_vertices"]) for row in rows]
        summary_rows.append({
            "distribution": distribution,
            "input_size": size,
            "algorithm": algorithm,
            "repeats": len(rows),
            "mean_runtime_ms": statistics.mean(runtimes),
            "stddev_runtime_ms": (
                statistics.stdev(runtimes) if len(runtimes) > 1 else 0.0
            ),
            "mean_cross_products": statistics.mean(cross_products),
            "mean_hull_vertices": statistics.mean(hull_counts),
        })

    output_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(output_dir / "per_run.csv", RUN_FIELDS, raw_rows)
    _write_csv(output_dir / "summary.csv", SUMMARY_FIELDS, summary_rows)
    return len(raw_rows), len(summary_rows)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--distributions", nargs="+", choices=DISTRIBUTIONS,
                        default=DISTRIBUTIONS)
    parser.add_argument("--sizes", nargs="+", type=int, default=DEFAULT_SIZES)
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    run_count, condition_count = run_benchmark(
        tuple(args.distributions), tuple(args.sizes), args.repeats,
        args.seed, args.output_dir,
    )
    print(f"Saved {run_count} algorithm runs across {condition_count} conditions "
          f"to {args.output_dir}")
