"""The STEAM emblems of the maker: science, technology, engineering, art and maths, in a warm glow.

Five medallions with the family ring hang on the wall of the study. Like the jars and the chest they
keep their own colours in both themes. The initials spell STEAM, and the rim of light
around each medallion has the colour of the newest ingredient in the pot.
"""

from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "brew"))

import banner  # noqa: E402
import brew  # noqa: E402
import grimoire  # noqa: E402
from library import library  # noqa: E402
from nord import (  # noqa: E402
    ASSETS, NORD8, NORD11, NORD12, NORD13, NORD14, NORD15, Theme, legible, update_readme_asset_links, write_pair,
)

OUT_STEM = ASSETS / "maker" / "steam"
LINK_RE = re.compile(r"assets/maker/steam-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])")

ROOM, HEIGHT = library.ROOM, 324
STEP = 172          # from one medallion to the next
MIDDLE = 104        # height of their centres
RING = 58
DISC = RING + 6
LABEL = 206
LABEL_SIZE = 21
WORD = 270          # baseline of the word under the emblems
CAT_X, CAT = 54, 1.45  # in the corner, below the line even when it looks up
CREAM = library.CREAM
HALO = 82           # radius of the glow behind a disc
INK = "#1D1130"     # of the discs, as on the lock of the toolbox

CSS = (
    grimoire.RING_CSS
    + "@keyframes breathe{0%,100%{transform:none}42%,50%{transform:scale(1.015,1.11)}}.breathe{animation:breathe 4s ease-in-out infinite}"
    "@keyframes nod{0%,100%{transform:none}42%,50%{transform:translateY(-1.3px)}}.nod{animation:nod 4s ease-in-out .15s infinite}"
    # One nap: an ear hears something, the head comes up, looks left and right, blinks slowly and goes down again.
    "@keyframes twitch{0%,55%,59%,63%,100%{transform:rotate(0)}57%,61%{transform:rotate(15deg)}}"
    "@keyframes wake{0%,63%,96%,100%{transform:none}69%,73%{transform:translateY(-9px) rotate(-9deg)}"
    "78%,82%{transform:translateY(-9.5px) rotate(4deg)}88%{transform:translateY(-8px) rotate(-3deg)}}"
    "@keyframes open{0%,64%,91%,100%{opacity:0;transform:scaleY(.1)}65%{opacity:1;transform:scaleY(.1)}68%,82%{opacity:1;transform:none}"
    "84%{opacity:1;transform:scaleY(.1)}86%{opacity:1;transform:scaleY(.8)}90%{opacity:1;transform:scaleY(.1)}}"
    "@keyframes shut{0%,64%,91%,100%{opacity:1}65%,90%{opacity:0}}"
    ".ear{animation:twitch 16s ease-in-out infinite}.wake{animation:wake 16s ease-in-out infinite}.shut{animation:shut 16s linear infinite}"
    ".open{opacity:0;animation:open 16s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    ".cog{animation:turn 24s linear infinite}.pinion{animation:turn 16s linear infinite reverse}"
    "@keyframes trace{0%{stroke-dashoffset:1}45%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}"
    ".trace{stroke-dasharray:1;animation:trace 12s ease-in-out infinite}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def star(x: float, y: float, r: float) -> str:
    q = r * .14
    return (
        f'<path stroke="none" d="M{x:g} {y - r:g}Q{x + q:g} {y - q:g} {x + r:g} {y:g}'
        f'Q{x + q:g} {y + q:g} {x:g} {y + r:g}Q{x - q:g} {y + q:g} {x - r:g} {y:g}Q{x - q:g} {y - q:g} {x:g} {y - r:g}Z"/>'
    )


# ------------------------------------------------------------------ emblems, centred on 0,0 and at most 40 from it

def science(colour: str) -> str:
    """A microscope with a star on the slide."""
    return (
        '<path d="M-22 31H24M-13 31Q-12 25 -5 25H11Q17 25 18 31"/>'
        '<path d="M5 -17C27 -13 29 14 11 25"/><path d="M-24 14H4"/>'
        '<g transform="rotate(28 -2 -10)">'
        f'<rect x="-8" y="-24" width="12" height="25" rx="2.5" fill="{colour}" fill-opacity=".3"/>'
        '<path d="M-6 -31H2V-24H-6ZM-5 1H1V7H-5Z"/></g>'
        f'<g fill="{colour}">{star(-15, 5, 7)}</g>'
    )


def technology(colour: str) -> str:
    """A light bulb that has caught a star."""
    rays = "".join(
        f"M{29 * math.cos(a):.1f} {29 * math.sin(a) - 7:.1f}L{34 * math.cos(a):.1f} {34 * math.sin(a) - 7:.1f}"
        for a in (math.radians(d) for d in (-180, -144, -108, -72, -36, 0))
    )
    return (
        f'<path d="M-8 18C-8 9 -20 6 -20 -8A20 20 0 0 1 20 -8C20 6 8 9 8 18Z" fill="{colour}" fill-opacity=".2"/>'
        '<path d="M-8 23H8M-6 28H6M-2 33H2"/><path d="M-4 18V4L0 0L4 4V18" stroke-width="1.4"/>'
        f'<path d="{rays}" stroke="{colour}"/><g fill="{colour}">{star(0, -9, 11)}</g>'
    )


def gear(teeth: int, pitch: float, depth: float = 5) -> str:
    """Outline of a gear; a tooth points along the x axis."""
    points = []
    for index in range(teeth):
        for at, r in ((-.28, pitch - depth / 2), (-.16, pitch + depth / 2), (.16, pitch + depth / 2), (.28, pitch - depth / 2)):
            angle = 2 * math.pi * (index + at) / teeth
            points.append(f"{r * math.cos(angle):.2f} {r * math.sin(angle):.2f}")
    return f'M{"L".join(points)}Z'


def engineering(colour: str) -> str:
    """Two gears that really mesh: the teeth and the speeds are both 3 to 2."""
    big, small = 12, 8
    pitch = 18
    distance = pitch * (1 + small / big)
    lean = -45      # direction from the big gear to the small one
    x, y = -10.5, 10.5
    sx, sy = x + distance * math.cos(math.radians(lean)), y + distance * math.sin(math.radians(lean))
    return (
        f'<g transform="scale(1.18)"><g transform="translate({x} {y}) rotate({lean})"><g class="cog">'
        f'<path d="{gear(big, pitch)}" fill="{colour}" fill-opacity=".25"/><circle r="6.5"/>'
        '<path d="M6.5 0H12M-6.5 0H-12M0 6.5V12M0 -6.5V-12"/></g></g>'
        f'<g transform="translate({sx:.2f} {sy:.2f}) rotate({lean + 180 + 180 / small:g})"><g class="pinion">'
        f'<path d="{gear(small, pitch * small / big)}" fill="{colour}" stroke="{colour}" stroke-width="1"/>'
        f'<circle r="3.5" fill="{INK}" stroke="none"/></g></g></g>'
    )


def art(colour: str) -> str:
    """A palette with the Aurora on it, and a brush."""
    paint = "".join(
        f'<circle cx="{x}" cy="{y}" r="4.2" fill="{fill}"/>'
        for x, y, fill in ((-19, 5, NORD11), (-16, -8, NORD12), (-4, -15, NORD13), (9, -13, NORD14))
    )
    return (
        f'<path d="M0 -25C-20 -25 -32 -12 -32 3C-32 18 -18 28 -3 28C5 28 6 22 3 17C0 11 4 7 11 8C22 10 31 7 31 -3C31 -17 17 -25 0 -25Z" fill="{colour}" fill-opacity=".25"/>'
        f'<g stroke="none">{paint}</g>'
        f'<g transform="translate(9 14) rotate(42)"><path d="M-2.5 -8L-1.5 -39H1.5L2.5 -8Z" fill="{INK}"/><path d="M-3 -8H3V-2H-3Z" fill="{CREAM}"/>'
        f'<path d="M-3 -2C-6 5 -2 9 0 15C2 9 6 5 3 -2Z" fill="{colour}"/></g>'
    )


def maths(colour: str) -> str:
    """The golden spiral, in the squares it is made of."""
    wide = 62.0
    tall = wide * 2 / (1 + math.sqrt(5))
    x, y, w, h = -wide / 2, -tall / 2, wide, tall
    spiral, cuts = f"M{x:.2f} {y + h:.2f}", ""
    for turn in range(8):
        side = min(w, h)
        if turn % 4 == 0:       # a square on the left
            end, cut = (x + side, y), f"M{x + side:.2f} {y:.2f}v{h:.2f}"
            x, w = x + side, w - side
        elif turn % 4 == 1:     # at the top
            end, cut = (x + side, y + side), f"M{x:.2f} {y + side:.2f}h{w:.2f}"
            y, h = y + side, h - side
        elif turn % 4 == 2:     # on the right
            end, cut = (x + w - side, y + side), f"M{x + w - side:.2f} {y:.2f}v{h:.2f}"
            w -= side
        else:                   # at the bottom
            end, cut = (x, y + h - side), f"M{x:.2f} {y + h - side:.2f}h{w:.2f}"
            h -= side
        spiral += f"A{side:.2f} {side:.2f} 0 0 1 {end[0]:.2f} {end[1]:.2f}"
        cuts += cut if turn < 6 else ""
    return (
        f'<g stroke-width="1.2"><rect x="{-wide / 2:.2f}" y="{-tall / 2:.2f}" width="{wide:.2f}" height="{tall:.2f}" fill="{colour}" fill-opacity=".12"/>'
        f'<path d="{cuts}" opacity=".6"/></g><path d="{spiral}" stroke="{colour}" stroke-width="3" opacity=".35"/>'
        f'<path class="trace" pathLength="1" d="{spiral}" stroke="{colour}" stroke-width="3" stroke-linecap="butt"/>'
    )


@dataclass(frozen=True)
class Emblem:
    name: str
    colour: str
    draw: Callable[[str], str]


EMBLEMS = (
    Emblem("Science", NORD14, science),
    Emblem("Technology", NORD8, technology),
    Emblem("Engineering", NORD12, engineering),
    Emblem("Art", NORD15, art),
    Emblem("Maths", NORD13, maths),
)
TITLE = "Full STEAM: " + ", ".join(emblem.name.lower() for emblem in EMBLEMS)


def sleeping_cat(theme: Theme) -> str:
    """The cat from the forest, curled up on y = 0 with its tail around it. Now and then it looks up."""
    fur, rim = library.forest_floor._coat(theme)
    if rim == fur:  # curled up, it needs the line to tell the head and the tail from the rest
        rim = "#8E7A9E"
    coat = f'fill="{fur}" stroke="{rim}" stroke-width="1.1" stroke-linejoin="round"'
    return (
        f'<g class="breathe"><path d="M-31 0C-35 -15 -23 -26 -7 -26C7 -26 18 -18 21 0Z" {coat}/>'
        f'<path d="M-28.5 -11C-21 -6 -9 -8.5 3 -8.5C9 -8.5 9 -1.5 4 0" fill="none" stroke="{rim}" stroke-width="1.1" stroke-linecap="round"/></g>'
        # the chest, hidden behind the head until that comes up
        f'<path d="M14 0C11 -5 12 -14 18 -14C24 -14 26 -5 23 0Z" {coat}/>'
        '<g class="nod"><g class="wake" style="transform-origin:17px -6px"><g transform="translate(19.5 20.5) rotate(7 0 -24)">'
        f'<path class="ear" d="M2 -34L9 -41L9.6 -31Z" {coat} style="transform-origin:6px -33px"/>'
        f'<path d="M-7 -23C-11 -27 -11 -32 -10 -41L-4 -35H3L9.4 -34C10 -30 9 -26 6 -23C3 -21 -4 -21 -7 -23" {coat}/>'
        f'<path class="shut" d="M-7 -29.5q2.6 2.6 5.2 0M1.6 -29.5q2.6 2.6 5.2 0" fill="none" stroke="{NORD13}" stroke-width="1.3" stroke-linecap="round"/>'
        f'<g class="open" fill="{NORD13}"><ellipse cx="-4.4" cy="-29.5" rx="1.9" ry="2.3"/><ellipse cx="3.6" cy="-29.5" rx="1.9" ry="2.3"/></g></g></g></g>'
    )


def word(glow: str, theme: Theme) -> str:
    """What the initials spell, on a line like the moon rule."""
    size, spacing = 24, 10
    letters = "".join(emblem.name[0] for emblem in EMBLEMS)
    half = (grimoire.width(letters, size, "display") + spacing * (len(letters) - 1)) / 2
    first, last = (ROOM / 2 + (index - (len(EMBLEMS) - 1) / 2) * STEP for index in (0, len(EMBLEMS) - 1))
    y = WORD - size * .35
    return (
        f'<path d="M{first:g} {y:g}H{ROOM / 2 - half - 24:.1f}M{ROOM / 2 + half + 24:.1f} {y:g}H{last:g}" stroke="{theme.muted}" opacity=".45"/>'
        f'<text x="{ROOM / 2 - half:.1f}" y="{WORD}" fill="{glow}" font-family="{grimoire.DISPLAY}" font-size="{size}" '
        f'letter-spacing="{spacing}">{letters}</text>'
    )


def medallion(index: int, emblem: Emblem, theme: Theme) -> str:
    x = ROOM / 2 + (index - (len(EMBLEMS) - 1) / 2) * STEP
    initial = legible(emblem.colour, theme.panel, 4.5)
    return (
        f'<g transform="translate({x:g} {MIDDLE})">'
        f'<circle r="{HALO}" fill="url(#halo)"/><circle r="{DISC}" fill="{INK}"/>'
        f'<circle r="{RING}" fill="{emblem.colour}" opacity=".08"/>{grimoire.ring(RING, CREAM, emblem.colour)}'
        f'<g fill="none" stroke="{CREAM}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{emblem.draw(emblem.colour)}</g></g>'
        + grimoire.heading(x, LABEL, emblem.name[0], initial, LABEL_SIZE, anchor="middle", second=emblem.name[1:], second_fill=theme.text)
    )


def render(theme: Theme, ingredient: str | None = None) -> str:
    glow = banner.accent(ingredient, theme) if ingredient else theme.accent
    body = (
        f'<defs><clipPath id="room"><rect width="{ROOM}" height="{HEIGHT}" rx="12"/></clipPath>'
        # brightest where the disc ends
        f'<radialGradient id="halo"><stop offset="{DISC / HALO:.2f}" stop-color="{glow}" stop-opacity=".45"/>'
        f'<stop offset=".87" stop-color="{glow}" stop-opacity=".14"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/>'
        '</radialGradient></defs><g clip-path="url(#room)">'
        + library.wallpaper(HEIGHT, theme, [])
        + "".join(medallion(index, emblem, theme) for index, emblem in enumerate(EMBLEMS)) + word(glow, theme)
        + f'<g transform="translate({CAT_X} {HEIGHT}) scale({CAT})">{sleeping_cat(theme)}</g></g>'
    )
    return library.svg(ROOM, HEIGHT, TITLE, grimoire.font_css("display") + CSS, body)


def render_all(ingredient: str | None = None) -> list[Path]:
    paths = write_pair(OUT_STEM, lambda theme: render(theme, ingredient))
    update_readme_asset_links(paths, banner.README_PATH, LINK_RE, "STEAM emblems")
    return paths


if __name__ == "__main__":
    for p in render_all((brew.pot(brew.load_state()) or [None])[-1]):
        print(f"wrote {p.relative_to(ASSETS.parent)} ({p.stat().st_size // 1024} KB)")
