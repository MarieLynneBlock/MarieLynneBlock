"""Scenery around the commit tree: moon, distant pines, mist, fireflies, a hut and two cats.

Only the moon carries data: it shows the real phase on the day the history was refreshed,
and its halo is as bright as the caller asks for.
"""

from __future__ import annotations

import math
import random

import grimoire
from nord import NORD13, Theme

CSS = (
    "@keyframes drift{0%,100%{transform:translateX(-30px)}50%{transform:translateX(30px)}}"
    ".mist{animation:drift 26s ease-in-out infinite}"
    "@keyframes glow{0%,100%{opacity:0;transform:translate(0,0)}50%{opacity:.95;transform:translate(8px,-14px)}}"
    ".firefly{opacity:.5;animation:glow 6s ease-in-out infinite}"
    "@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}"
    ".eyes{animation:blink 5.5s linear infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes tail{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(9deg)}}"
    ".tail{animation:tail 4s ease-in-out infinite}"
    "@keyframes smoke{0%{transform:translate(0,0);opacity:0}25%{opacity:.5}100%{transform:translate(14px,-46px);opacity:0}}"
    ".smoke{animation:smoke 7s ease-out infinite}"
    "@media(prefers-reduced-motion:reduce)"
    "{.mist,.firefly,.eyes,.tail,.smoke{animation:none}}"
)


def ground(x: float, width: int, base: float) -> float:
    """Height of the forest floor at x: gentle bumps, and a low mound under the commit tree."""
    bumps = 2.6 * math.sin(x / 83 + 1) + 1.7 * math.sin(x / 37) + .8 * math.sin(x / 15 + 2)
    mound = 9 * math.exp(-(((x - width / 2) / 95) ** 2))
    return base + 14 + bumps - mound


def _blend(top: str, bottom: str, share: float) -> str:
    return "#" + "".join(
        f"{round(int(top[i:i + 2], 16) * share + int(bottom[i:i + 2], 16) * (1 - share)):02X}" for i in (1, 3, 5)
    )


def earth(width: int, base: float, height: float, theme: Theme) -> str:
    """The forest floor itself, which also carries the legend."""
    edge = "L".join(f"{x} {ground(x, width, base):.1f}" for x in range(0, width + 1, 10))
    return (
        f'<path class="earth" d="M{edge}V{height - 12:g}a12 12 0 0 1 -12 12H12a12 12 0 0 1 -12 -12Z" '
        f'fill="{_blend(theme.panel, theme.bg, .6)}"/>'
    )


def roots(x: float, half: float, width: int, base: float, fill: str) -> str:
    """The foot of the trunk, spreading into the ground. half is half the trunk's width."""
    top = base - 34
    parts = [f"M{x - half:.1f} {top:.1f}"]
    # Outline from left to right: down the trunk, over each root's back, and up again.
    tips = [(x + half * k, ground(x + half * k, width, base) + 4) for k in (-3.6, -1.7, .2, 1.9, 3.4)]
    parts.append(f"C{x - half:.1f} {base - 8:.1f} {x - half * 1.5:.1f} {base + 1:.1f} {tips[0][0]:.1f} {tips[0][1]:.1f}")
    for (x1, y1), (x2, y2) in zip(tips, tips[1:]):
        middle = (x1 + x2) / 2
        parts.append(f"Q{middle:.1f} {min(y1, y2) - 9:.1f} {x2:.1f} {y2:.1f}")
    parts.append(f"C{x + half * 1.5:.1f} {base + 1:.1f} {x + half:.1f} {base - 8:.1f} {x + half:.1f} {top:.1f}Z")
    return f'<path class="roots" d="{"".join(parts)}" fill="{fill}"/>'


def grass(width: int, base: float, theme: Theme) -> str:
    """Tufts along the edge of the ground, so that nothing seems to float above it."""
    rng = random.Random(41)
    blades, x = [], 4.0
    while x < width - 4:
        for _ in range(rng.randint(2, 5)):
            foot = x + rng.uniform(-4, 4)
            y = ground(foot, width, base) + 2
            tall, lean = rng.uniform(4, 10), rng.uniform(-4, 4)
            blades.append(
                f"M{foot - .9:.1f} {y:.1f}Q{foot:.1f} {y - tall * .6:.1f} {foot + lean:.1f} {y - tall:.1f}"
                f"Q{foot + 1:.1f} {y - tall * .5:.1f} {foot + .9:.1f} {y:.1f}Z"
            )
        x += rng.choice((7, 11, 16, 30))
    colour = _blend(theme.grid, "#3F6B4A" if theme.name == "dark" else "#6D8C58", .45)
    return f'<path class="grass" d="{"".join(blades)}" fill="{colour}"/>'


def _pine(x: float, ground: float, height: float, girth: float = 1) -> str:
    """One continuous outline of a pine; taller ones are slimmer and carry more tiers."""
    tiers = 4 + (height > 110) + (height > 170) + (height > 230)
    widest = girth * min(height * .235, 14 + height * .13)
    left, right = [], []
    for tier in range(1, tiers + 1):
        y = ground - height + height * .92 * (tier / tiers) ** .9
        half = widest * (.25 + .75 * tier / tiers)
        right.append(f"L{x + half:.0f} {y:.0f}L{x + half * .45:.0f} {y - 2:.0f}")
        left.append(f"L{x - half * .45:.0f} {y - 2:.0f}L{x - half:.0f} {y:.0f}")
    return (
        f"M{x:.0f} {ground - height:.0f}{''.join(right)}L{x + 2:.0f} {ground:.0f}"
        f"L{x - 2:.0f} {ground:.0f}{''.join(reversed(left))}Z"
    )


def _pines(rng: random.Random, width: int, ground: float, low: float, high: float, gap: float) -> str:
    """A row of saplings, grown pines and a few old giants, dipping in the middle to leave a clearing."""
    commands, x = [], -6.0
    while x < width + 10:
        edge = abs(x - width / 2) / (width / 2)
        age = rng.choices((rng.uniform(.3, .55), rng.uniform(.65, 1.05), rng.uniform(1.3, 1.65)), (4, 5, 2))[0]
        height = min((low + (high - low) * edge**1.5) * age, 330)
        commands.append(_pine(x, ground, height, rng.uniform(.85, 1.15)))
        x += gap * rng.choice((.35, .7, 1, 1.3, 2)) * (.7 + .3 * age)
    return "".join(commands)


def backdrop(
    width: int, base: float, phase: float, theme: Theme, halo: tuple[float, float] = (70, .2), stars: str = "",
) -> str:
    """Everything that stands behind the tree."""
    rng = random.Random(13)
    lit = "#F1E3BC" if theme.name == "dark" else theme.muted
    radius, strength = halo
    strength *= 1 if theme.name == "dark" else .6
    # Moonlight: strongest at the rim of the moon, then falling away quickly.
    light = "".join(
        f'<stop offset="{(32 + (radius - 32) * t) / radius:.3f}" stop-color="{lit}" '
        f'stop-opacity="{strength * (1 - t) ** 2.2:.3f}"/>' for t in (0, .15, .3, .5, .7, 1)
    )
    parts = [
        f'<defs><radialGradient id="moonlight">{light}</radialGradient></defs>',
        '<defs><filter id="soft" x="-50%" y="-150%" width="200%" height="400%" '
        'color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="14"/></filter></defs>',
        stars,
        f'<circle class="halo" cx="812" cy="78" r="{radius:.0f}" fill="url(#moonlight)"/>',
        f'<g class="moon" data-phase="{phase:.3f}"><title>{grimoire.moon_name(phase)}</title>'
        f"{grimoire.moon(812, 78, 32, phase, lit, theme.text)}</g>",
        f'<path d="{_pines(rng, width, base + 14, 80, 235, 44)}" fill="{theme.panel}" opacity=".4"/>',
        f'<path d="{_pines(rng, width, base + 17, 56, 200, 34)}" fill="{theme.panel}" opacity=".65"/>',
        f'<ellipse class="mist" cx="{width / 2:g}" cy="{base - 34:g}" rx="420" ry="16" '
        f'fill="{theme.muted}" opacity=".16" filter="url(#soft)"/>',
        f'<path d="{_pines(rng, width, base + 20, 28, 135, 40)}" fill="{theme.panel}"/>',
    ]
    return "".join(parts)


def _cat(x: float, y: float, flip: int, theme: Theme) -> str:
    """A seated cat, seen from behind the ears forward, on the ground line y."""
    fur = "#05070F" if theme.name == "dark" else theme.text
    rim = theme.muted if theme.name == "dark" else theme.text
    return (
        f'<g class="cat" transform="translate({x:g} {y:g}) scale({flip} 1)">'
        f'<path class="tail" d="M9 -3C24 0 27 -10 21 -17" fill="none" stroke="{fur}" stroke-width="4" '
        f'stroke-linecap="round" style="transform-origin:9px -3px"/>'
        f'<path d="M-11 0C-13 -13 -9 -20 -7 -23C-11 -27 -11 -32 -10 -40L-4 -35H3L9 -40C10 -32 10 -27 6 -23'
        f'C10 -18 13 -10 12 0Z" fill="{fur}" stroke="{rim}" stroke-width=".8" stroke-linejoin="round"/>'
        f'<g class="eyes" fill="{NORD13}"><ellipse cx="-4.4" cy="-29.5" rx="1.9" ry="2.3"/>'
        f'<ellipse cx="3.6" cy="-29.5" rx="1.9" ry="2.3"/></g></g>'
    )


def _hut(x: float, y: float, theme: Theme) -> str:
    """A crooked hut with a lit window and a smoking chimney."""
    wall = theme.bg
    smoke = "".join(
        f'<circle class="smoke" cx="{x + 20:g}" cy="{y - 72:g}" r="{r}" fill="{theme.muted}" '
        f'style="animation-delay:-{delay}s"/>' for r, delay in ((4, 0), (5, 2.3), (3.5, 4.6))
    )
    return (
        f'{smoke}<g fill="{wall}" stroke="{theme.text}" stroke-width="1.5" stroke-linejoin="round">'
        f'<path d="M{x + 15:g} {y - 48:g}v-20h9v28Z"/><path d="M{x - 24:g} {y:g}l-3 -30h54l-2 30Z"/>'
        f'<path d="M{x - 37:g} {y - 27:g}Q{x - 12:g} {y - 38:g} {x - 9:g} {y - 72:g}Q{x + 8:g} {y - 38:g} {x + 37:g} {y - 27:g}Z"/>'
        f'<path d="M{x + 5:g} {y:g}v-15a6 6 0 0 1 12 0v15Z"/>'
        f'<rect x="{x - 17:g}" y="{y - 21:g}" width="13" height="12" fill="{NORD13}"/></g>'
        f'<path d="M{x - 10.5:g} {y - 21:g}v12M{x - 17:g} {y - 15:g}h13" stroke="{theme.text}" stroke-width="1"/>'
    )


def inhabitants(width: int, base: float, theme: Theme) -> str:
    """Everything that stands in front of the tree."""
    rng = random.Random(7)
    centre = width / 2
    glow = NORD13 if theme.name == "dark" else theme.accent
    fireflies = "".join(
        f'<circle class="firefly" cx="{rng.uniform(40, width - 40):.0f}" cy="{base - rng.uniform(16, 150):.0f}" '
        f'r="{rng.uniform(1.3, 2.3):.1f}" fill="{glow}" '
        f'style="animation-duration:{rng.uniform(4, 8):.1f}s;animation-delay:-{rng.uniform(0, 8):.1f}s"/>'
        for _ in range(18)
    )
    return (
        _hut(118, round(ground(118, width, base) + 2, 1), theme)
        + _cat(centre - 62, round(ground(centre - 62, width, base) + 2, 1), 1, theme)
        + _cat(centre + 74, round(ground(centre + 74, width, base) + 2, 1), -1, theme)
        + grass(width, base, theme) + fireflies
    )
