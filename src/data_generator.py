"""Deterministic point-set generators for convex hull experiments."""

from __future__ import annotations

import math
import random

from src.convex_hull import Point

DISTRIBUTIONS = ("random", "circular", "interior_concentrated", "grid")
DEFAULT_SIZES = (100, 1_000, 5_000, 10_000)
DEFAULT_SEED = 2026


def generate_points(distribution: str, size: int, seed: int) -> list[Point]:
    """Generate exactly ``size`` points reproducibly for a named distribution."""
    if distribution not in DISTRIBUTIONS:
        raise ValueError(f"Unknown distribution: {distribution}")
    if size < 0:
        raise ValueError("size must be non-negative")

    rng = random.Random(seed)
    if distribution == "random":
        return [(rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0))
                for _ in range(size)]
    if distribution == "circular":
        return [
            (math.cos(angle), math.sin(angle))
            for angle in (rng.uniform(0.0, 2.0 * math.pi) for _ in range(size))
        ]
    if distribution == "interior_concentrated":
        points = []
        for _ in range(size):
            angle = rng.uniform(0.0, 2.0 * math.pi)
            radius = rng.random() ** 2
            points.append((radius * math.cos(angle), radius * math.sin(angle)))
        return points

    columns = math.ceil(math.sqrt(size))
    return [
        (float(index % columns), float(index // columns))
        for index in range(size)
    ]
