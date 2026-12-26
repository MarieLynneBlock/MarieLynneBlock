"""The grimoire look shared by the generators: lettering, ringed emblems and moons.

The ring (ticks, dashed inner circle, accent dot) is the family mark that also
appears on the banners of arcanum-artifex and bestiarium-artificis.
"""

from __future__ import annotations

import base64
import json
import math
from datetime import date
from pathlib import Path

from nord import esc

FONTS = Path(__file__).resolve().parent / "fonts"
# Titles are set in Metamorphous, the taglines of the books in IM Fell English (both SIL OFL, licences in fonts/).
# Working text such as buttons and labels keeps the plain code font, FONT in nord.py.
# They are subset to basic Latin and renamed, as the licence asks of a changed Metamorphous. GitHub shows
# SVGs as images, which cannot load external fonts, so the glyphs travel inside each file.
DISPLAY = "'Grimoire Display', 'Iowan Old Style', Palatino, Georgia, serif"
TEXT = "'Grimoire Text', 'Iowan Old Style', Palatino, Georgia, serif"
FACES = {
    "display": ("Grimoire Display", "normal"),  # has no italic: a second colour does that job
    "text": ("Grimoire Text", "normal"),
    "text-italic": ("Grimoire Text", "italic"),
}
WIDTHS = json.loads((FONTS / "widths.json").read_text(encoding="utf-8"))  # advance of each glyph, in ems

SYNODIC_MONTH = 29.530588
KNOWN_NEW_MOON = date(2000, 1, 6)


def font_css(*faces: str) -> str:
    """@font-face rules for the given FACES."""
    rules = []
    for face in faces:
        family, style = FACES[face]
        data = base64.b64encode((FONTS / f"grimoire-{face}.woff2").read_bytes()).decode("ascii")
        rules.append(
            f"@font-face{{font-family:'{family}';font-style:{style};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    return "".join(rules)


def width(content: str, size: float, face: str = "text") -> float:
    """How wide a line is, before kerning."""
    return size * sum(WIDTHS[face].get(character, .6) for character in content)


def heading(x: float, y: float, content: str, fill: str, size: float, *, anchor: str = "start",
            second: str = "", second_fill: str = "") -> str:
    """A title in the display face, optionally ending in a second colour."""
    ending = f'<tspan fill="{second_fill}">{esc(second)}</tspan>' if second else ""
    return (
        f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-family="{DISPLAY}" font-size="{size:.4g}" '
        f'text-anchor="{anchor}">{esc(content)}{ending}</text>'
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
