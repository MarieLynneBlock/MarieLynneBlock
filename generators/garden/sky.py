"""The night sky: one star per GitHub star, and a moon that glows with the last week's activity.

The phase of the moon is never touched: it is the real one.
"""

from __future__ import annotations

import math
import random

from nord import Theme

MOON = (812, 78, 32)
MAX_STARS = 600  # beyond this the sky is full, and the caption still gives the real number
BRIGHT_WEEK = 100  # contributions in seven days that make the moon glow at its brightest
CSS = (
    "@keyframes twinkle{0%,100%{opacity:1}50%{opacity:.7}}"
    ".stars{animation:twinkle 7s ease-in-out infinite}"
    "@keyframes blink-star{0%,55%,100%{opacity:1}75%{opacity:.2}}"
    ".bright{animation:blink-star 5s ease-in-out infinite}"
    "@media(prefers-reduced-motion:reduce){.stars,.bright{animation:none}}"
)


def validate(sky: dict) -> None:
    for key in ("stars", "week"):
        if isinstance(sky[key], bool) or not isinstance(sky[key], int) or sky[key] < 0:
            raise ValueError(f"Invalid sky count: {key}")


def _positions(count: int, width: int, floor: float) -> list[tuple[float, float]]:
    """Evenly scattered points. Each depends only on earlier ones, so a new star never moves the others."""
    rng = random.Random(1609)
    points: list[tuple[float, float]] = []
    while len(points) < count:
        best, best_distance = None, -1.0
        for _ in range(6):
            x, y = rng.uniform(14, width - 14), rng.uniform(14, floor)
            if (x < 270 and y < 64) or math.hypot(x - MOON[0], y - MOON[1]) < MOON[2] + 16:
                continue  # keep the title and the moon clear
            distance = min((math.hypot(x - a, y - b) for a, b in points), default=math.inf)
            if distance > best_distance:
                best, best_distance = (x, y), distance
        if best:
            points.append(best)
    return points


def stars(count: int, width: int, floor: float, theme: Theme) -> str:
    """Small stars that shimmer a little, and about one in six with four points that glows and blinks."""
    rng = random.Random(27)
    small: list[list[str]] = [[], [], []]
    bright: list[list[str]] = [[], [], [], []]
    glows: list[list[str]] = [[], [], [], []]
    for index, (x, y) in enumerate(_positions(min(count, MAX_STARS), width, floor)):
        size = rng.choice((1.1, 1.2, 1.3, 1.5, 1.6, 4.6))
        if size > 3:
            inner = size * .22
            group = index % 4
            bright[group].append(f"M{x:.1f} {y - size:.1f}" + "".join(
                f"L{x + r * math.sin(a):.1f} {y - r * math.cos(a):.1f}"
                for r, a in ((inner if k % 2 else size, k * math.pi / 4) for k in range(1, 8))
            ) + "Z")
            glows[group].append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="url(#starlight)"/>')
        else:
            small[index % 3].append(
                f"M{x - size:.1f} {y:.1f}a{size} {size} 0 1 0 {2 * size:g} 0a{size} {size} 0 1 0 {-2 * size:g} 0Z"
            )
    parts = [
        f'<defs><radialGradient id="starlight"><stop offset="0" stop-color="{theme.accent}" stop-opacity=".6"/>'
        f'<stop offset=".4" stop-color="{theme.accent}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{theme.accent}" stop-opacity="0"/></radialGradient></defs>'
    ]
    parts.extend(
        f'<path class="stars" data-stars="{len(shapes)}" d="{"".join(shapes)}" fill="{theme.text}" '
        f'style="animation-delay:-{delay}s"/>'
        for shapes, delay in zip(small, (0, 2.3, 4.6)) if shapes
    )
    parts.extend(
        f'<g class="bright" style="animation-duration:{duration}s;animation-delay:-{delay}s">{"".join(halos)}'
        f'<path data-stars="{len(shapes)}" d="{"".join(shapes)}" fill="{theme.text}"/></g>'
        for shapes, halos, duration, delay in zip(bright, glows, (4.3, 5.1, 6.2, 7.4), (0, 1.7, 3.1, 1)) if shapes
    )
    return "".join(parts)


def glow(week: int) -> tuple[float, float]:
    """Radius of the halo and its opacity at the rim of the moon; a quiet week leaves a faint one."""
    strength = min(1.0, math.log1p(week) / math.log1p(BRIGHT_WEEK))
    return 60 + 100 * strength, .15 + .5 * strength


def caption(sky: dict) -> str:
    stars_, week = sky["stars"], sky["week"]
    return (
        f"{stars_:,} star{'s' if stars_ != 1 else ''} in the sky, one per star on my public repositories. "
        f"The moon glows with my last 7 days: {week:,} contribution{'s' if week != 1 else ''}."
    )
