"""The grimoire look shared by the generators: serif lettering, ringed emblems and moons.

The ring (ticks, dashed inner circle, accent dot) is the family mark that also
appears on the banners of arcanum-artifex and bestiarium-artificis.
"""

from __future__ import annotations

import base64
import math
from datetime import date
from pathlib import Path

from nord import esc

FONTS = Path(__file__).resolve().parent / "fonts"
# Newsreader (SIL OFL, see fonts/OFL.txt), subset to basic Latin. GitHub shows SVGs as
# images, which cannot load external fonts, so the glyphs travel inside each file.
SERIF = "Grimoire, 'Iowan Old Style', Palatino, Georgia, serif"

SYNODIC_MONTH = 29.530588
KNOWN_NEW_MOON = date(2000, 1, 6)


def font_css(*styles: str) -> str:
    """@font-face rules for "roman" and/or "italic"."""
    rules = []
    for style in styles:
        data = base64.b64encode((FONTS / f"grimoire-{style}.woff2").read_bytes()).decode("ascii")
        css_style = "italic" if style == "italic" else "normal"
        rules.append(
            f"@font-face{{font-family:Grimoire;font-style:{css_style};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    return "".join(rules)


def serif(x: float, y: float, content: str, fill: str, size: float, *,
          italic: bool = False, anchor: str = "start") -> str:
    style = ' font-style="italic"' if italic else ""
    return (
        f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-family="{SERIF}" font-size="{size:g}" '
        f'text-anchor="{anchor}"{style}>{esc(content)}</text>'
    )


RING_CSS = (
    "@keyframes turn{to{transform:rotate(360deg)}}"
    ".ring{animation:turn 120s linear infinite}"
    ".dash{animation:turn 80s linear infinite reverse}"
)


def ring(r: float, line: str, accent: str) -> str:
    """The family ring, centred on the origin; needs RING_CSS."""
    ticks, marks = [], []
    for index in range(24):
        angle = math.radians(index * 15)
        cos, sin = math.cos(angle), math.sin(angle)
        major = index % 6 == 0
        inner = r * (.87 if major else .92)
        (marks if major else ticks).append(
            f"M{r * cos:.1f} {r * sin:.1f}L{inner * cos:.1f} {inner * sin:.1f}"
        )
    return (
        f'<g fill="none" stroke="{line}"><circle r="{r:g}" stroke-width="1.6"/>'
        f'<circle r="{r * .95:.1f}" stroke-width=".7" opacity=".6"/>'
        f'<circle class="dash" r="{r * .8:.1f}" stroke-width=".9" stroke-dasharray="3 4" opacity=".6"/>'
        f'<g class="ring"><path d="{"".join(ticks)}" opacity=".7"/>'
        f'<path d="{"".join(marks)}" stroke="{accent}" stroke-width="2"/>'
        f'<circle cy="{-r:g}" r="{max(3, r * .035):.1f}" fill="{accent}" stroke="none"/></g></g>'
    )


def moon_phase(day: date) -> float:
    """Age of the moon as a fraction of its cycle: 0 new, .25 first quarter, .5 full."""
    return ((day - KNOWN_NEW_MOON).days % SYNODIC_MONTH) / SYNODIC_MONTH


def moon_name(phase: float) -> str:
    names = ("new moon", "waxing crescent", "first quarter", "waxing gibbous",
             "full moon", "waning gibbous", "last quarter", "waning crescent")
    return names[round(phase * 8) % 8]


def moon(cx: float, cy: float, r: float, phase: float, lit: str, line: str) -> str:
    """Moon disc with its lit part drawn as seen from the Northern Hemisphere."""
    waxing = phase < .5
    bulge = math.cos(2 * math.pi * phase)  # 1 new, 0 quarter, -1 full
    outer = 1 if waxing else 0
    inner = (0 if bulge > 0 else 1) if waxing else (1 if bulge > 0 else 0)
    return (
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="none" stroke="{line}" stroke-width="1" opacity=".55"/>'
        f'<path d="M{cx:g} {cy - r:g}A{r:g} {r:g} 0 0 {outer} {cx:g} {cy + r:g}'
        f'A{abs(bulge) * r:.2f} {r:g} 0 0 {inner} {cx:g} {cy - r:g}Z" fill="{lit}"/>'
    )
