"""Independent convex hull implementations with orientation-call counts."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cmp_to_key
from typing import Iterable, TypeAlias

Point: TypeAlias = tuple[float, float]


@dataclass(frozen=True)
class HullResult:
    hull: tuple[Point, ...]
    cross_products: int


def _unique_points(points: Iterable[Point]) -> list[Point]:
    return sorted(set(points))


def _cross(origin: Point, first: Point, second: Point) -> float:
    return ((first[0] - origin[0]) * (second[1] - origin[1])
            - (first[1] - origin[1]) * (second[0] - origin[0]))


def jarvis_march(points: Iterable[Point]) -> HullResult:
    """Return the counterclockwise hull using gift wrapping."""
    unique = _unique_points(points)
    if len(unique) <= 2:
        return HullResult(tuple(unique), 0)

    cross_products = 0
    hull: list[Point] = []
    current = unique[0]
    while True:
        hull.append(current)
        candidate = unique[1] if unique[0] == current else unique[0]
        for point in unique:
            if point == current or point == candidate:
                continue
            cross_products += 1
            turn = _cross(current, candidate, point)
            if turn < 0 or (
                turn == 0
                and _distance_squared(current, point)
                > _distance_squared(current, candidate)
            ):
                candidate = point
        current = candidate
        if current == hull[0]:
            break
    return HullResult(tuple(hull), cross_products)


def graham_scan(points: Iterable[Point]) -> HullResult:
    """Return the counterclockwise hull using a polar-angle stack scan."""
    unique = _unique_points(points)
    if len(unique) <= 2:
        return HullResult(tuple(unique), 0)

    pivot = min(unique, key=lambda point: (point[1], point[0]))
    others = [point for point in unique if point != pivot]
    cross_products = 0

    def compare(first: Point, second: Point) -> int:
        nonlocal cross_products
        cross_products += 1
        turn = _cross(pivot, first, second)
        if turn > 0:
            return -1
        if turn < 0:
            return 1
        first_distance = _distance_squared(pivot, first)
        second_distance = _distance_squared(pivot, second)
        return (first_distance > second_distance) - (
            first_distance < second_distance
        )

    ordered = sorted(others, key=cmp_to_key(compare))
    stack: list[Point] = [pivot]
    for point in ordered:
        while len(stack) >= 2:
            cross_products += 1
            if _cross(stack[-2], stack[-1], point) > 0:
                break
            stack.pop()
        stack.append(point)

    return HullResult(tuple(_rotate_to_lexicographic_minimum(stack)), cross_products)


def andrew_monotone_chain(points: Iterable[Point]) -> HullResult:
    """Return the counterclockwise hull using lower and upper chains."""
    unique = _unique_points(points)
    if len(unique) <= 2:
        return HullResult(tuple(unique), 0)

    cross_products = 0

    def build_chain(sequence: Iterable[Point]) -> list[Point]:
        nonlocal cross_products
        chain: list[Point] = []
        for point in sequence:
            while len(chain) >= 2:
                cross_products += 1
                if _cross(chain[-2], chain[-1], point) > 0:
                    break
                chain.pop()
            chain.append(point)
        return chain

    lower = build_chain(unique)
    upper = build_chain(reversed(unique))
    hull = lower[:-1] + upper[:-1]
    return HullResult(tuple(hull), cross_products)


def _distance_squared(first: Point, second: Point) -> float:
    return ((first[0] - second[0]) ** 2
            + (first[1] - second[1]) ** 2)


def _rotate_to_lexicographic_minimum(hull: list[Point]) -> list[Point]:
    start = min(range(len(hull)), key=hull.__getitem__)
    return hull[start:] + hull[:start]
