"""Scenery around the commit tree: moon, distant pines, mist, fireflies, a hut and two cats.

Only the moon carries data: it shows the real phase on the day the history was refreshed.
"""

from __future__ import annotations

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


def _pine(x: float, ground: float, height: float) -> str:
    """One continuous outline of a four-tiered pine."""
    left, right = [], []
    for tier in range(1, 5):
        y = ground - height + height * .23 * tier
        half = height * (.055 + .045 * tier)
        right.append(f"L{x + half:.0f} {y:.0f}L{x + half * .45:.0f} {y - 2:.0f}")
        left.append(f"L{x - half * .45:.0f} {y - 2:.0f}L{x - half:.0f} {y:.0f}")
    return (
        f"M{x:.0f} {ground - height:.0f}{''.join(right)}L{x + 2:.0f} {ground:.0f}"
        f"L{x - 2:.0f} {ground:.0f}{''.join(reversed(left))}Z"
    )


def _pines(rng: random.Random, width: int, ground: float, low: float, high: float, gap: float) -> str:
    """A row of pines that dips in the middle, so the commit tree stands in a clearing."""
    commands, x = [], -6.0
    while x < width + 10:
        edge = abs(x - width / 2) / (width / 2)
        height = (low + (high - low) * edge**1.6) * rng.uniform(.75, 1.15)
        commands.append(_pine(x, ground, height))
        x += gap * rng.uniform(.7, 1.3)
    return "".join(commands)


def backdrop(width: int, base: float, phase: float, theme: Theme) -> str:
    """Everything that stands behind the tree."""
    rng = random.Random(13)
    lit = "#F1E3BC" if theme.name == "dark" else theme.accent
    parts = [
        '<defs><filter id="soft" x="-50%" y="-150%" width="200%" height="400%" '
        'color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="14"/></filter></defs>',
        f'<circle cx="812" cy="78" r="46" fill="{lit}" opacity=".12" filter="url(#soft)"/>',
        f'<g class="moon" data-phase="{phase:.3f}"><title>{grimoire.moon_name(phase)}</title>'
        f"{grimoire.moon(812, 78, 32, phase, lit, theme.text)}</g>",
        f'<path d="{_pines(rng, width, base + 4, 46, 190, 30)}" fill="{theme.panel}" opacity=".6"/>',
        f'<ellipse class="mist" cx="{width / 2:g}" cy="{base - 34:g}" rx="420" ry="16" '
        f'fill="{theme.muted}" opacity=".16" filter="url(#soft)"/>',
        f'<path d="{_pines(rng, width, base + 8, 14, 128, 38)}" fill="{theme.panel}"/>',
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
        _hut(118, base + 12, theme)
        + _cat(centre - 62, base + 14, 1, theme) + _cat(centre + 74, base + 14, -1, theme)
        + fireflies
    )
