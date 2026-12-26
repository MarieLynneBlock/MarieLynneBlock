"""A berry bush beside the commit tree, with one berry per merged public pull request.

It grows from the same L-system as the tree, only with many short stems from one root.
"""

from __future__ import annotations

import math
import random
from typing import Callable

from generators.garden import lsystem
from nord import NORD13, Theme, esc, text

CENTRE = 722  # the bush stands in the meadow right of the cats
WIDEST = 150  # half the width at which it stops spreading and draws everything smaller instead

WOOD = {"dark": "#8E819F", "light": "#4A3A5C"}  # a shade softer than the tree
# The tree's summer greens, from deep shade to moonlight.
LEAVES = {
    "dark": ("#365E40", "#4A7A4B", "#629259", "#7BAC69", "#93C37B", "#B8D884"),
    "light": ("#2F5A3C", "#3F7047", "#4F7A46", "#617F45", "#76914F", "#8FA65C"),
}
OWN = {"dark": "#D9587F", "light": "#A8325C"}
ELSEWHERE = {"dark": NORD13, "light": "#D9982B"}
STALKS = ((-2.3, 4.6), (2.2, 5.4), (.2, 8.6))  # where the berries of one cluster hang below their twig


def validate(pull_requests: list[dict]) -> None:
    years = [entry["year"] for entry in pull_requests]
    if years != sorted(set(years)):
        raise ValueError("Pull request years must be strictly increasing")
    for entry in pull_requests:
        counts = entry["repositories"].values()
        if not counts or any(isinstance(n, bool) or not isinstance(n, int) or n < 1 for n in counts):
            raise ValueError(f"Invalid pull request count in {entry['year']}")


def _counts(pull_requests: list[dict], login: str) -> tuple[int, int]:
    """Merged pull requests in total, and those merged in someone else's repository."""
    repositories = [item for entry in pull_requests for item in entry["repositories"].items()]
    own = sum(count for name, count in repositories if name.split("/")[0].lower() == login.lower())
    total = sum(count for _, count in repositories)
    return total, total - own


def _size(total: int) -> tuple[float, float]:
    """Half the width of the bush, and its height."""
    half = 14 + 7.4 * math.sqrt(total)
    return half, 1.18 * half


def _layer(total: int, stems: int, spread: float, share: float, rng: random.Random):
    """One row of stems from the root; share is their length compared to the outline of the bush.

    Returns (branches, tips): branches are (x1, y1, x2, y2, forks), tips are (x, y, heading).
    """
    half, height = _size(total)
    iterations = 2
    while stems * 2**iterations < 1.6 * total:
        iterations += 1
    branches, tips = [], []
    for stem in range(stems):
        heading = -90 - spread + 2 * spread * stem / (stems - 1) + rng.uniform(-5, 5)
        segments, leaves = lsystem.turtle(lsystem.expand(iterations), heading, rng)
        across, up = math.cos(math.radians(heading)), math.sin(math.radians(heading))
        outline = 1 / math.hypot(across / half, up / height)
        scale = share * outline * rng.choice((.74, .86, .95, 1.02, 1.12)) * rng.uniform(.96, 1.04) / max(math.hypot(x, y) for x, y, _ in leaves)
        branches.extend(
            (x1 * scale, y1 * scale, x2 * scale, y2 * scale, forks)
            for x1, y1, x2, y2, forks in lsystem.straighten(segments) if max(y1, y2) * scale <= 0
        )
        tips.extend((x * scale, y * scale, turn) for x, y, turn in leaves if y * scale < -4)
    return branches, tips


def _pick(tips: list[tuple[float, float, float]], count: int) -> list[tuple[float, float]]:
    """The tips that bear fruit, each as far as possible from those before it."""
    free = [(x, y) for x, y, _ in tips if y < -13]
    chosen = [min(free, key=lambda tip: abs(tip[0]) + abs(tip[1] - min(y for _, y in free) * .6))]
    distance = [math.dist(tip, chosen[0]) for tip in free]
    while len(chosen) < count:
        best = max(range(len(free)), key=distance.__getitem__)
        chosen.append(free[best])
        distance = [min(old, math.dist(tip, free[best])) for old, tip in zip(distance, free)]
    return chosen


def _stems(branches, tips, layer: int, size: tuple[float, float], rng: random.Random, theme: Theme) -> str:
    parts = []
    wood: dict[int, list[str]] = {}
    for x1, y1, x2, y2, forks in branches:
        wood.setdefault(forks, []).append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    for forks, lines in sorted(wood.items()):
        parts.append(
            f'<path d="{"".join(lines)}" fill="none" stroke="{WOOD[theme.name]}" '
            f'stroke-width="{max(.6, 2.2 * lsystem.WIDTH_DECAY**forks):.2f}" stroke-linecap="round"/>'
        )
    # The same flat, fanned-out strokes as the leaves of the tree: at every tip, and along the outer twigs.
    deepest = max(forks for *_, forks in branches)
    sprouts = [(x, y, turn, 3) for x, y, turn in tips] + [
        (x2, y2, math.degrees(math.atan2(y2 - y1, x2 - x1)), 1)
        for x1, y1, x2, y2, forks in branches if forks >= max(deepest - 2, 1) and y2 < -6
    ]
    shades = LEAVES[theme.name]
    half, height = size
    leaves: dict[tuple[int, float], list[str]] = {}
    for x, y, turn, count in sprouts:
        # The moon stands at the upper right: leaves there catch its light, those low down and at the back do not.
        light = -.08 + .55 * -y / height + .17 * (x / half + 1) + .09 * layer + rng.gauss(0, .15)
        for leaf in range(count):
            angle = math.radians(turn + (rng.uniform(-85, 85) if leaf or count == 1 else rng.uniform(-12, 12)))
            width = rng.choice((2.2, 3, 3, 3.8))
            span = width * rng.uniform(1.5, 2.3)
            shade = min(max(int((light + rng.gauss(0, .06)) * len(shades)), 0), len(shades) - 1)
            leaves.setdefault((shade, width), []).append(
                f"M{x:.1f} {y:.1f}l{math.cos(angle) * span:.1f} {math.sin(angle) * span:.1f}"
            )
    parts.extend(
        f'<path d="{"".join(lines)}" fill="none" stroke="{shades[shade]}" stroke-width="{width}"/>'
        for (shade, width), lines in sorted(leaves.items())
    )
    return "".join(parts)


def render(pull_requests: list[dict], login: str, ground: Callable[[float], float], theme: Theme) -> str:
    validate(pull_requests)
    if not pull_requests:
        return ""
    total, elsewhere = _counts(pull_requests, login)
    rng = random.Random(pull_requests[0]["year"])
    scale = min(1.0, WIDEST / _size(total)[0])
    label = f"{total} merged public pull request{'s' if total != 1 else ''}"
    if elsewhere:
        label += f", {elsewhere} in other people's repositories"
    parts = [
        f'<g class="bush" data-berries="{total}" data-elsewhere="{elsewhere}" '
        f'transform="translate({CENTRE} {ground(CENTRE):.1f}) scale({scale:.3f})"><title>{esc(label)}</title>'
    ]
    stems = min(4 + total // 12, 9)
    tips = []
    for layer, (share, spread) in enumerate(((1, 60), (.84, 66), (.6, 58))):
        branches, grown = _layer(total, stems, spread, share, rng)
        parts.append(_stems(branches, grown, layer, _size(total), rng, theme))
        tips += grown
    # Berries hang in clusters of one to three, on stalks below the fruiting twigs.
    clusters: list[int] = []
    while sum(clusters) < total:
        clusters.append(min(rng.choice((1, 2, 2, 3, 3)), total - sum(clusters)))
    stalks, fruit, caps, index = [], [], [], 0
    for size, (tip_x, tip_y) in zip(clusters, _pick(tips, len(clusters))):
        side = rng.choice((-1, 1))
        for dx, dy in STALKS[:size]:
            berry_x, berry_y = tip_x + side * dx + rng.uniform(-.5, .5), tip_y + dy + rng.uniform(-.6, .6)
            away = (index + 1) * elsewhere // total > index * elsewhere // total
            stalks.append(f"M{tip_x:.1f} {tip_y:.1f}L{berry_x:.1f} {berry_y:.1f}")
            fruit.append(
                f'<circle class="berry" cx="{berry_x:.1f}" cy="{berry_y:.1f}" r="{rng.uniform(1.9, 2.5):.1f}" '
                f'fill="{(ELSEWHERE if away else OWN)[theme.name]}"/>'
            )
            index += 1
        # A leaf on either side of the twig covers the top of the stalks.
        caps.append(f"M{tip_x:.1f} {tip_y:.1f}l-4 1.4M{tip_x:.1f} {tip_y:.1f}l3.8 .8")
    parts.append(
        f'<path d="{"".join(stalks)}" fill="none" stroke="{WOOD[theme.name]}" stroke-width=".6"/>{"".join(fruit)}'
        f'<path d="{"".join(caps)}" fill="none" stroke="{LEAVES[theme.name][3]}" stroke-width="2.2"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def legend(theme: Theme, x: float, y: float) -> str:
    parts = []
    for offset, colour, label in ((0, OWN, "merged PR"), (100, ELSEWHERE, "merged in someone else's repo")):
        parts.append(
            f'<circle cx="{x + offset:g}" cy="{y:g}" r="3" fill="{colour[theme.name]}"/>'
        )
        parts.append(text(x + offset + 10, y + 4, label, theme.text, 11, weight="bold"))
    return "".join(parts)


def caption(pull_requests: list[dict]) -> str:
    total = sum(sum(entry["repositories"].values()) for entry in pull_requests)
    return f"{total:,} merged public pull request{'s' if total != 1 else ''} since {pull_requests[0]['year']}, one berry each"
