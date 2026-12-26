"""The toolbox: a chest that glows in the colour of the brew, above shelves with a pill for every tool in toolbox.yaml.

It is a room in the same house as the library and the cauldron, so it borrows the wall, the boards and
the candle from there and the cat from the forest. The icons keep the colour of their category; the
newest ingredient in the pot colours the title, the candle and the light from the chest.

Icons are inlined from the simple-icons dataset (CC0) and glyphs.py so the README makes a single request instead of
one for every tool.
"""

from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml
from simpleicons.all import icons

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))  # last, or this file would hide the package it is in
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "brew"))

import banner  # noqa: E402
import brew  # noqa: E402
import glyphs  # noqa: E402
import grimoire  # noqa: E402
from library import library  # noqa: E402
from nord import (  # noqa: E402
    ASSETS, DARK, Theme, legible, text, update_readme_asset_links, write_pair,
)

CONFIG = HERE / "toolbox.yaml"
OUT_STEM = ASSETS / "toolbox" / "toolbox"
LINK_RE = re.compile(r"assets/toolbox/toolbox-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])")

ROOM, MARGIN, CREAM = library.ROOM, library.MARGIN, library.CREAM
FLOOR = 196         # top of the board that the chest stands on
BOARD = 16          # thickness of a board
CHEST_X = 450
CAPTION = 54        # from the bottom of a board to the pills under it, with the name of the category between
PILL, GAP = 36, 7
CLEARANCE = 12      # between the last pills and the board under them
TILE, INSET = 22, 7  # the coloured square behind an icon, and its distance to the edge
ICON = 15
FONT_SIZE = 13
CHAR_W = 7.85       # advance of the code font at that size, rounded up
CHROME = INSET + TILE + 9 + 11  # of a pill: everything but its name

CSS = (
    grimoire.RING_CSS + library.forest_floor.CSS + library.CSS
    + "@keyframes glow{0%,100%{opacity:1}50%{opacity:.72}}.glow{animation:glow 5s ease-in-out infinite}"
    "@keyframes spark{0%{transform:translateY(0);opacity:0}20%,60%{opacity:.9}100%{transform:translate(var(--x),-96px);opacity:0}}"
    ".spark{opacity:0;animation:spark 6s linear infinite}"
    "@keyframes tick{0%,100%{transform:rotate(-17deg)}50%{transform:rotate(17deg)}}.tick{animation:tick 2s ease-in-out infinite}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)


@dataclass(frozen=True)
class Pill:
    name: str
    slug: str
    x: float
    y: float
    width: float


@dataclass(frozen=True)
class Shelf:
    label: str
    colour: str
    top: float          # of the space for this category
    base: float         # top of the board under the pills
    pills: tuple[Pill, ...]


def pill_width(item: dict) -> float:
    return CHROME + len(item["name"]) * CHAR_W


def wrap(items: list[dict], limit: float) -> list[list[dict]]:
    rows, used = [[]], 0.0
    for item in items:
        wide = pill_width(item)
        if rows[-1] and used + wide > limit:
            rows.append([])
            used = 0
        rows[-1].append(item)
        used += wide + GAP
    return rows


def balanced(items: list[dict], limit: int) -> list[list[dict]]:
    """As few rows as fit, with the longest row as short as possible."""
    fewest = len(wrap(items, limit))
    narrow = math.ceil(max(pill_width(item) for item in items))
    return next(rows for at in range(narrow, limit + 1) if len(rows := wrap(items, at)) == fewest)


def layout(config: list[dict]) -> list[Shelf]:
    """One shelf per category. Pills are as wide as their name asks for, like the links at the top of the page."""
    shelves, top, inside = [], FLOOR + BOARD, ROOM - 2 * MARGIN
    for category in config:
        y, pills = top + CAPTION, []
        for row in balanced(category["items"], inside):
            x = float(MARGIN)
            for item in row:
                pills.append(Pill(item["name"], item.get("icon", ""), x, y, pill_width(item)))
                x += pills[-1].width + GAP
            y += PILL + GAP
        base = y - GAP + CLEARANCE
        shelves.append(Shelf(category["category"], category["colour"], top, base, tuple(pills)))
        top = base + BOARD
    return shelves


def star(x: float, y: float, r: float, fill: str) -> str:
    return f'<path d="M{x:g} {y - r:g}q{r * .16:g} {r * .84:g} {r:g} {r:g}q{-r * .84:g} {r * .16:g} {-r:g} {r:g}' \
           f'q{-r * .16:g} {-r * .84:g} {-r:g} {-r:g}q{r * .84:g} {-r * .16:g} {r:g} {-r:g}Z" fill="{fill}"/>'


def logo(slug: str) -> str | None:
    icon = icons.get(slug) if slug else None
    return icon.path if icon else glyphs.LOGOS.get(slug)


def draw_pill(pill: Pill, colour: str, theme: Theme) -> str:
    """The same button as the links at the top of the page (see social.py), a size smaller."""
    x, y = pill.x, pill.y
    middle = INSET + TILE / 2
    place = f'transform="translate({x + middle - ICON / 2:.1f} {y + middle - ICON / 2:g}) scale({ICON / 24:.4f})"'
    if pill.slug in glyphs.DRAWINGS:
        glyph = (
            f'<g {place} fill="none" color="{DARK.bg}" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{glyphs.DRAWINGS[pill.slug]}</g>'
        )
    elif path := logo(pill.slug):
        glyph = f'<path {place} d="{path}" fill="{DARK.bg}"/>'
    else:
        glyph = star(round(x + middle, 1), y + middle, 7, DARK.bg)
    return (
        f'<rect x="{x:.1f}" y="{y:g}" width="{pill.width:.1f}" height="{PILL}" rx="10" fill="url(#cover)" stroke="{colour}"/>'
        f'<rect x="{x + INSET:.1f}" y="{y + INSET:g}" width="{TILE}" height="{TILE}" rx="7" fill="{colour}"/>{glyph}'
        + text(x + INSET + TILE + 9, y + PILL / 2 + 4.5, pill.name, theme.text, FONT_SIZE, weight="500")
    )


def draw_shelf(shelf: Shelf, theme: Theme) -> str:
    return (
        star(MARGIN + 7, shelf.top + 23, 8, legible(shelf.colour, theme.panel, 3))
        + grimoire.heading(MARGIN + 23, shelf.top + 29, shelf.label, theme.text, 17)
        + "".join(draw_pill(pill, shelf.colour, theme) for pill in shelf.pills)
        + library.board(shelf.base, theme)
    )


def chest(glow: str, bright: str) -> str:
    """The open toolbox, standing on y = 0. Like the pot, it keeps its own colours in both themes."""
    sparks = "".join(
        f'<circle class="spark" cx="{x}" cy="-78" r="{r}" fill="{glow}" style="--x:{drift}px;animation-delay:-{i * .85:.2f}s"/>'
        for i, (x, r, drift) in enumerate(((-60, 2, -16), (34, 2.6, 12), (-20, 1.8, -8), (66, 2.2, 20), (8, 2.4, -14), (-42, 2, 10), (50, 1.8, 4)))
    )
    studs = "".join(f'<circle cx="{side * 82}" cy="{y}" r="2"/>' for side in (-1, 1) for y in (-60, -34, -9))
    return (
        '<linearGradient id="inside" x2="0" y1="1" y2="0">'
        f'<stop stop-color="{CREAM}"/><stop offset=".3" stop-color="{bright}"/><stop offset="1" stop-color="{bright}" stop-opacity=".15"/></linearGradient>'
        # the lid, leaning back, and the light inside
        f'<path d="M-92 -72L-82 -112Q0 -124 82 -112L92 -72Z" fill="#2A1A3E" stroke="{CREAM}" stroke-width="1.3" stroke-opacity=".75"/>'
        f'<path d="M-80 -74L-72 -104Q0 -114 72 -104L80 -74Z" fill="#150C22"/>'
        f'<path class="glow" d="M-80 -74L-72 -104Q0 -114 72 -104L80 -74Z" fill="url(#inside)"/>'
        f'<path class="glow" d="M-84 -72L-116 -180H116L84 -72Z" fill="url(#beam)"/>'
        f'{sparks}'
        # the box itself
        f'<path d="M-96 -74H96L90 0H-90Z" fill="url(#chest)" stroke="{CREAM}" stroke-width="1.4" stroke-opacity=".8" stroke-linejoin="round"/>'
        '<path d="M-93 -49H93M-91 -24H91" stroke="#150C22" stroke-width="1.6" opacity=".7"/>'
        '<path d="M-96 -74h26l-2 74h-18ZM96 -74h-26l2 74h18Z" fill="#6B5488" stroke="#150C22" stroke-width="1"/>'
        f'<g fill="{CREAM}" opacity=".7">{studs}</g>'
        f'<path d="M-98 -78H98V-71H-98Z" fill="#7A6096" stroke="#150C22" stroke-width=".8"/><path d="M-84 -78H84v2.500H-84Z" fill="{bright}"/>'
        # the family emblem on the lock
        f'<g transform="translate(0 -36)"><circle r="27" fill="#1D1130"/>{grimoire.ring(27, CREAM, bright)}'
        f'<circle class="glow" r="15" fill="url(#lock)"/><path d="M0 -8a5.5 5.5 0 0 1 3 10l2.5 8h-11l2.5 -8a5.5 5.5 0 0 1 3 -10Z" fill="{bright}"/></g>'
    )


def metronome(x: float, glow: str, theme: Theme) -> str:
    """Keeps time for the music tools."""
    wood, edge, shade = library.WOOD[theme.name]
    marks = "".join(f"M-{4 + i * .8:g} {-62 + i * 9}h{8 + i * 1.6:g}" for i in range(5))
    return (
        f'<g transform="translate({x} {FLOOR})" stroke="{theme.text}" stroke-linejoin="round">'
        f'<path d="M-13 -84H13L32 -7H-32Z" fill="{wood}" stroke-width="1.2" stroke-opacity=".8"/>'
        f'<path d="M-9 -76H9L19 -20H-19Z" fill="{shade}" stroke="none"/><path d="{marks}" stroke="{CREAM}" stroke-opacity=".6"/>'
        f'<g class="tick" style="transform-origin:0 -20px"><path d="M0 -20V-92" stroke="{CREAM}" stroke-width="2.2"/>'
        f'<path d="M-7 -72h14l-3 13h-8Z" fill="{glow}" stroke-width="1"/></g>'
        f'<path d="M-22 -20H22L25 -7H-25Z" fill="{edge}" stroke="none"/><path d="M-36 -7H36V0H-36Z" fill="{wood}" stroke-width="1.2" stroke-opacity=".8"/></g>'
    )


def render(config: list[dict], theme: Theme, ingredient: str | None = None) -> str:
    glow = banner.accent(ingredient, theme) if ingredient else theme.accent
    bright = banner.accent(ingredient, DARK) if ingredient else DARK.accent  # inside the chest it is always dark
    shelves = layout(config)
    height = shelves[-1].base + BOARD
    flame = 640
    defs = (
        f'<clipPath id="room"><rect width="{ROOM}" height="{height:g}" rx="12"/></clipPath><clipPath id="above"><path d="M0 0H{ROOM}V{FLOOR}H0Z"/></clipPath>'
        f'<radialGradient id="light"><stop stop-color="{glow}" stop-opacity=".5"/><stop offset=".45" stop-color="{glow}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="lock"><stop stop-color="{glow}" stop-opacity=".6"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="beam" x2="0" y1="1" y2="0"><stop stop-color="{glow}" stop-opacity=".35"/><stop offset=".8" stop-color="{glow}" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="chest"><stop stop-color="#2F1D47"/><stop offset=".4" stop-color="#523B70"/><stop offset="1" stop-color="#2A1A40"/></linearGradient>'
    )
    body = (
        f'<defs>{defs}</defs><g clip-path="url(#room)">'
        + library.wallpaper(height, theme, library.star_grid(FLOOR - 4))
        + f'<g clip-path="url(#above)"><ellipse class="glow" cx="{CHEST_X}" cy="{FLOOR - 92}" rx="330" ry="170" fill="url(#light)"/>'
        f'<circle cx="{flame}" cy="{FLOOR - 36}" r="80" fill="url(#light)"/></g>'
        + library.board(FLOOR, theme)
        + metronome(236, glow, theme)
        + library.candle(flame, FLOOR, glow)
        + f'<g transform="translate(762 {FLOOR + 1}) scale(-2.7 2.7)">{library.forest_floor._sitting_cat(0, 0, theme)}</g>'
        + f'<g transform="translate({CHEST_X} {FLOOR})">{chest(glow, bright)}</g>'
        + "".join(draw_shelf(shelf, theme) for shelf in shelves) + "</g>"
        + grimoire.heading(MARGIN, 42, "The Witch ", theme.text, 24, second="Toolbox", second_fill=glow)
    )
    title = "The Witch Toolbox: " + ", ".join(shelf.label for shelf in shelves)
    return library.svg(ROOM, height, title, grimoire.font_css("display") + CSS, body)


def load_config() -> list[dict]:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def render_all(ingredient: str | None = None) -> list[Path]:
    config = load_config()
    paths = write_pair(OUT_STEM, lambda theme: render(config, theme, ingredient))
    update_readme_asset_links(paths, banner.README_PATH, LINK_RE, "toolbox")
    return paths


if __name__ == "__main__":
    for p in render_all((brew.pot(brew.load_state()) or [None])[-1]):
        print(f"wrote {p.relative_to(ASSETS.parent)} ({p.stat().st_size // 1024} KB)")
