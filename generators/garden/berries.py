"""Berry bushes beside the commit tree: one bush per year, one berry per merged public pull request."""

from __future__ import annotations

import math
import random
from typing import Callable

from nord import NORD13, Theme, esc, text

GOLDEN_ANGLE = math.pi * (3 - math.sqrt(5))
SPACING = 5.6  # distance between neighbouring berries
MARGIN = 13  # leaves around the outermost berry
GAP = 16  # clear ground between two bushes
# Clear ground, from x to x: the meadow right of the cats, then the one between hut and cats.
RIGHT_MEADOW, LEFT_MEADOW = (560, 880), (182, 366)

LEAVES = {"dark": ("#3F6B4A", "#56845A", "#2F5440"), "light": ("#567A48", "#6D8C58", "#3F6147")}
OWN = {"dark": "#E0447F", "light": "#B01E5C"}
ELSEWHERE = {"dark": NORD13, "light": "#F2C14E"}


def validate(pull_requests: list[dict]) -> None:
    years = [entry["year"] for entry in pull_requests]
    if years != sorted(set(years)):
        raise ValueError("Pull request years must be strictly increasing")
    for entry in pull_requests:
        counts = entry["repositories"].values()
        if not counts or any(isinstance(n, bool) or not isinstance(n, int) or n < 1 for n in counts):
            raise ValueError(f"Invalid pull request count in {entry['year']}")


def _counts(entry: dict, login: str) -> tuple[int, int]:
    """Merged pull requests in total, and those merged in someone else's repository."""
    total = sum(entry["repositories"].values())
    own = sum(n for name, n in entry["repositories"].items() if name.split("/")[0].lower() == login.lower())
    return total, total - own


def _radius(count: int) -> float:
    return SPACING * math.sqrt(count) + MARGIN


def _scale(counts: list[int], meadow: tuple[int, int]) -> float:
    if not counts:
        return 1.0
    room = meadow[1] - meadow[0] - GAP * (len(counts) - 1)
    return min(1.0, room / sum(2 * _radius(count) for count in counts))


def _bush(entry: dict, login: str, x: float, ground: float, scale: float, theme: Theme) -> str:
    total, elsewhere = _counts(entry, login)
    rng = random.Random(entry["year"] * 31)
    radius = _radius(total)
    squash = .84
    middle = -radius * squash + 3
    label = f"{entry['year']}: {total} merged public pull request{'s' if total != 1 else ''}"
    if elsewhere:
        label += f", {elsewhere} in other people's repositories"
    parts = [
        f'<g class="bush" data-year="{entry["year"]}" data-berries="{total}" data-elsewhere="{elsewhere}" '
        f'transform="translate({x:.1f} {ground:g}) scale({scale:.3f})"><title>{esc(label)}</title>'
    ]
    # Leaves fill the same spiral as the berries, a little wider, so the outline stays ragged.
    paths = {colour: [] for colour in LEAVES[theme.name]}
    leaves = round(radius**2 / 12)
    for index in range(leaves):
        distance = (radius - 5) * math.sqrt((index + .5) / leaves)
        angle = index * GOLDEN_ANGLE + rng.uniform(-.3, .3)
        cx, cy = distance * math.cos(angle), min(middle + distance * squash * math.sin(angle), -3)
        turn = angle + rng.uniform(-.7, .7)
        dx, dy = 6 * math.cos(turn), 6 * math.sin(turn)
        paths[rng.choice(LEAVES[theme.name])].append(
            f"M{cx - dx:.1f} {cy - dy:.1f}Q{cx - dy * .7:.1f} {cy + dx * .7:.1f} {cx + dx:.1f} {cy + dy:.1f}"
            f"Q{cx + dy * .7:.1f} {cy - dx * .7:.1f} {cx - dx:.1f} {cy - dy:.1f}Z"
        )
    parts.append(
        f'<ellipse cy="{middle:.1f}" rx="{radius - 5:.1f}" ry="{(radius - 5) * squash:.1f}" '
        f'fill="{LEAVES[theme.name][2]}"/>'
    )
    parts.extend(f'<path d="{"".join(shapes)}" fill="{colour}"/>' for colour, shapes in paths.items() if shapes)
    for index in range(total):
        distance = SPACING * math.sqrt(index + .5)
        angle = index * GOLDEN_ANGLE
        away = (index + 1) * elsewhere // total > index * elsewhere // total
        parts.append(
            f'<circle class="berry" cx="{distance * math.cos(angle):.1f}" '
            f'cy="{middle + distance * squash * math.sin(angle):.1f}" r="3" '
            f'fill="{(ELSEWHERE if away else OWN)[theme.name]}" stroke="{theme.bg if theme.name == "dark" else theme.text}" '
            f'stroke-width=".8"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def render(pull_requests: list[dict], login: str, ground: Callable[[float], float], theme: Theme) -> str:
    """All bushes, oldest on the left; the oldest move across the clearing when the right side is full."""
    validate(pull_requests)
    if not pull_requests:
        return ""
    counts = [_counts(entry, login)[0] for entry in pull_requests]
    split = max(
        range(len(counts)),
        key=lambda k: (round(min(_scale(counts[:k], LEFT_MEADOW), _scale(counts[k:], RIGHT_MEADOW)), 3), -k),
    )
    parts = []
    for entries, sizes, meadow in (
        (pull_requests[:split], counts[:split], LEFT_MEADOW),
        (pull_requests[split:], counts[split:], RIGHT_MEADOW),
    ):
        scale = _scale(sizes, meadow)
        used = sum(2 * _radius(size) * scale for size in sizes) + GAP * (len(sizes) - 1)
        x = (meadow[0] + meadow[1] - used) / 2
        for entry, size in zip(entries, sizes):
            half = _radius(size) * scale
            parts.append(_bush(entry, login, x + half, round(ground(x + half), 1), scale, theme))
            x += 2 * half + GAP
    return "".join(parts)


def legend(theme: Theme, x: float, y: float) -> str:
    edge = theme.bg if theme.name == "dark" else theme.text
    parts = []
    for offset, colour, label in ((0, OWN, "merged PR"), (100, ELSEWHERE, "merged in someone else's repo")):
        parts.append(
            f'<circle cx="{x + offset:g}" cy="{y:g}" r="3.5" fill="{colour[theme.name]}" '
            f'stroke="{edge}" stroke-width=".8"/>'
        )
        parts.append(text(x + offset + 10, y + 4, label, theme.text, 11, weight="bold"))
    return "".join(parts)


def caption(pull_requests: list[dict]) -> str:
    years = ", ".join(str(entry["year"]) for entry in pull_requests)
    return f"One berry per merged public pull request, one bush per calendar year, oldest first: {years}."
