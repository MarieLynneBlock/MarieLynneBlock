"""The ingredient shelves below the cauldron: one clickable jar per ingredient.

Every ingredient has a vessel of its own. It is drawn twice: in a slice of the room for the README,
where one image can carry only one link, and on its own for the live page. Like the books in the
library, the jars keep their colours; only the room around them is light or dark.
"""

from __future__ import annotations

import hashlib
import math
import random
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import brew  # noqa: E402
import cauldron  # noqa: E402
import grimoire  # noqa: E402
from banner import BAT, README_PATH, accent  # noqa: E402
from library import library  # noqa: E402
from nord import ASSETS, DARK, THEMES, Theme, esc, write_pair  # noqa: E402

OUT_DIR = ASSETS / "brew"
IMAGES = "https://raw.githubusercontent.com/MarieLynneBlock/MarieLynneBlock/master/assets/brew"  # see library.IMAGES
ISSUES = "https://github.com/MarieLynneBlock/MarieLynneBlock/issues/new"
ISSUE_BODY = "Just press **Submit new issue** — a workflow will drop this into the cauldron, redraw the banner, then close this issue. 🫧"
START, END = "<!-- BREW:SHELF:START -->", "<!-- BREW:SHELF:END -->"

WIDTH, HEIGHT = 220, 250    # of a jar on its own
PER_ROW = 4
STOREY = 222                # from one board to the next: headroom, a jar, the board and the names under it
CAPTION = 68                # below the top of a board
ROWS = math.ceil(len(brew.INGREDIENTS) / PER_ROW)
ROOM_HEIGHT = cauldron.HEIGHT + STOREY * ROWS
CREAM = library.CREAM
CORK, CORK_SHADE = "#B98C5E", "#7E5A3C"

CSS = (
    "@keyframes twinkle{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.7)}}"
    ".twinkle{animation:twinkle 3.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes slosh{from{transform:translateX(-40px)}to{transform:none}}.slosh{animation:slosh 6s linear infinite}"
    "@keyframes bob{0%,100%{transform:translateY(2px)}50%{transform:translateY(-3px)}}.bob{animation:bob 5s ease-in-out infinite}"
    "@keyframes sway{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}.sway{animation:sway 6s ease-in-out infinite}"
    "@keyframes flicker{0%,100%{transform:scale(1) rotate(-2deg)}30%{transform:scale(.93,1.08) rotate(2deg)}"
    "65%{transform:scale(1.04,.9) rotate(-1deg)}}.flicker{animation:flicker 1.7s ease-in-out infinite}"
    "@keyframes blink{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.08)}}"
    ".blink{animation:blink 5.5s linear infinite;transform-box:fill-box;transform-origin:center}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def blend(colour: str, other: str, share: float) -> str:
    return "#" + "".join(
        f"{round(int(colour[i:i + 2], 16) * share + int(other[i:i + 2], 16) * (1 - share)):02X}" for i in (1, 3, 5)
    )


# ------------------------------------------------------------------ vessels, standing on 0,0

def star(x: float, y: float, r: float, delay: float = 0) -> str:
    q = r * .12
    return (
        f'<path class="twinkle" style="animation-delay:-{delay:.1f}s" d="M{x:g} {y - r:g}Q{x + q:g} {y - q:g} {x + r:g} {y:g}'
        f'Q{x + q:g} {y + q:g} {x:g} {y + r:g}Q{x - q:g} {y + q:g} {x - r:g} {y:g}Q{x - q:g} {y - q:g} {x:g} {y - r:g}Z"/>'
    )


def waves(y: float) -> str:
    """The surface of a liquid; it repeats every 40 units, so that it can slide along."""
    return f"M-100 {y:g}{'q10 -5 20 0t20 0' * 5}V4H-100Z"


def stardust(colour: str) -> str:
    rng = random.Random(5)
    dust = "".join(
        f'<circle cx="{rng.uniform(-42, 42):.1f}" cy="{-4 - rng.random() ** 1.6 * 24:.1f}" r="{rng.uniform(.7, 1.9):.1f}"/>' for _ in range(70)
    )
    motes = "".join(
        f'<circle class="twinkle" style="animation-delay:-{i * .7:.1f}s" cx="{rng.uniform(-36, 36):.1f}" cy="{rng.uniform(-88, -36):.1f}" r="{rng.uniform(.8, 1.6):.1f}"/>'
        for i in range(14)
    )
    return (
        f'<path d="M-60 2V-16Q-28 -34 2 -22T60 -20V2Z" fill="{colour}" opacity=".45"/><path d="M-60 2V-8Q-20 -20 10 -12T60 -10V2Z" fill="{colour}"/>'
        f'<g fill="{CREAM}">{dust}{motes}</g><g fill="{colour}">{star(0, -58, 24)}{star(25, -78, 9, 1.2)}{star(-26, -42, 8, 2.1)}{star(27, -38, 6, .6)}</g>'
        f'<g fill="{CREAM}">{star(0, -58, 9)}</g>'
    )


def moonwater(colour: str) -> str:
    return (
        f'<path class="slosh" d="{waves(-62)}" fill="{colour}" opacity=".4"/>'
        f'<path class="slosh" style="animation-duration:9s" d="{waves(-55)}" fill="{colour}" opacity=".55"/>'
        f'<path d="M7 -51A19 19 0 1 0 19 -21A22 22 0 0 1 7 -51Z" fill="{CREAM}" class="bob"/>'
        f'<g stroke="{CREAM}" stroke-width="1.4" stroke-linecap="round" opacity=".6"><path d="M-28 -10h14M-8 -7h20M18 -11h9"/></g>'
        f'<g fill="none" stroke="{CREAM}" stroke-width="1.1" opacity=".8"><circle cx="-24" cy="-36" r="2.6"/><circle cx="27" cy="-42" r="2"/>'
        '<circle cx="-18" cy="-46" r="1.5"/></g>'
    )


def nightshade(colour: str) -> str:
    leaf, stem = "#6F8F72", "#4F6D5C"
    leaves = "".join(
        f'<path d="M0 0C10 -13 25 -12 34 0C25 9 10 9 0 0Z" transform="translate({x} {y}) rotate({turn}) scale({size})" fill="{leaf}"/>'
        f'<path d="M0 0H28" transform="translate({x} {y}) rotate({turn}) scale({size})" stroke="{stem}" stroke-width="1.3"/>'
        for x, y, turn, size in ((0, -26, -24, .95), (-2, -34, 200, .95), (2, -56, -42, .8), (0, -62, 218, .8))
    )
    bells = "".join(
        f'<path d="M{x} {y - 9}q0 -5 {-x * .3:.1f} -7" fill="none" stroke="{stem}" stroke-width="1.5"/>'
        f'<path d="M{x} {y - 10}C{x + 9} {y - 9} {x + 7} {y + 1} {x + 11} {y + 7}L{x + 5} {y + 5}L{x} {y + 9}L{x - 5} {y + 5}L{x - 11} {y + 7}'
        f'C{x - 7} {y + 1} {x - 9} {y - 9} {x} {y - 10}Z" fill="{colour}"/><path d="M{x} {y + 5}v6" stroke="#EBCB8B" stroke-width="2" stroke-linecap="round"/>'
        for x, y in ((-20, -64), (21, -70))
    )
    berries = "".join(
        f'<circle cx="{x}" cy="{y}" r="6.5" fill="#2B1744" stroke="{colour}" stroke-width="1.3"/><circle cx="{x - 2}" cy="{y - 2}" r="1.5" fill="{CREAM}"/>'
        for x, y in ((-32, -9), (-18, -8), (20, -8), (34, -9), (8, -8))
    )
    return (
        f'<g class="sway"><path d="M0 0C-5 -28 5 -50 0 -84M0 -74Q-10 -86 -14 -80M1 -78Q10 -92 15 -86" fill="none" stroke="{stem}" stroke-width="2.4"/>'
        f'{leaves}{bells}</g>{berries}<g class="bob"><path d="{BAT}" fill="{colour}" transform="translate(-31 -87) rotate(-8) scale(.45)"/></g>'
    )


def ember(colour: str) -> str:
    rng = random.Random(3)
    coals = "".join(
        f'<path d="M{x - 11} {y}l3 -10l10 -4l9 5l1 9l-7 6h-11Z" fill="{fill}" stroke="{colour}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<path d="M{x - 6} {y - 3}l6 -4l5 5" fill="none" stroke="#EBCB8B" stroke-width="1.3" class="twinkle" style="animation-delay:-{(x + 60) % 7 * .5}s"/>'
        for x, y, fill in ((-34, -5, "#3A1A1E"), (-11, -4, "#4A1F20"), (13, -5, "#3A1A1E"), (36, -4, "#4A1F20"), (-22, -17, "#4A1F20"), (2, -18, "#5A2622"), (25, -17, "#3A1A1E"))
    )
    sparks = "".join(
        f'<circle class="twinkle" style="animation-delay:-{i * .5:.1f}s" cx="{rng.uniform(-30, 30):.1f}" cy="{rng.uniform(-96, -58):.1f}" r="{rng.uniform(.9, 1.8):.1f}"/>'
        for i in range(9)
    )
    return (
        f'<g class="flicker" style="transform-origin:0 -20px"><path d="M2 -94C10 -74 34 -62 26 -34C22 -20 10 -16 0 -16S-26 -22 -26 -40C-26 -54 -16 -58 -14 -72'
        f'C-6 -68 -4 -62 -4 -58C2 -66 4 -80 2 -94Z" fill="{colour}"/></g>'
        '<g class="flicker" style="transform-origin:0 -20px;animation-delay:-.6s"><path d="M2 -66C6 -54 18 -48 14 -32C12 -22 6 -18 0 -18S-14 -22 -14 -34C-14 -42 -8 -44 -6 -52C0 -50 2 -58 2 -66Z" '
        f'fill="#EBCB8B"/><path d="M1 -44q9 12 5 20q-5 5 -10 0q-4 -8 5 -20Z" fill="{CREAM}"/></g>{coals}<g fill="#EBCB8B">{sparks}</g>'
    )


def toadstool(colour: str) -> str:
    def cap(x: float, y: float, size: float, turn: float) -> str:
        return (
            f'<g transform="translate({x} {y}) scale({size}) rotate({turn})"><path d="M-7 0C-4 -16 -6 -30 -6 -42H6C6 -30 5 -16 8 0Z" fill="{CREAM}"/>'
            f'<path d="M-10 -31Q0 -25 10 -31L7 -38H-7Z" fill="#D9CBA8"/><path d="M-32 -38Q0 -28 32 -38L20 -43H-20Z" fill="#C9B58D"/>'
            f'<path d="M-33 -38C-32 -64 -14 -74 0 -74S32 -64 33 -38Q0 -46 -33 -38Z" fill="{colour}"/>'
            f'<path d="M-27 -46C-24 -60 -14 -68 -5 -70" fill="none" stroke="{CREAM}" stroke-width="1.6" stroke-linecap="round" opacity=".55"/>'
            f'<g fill="{CREAM}"><ellipse cx="-15" cy="-53" rx="5" ry="4.4"/><ellipse cx="4" cy="-63" rx="5.6" ry="4.4"/><ellipse cx="19" cy="-52" rx="4.4" ry="4"/>'
            '<circle cx="2" cy="-49" r="2.8"/><circle cx="-26" cy="-44" r="2"/></g></g>'
        )
    moss = "".join(f"M{x} -7q{lean} -5 {lean * 1.4:.1f} -11" for x, lean in ((-42, -2), (-36, 2), (-14, 2), (-9, -2), (10, 2), (15, -2), (40, 2), (45, -1)))
    return (
        cap(24, -6, .55, 8) + cap(-31, -6, .42, -9) + cap(-3, -5, 1.05, -2)
        + '<path d="M-60 3V-6Q-46 -14 -34 -8T-8 -8T18 -9T42 -8T60 -7V3Z" fill="#5E7F55"/><path d="M-60 3V-2Q-30 -8 0 -3T60 -3V3Z" fill="#3F5E48"/>'
        + f'<path d="{moss}" fill="none" stroke="#83A56F" stroke-width="1.5" stroke-linecap="round"/>'
    )


def fern(colour: str) -> str:
    """Fronds that bend under their own weight, with leaflets that shrink towards the tip."""
    fronds = []
    for index, (reach, tall, shade) in enumerate(((-34, 62, .7), (33, 66, .7), (-19, 88, .85), (21, 84, .85), (1, 98, 1))):
        leaflets, points = [], []
        for step in range(17):
            t = step / 16
            points.append((reach * t ** 1.9, -10 - tall * (t - .16 * t ** 4)))
        for step in range(3, 17):
            (x1, y1), (x2, y2) = points[step - 1], points[step]
            along = math.atan2(y2 - y1, x2 - x1)
            size = 15 * math.sin(math.pi * min(1, .22 + .8 * step / 17)) + 2
            for side in (-1, 1):
                angle = along + side * 1.05
                tx, ty = x2 + size * math.cos(angle), y2 + size * math.sin(angle)
                bx, by = 2.2 * math.cos(along), 2.2 * math.sin(along)
                leaflets.append(f"M{x2 - bx:.1f} {y2 - by:.1f}L{tx:.1f} {ty:.1f}L{x2 + bx:.1f} {y2 + by:.1f}Z")
        fill = blend(colour, "#1D3A30", shade)
        spine = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        fronds.append(
            f'<g class="sway" style="transform-origin:0 -10px;animation-delay:-{index * 1.3:.1f}s"><path d="{"".join(leaflets)}" fill="{fill}"/>'
            f'<path d="M{spine}" fill="none" stroke="{blend(fill, "#14281F", .6)}" stroke-width="1.5"/></g>'
        )
    return (
        "".join(fronds) + '<path d="M-60 3V-10Q-30 -17 0 -12T60 -11V3Z" fill="#4A3440"/>'
        f'<g fill="#8A6F78"><circle cx="-28" cy="-6" r="2"/><circle cx="-12" cy="-8" r="1.3"/><circle cx="15" cy="-6" r="1.8"/><circle cx="30" cy="-8" r="1.3"/></g>'
        f'<path d="M-6 -11q-9 -2 -9 -10a5 5 0 1 1 6 4" fill="none" stroke="{colour}" stroke-width="2.2" stroke-linecap="round"/>'
    )


def whisker(colour: str) -> str:
    """Whiskers only, as far as anyone can prove. The jar looks back."""
    hairs = "".join(
        f'<path d="M{8 * side} {y}Q{30 * side} {y + bend} {56 * side} {y + bend * 2.3:.1f}"/>'
        for side in (-1, 1) for y, bend in ((-32, -7), (-28, -1), (-24, 5))
    )
    eyes = "".join(
        f'<g class="blink"><path d="M{x - 13} -52Q{x} -67 {x + 13} -52Q{x} -41 {x - 13} -52Z" fill="{colour}"/>'
        f'<ellipse cx="{x}" cy="-53" rx="2.7" ry="6.5" fill="#0B0616"/><circle cx="{x + 3}" cy="-56" r="1.6" fill="{CREAM}"/></g>'
        for x in (-19, 19)
    )
    return (
        '<path d="M-37 4V-60L-33 -88L-15 -74Q0 -78 15 -74L33 -88L37 -60V4Z" fill="#0B0616" opacity=".85"/>'
        f'<path d="M-29 -70L-28 -79L-20 -73ZM29 -70L28 -79L20 -73Z" fill="{colour}" opacity=".4"/>'
        f'{eyes}<path d="M-4 -36H4L0 -31Z" fill="{CREAM}"/><path d="M0 -31v4M0 -27q-4 5 -9 2M0 -27q4 5 9 2" fill="none" stroke="{CREAM}" stroke-width="1.3" stroke-linecap="round"/>'
        f'<g fill="none" stroke="{CREAM}" stroke-width="1.4" stroke-linecap="round">{hairs}</g>'
    )


def rune(colour: str) -> str:
    stones = []
    glyphs = {
        "raido": "M-6 13V-13L6 -6L-6 0L6 13", "algiz": "M0 13V-13M0 1L-9 -10M0 1L9 -10", "othala": "M-8 13L6 -3L0 -12L-6 -3L8 13",
        "tiwaz": "M0 13V-13M-8 -5L0 -13L8 -5",
    }
    for index, (x, y, turn, size, name) in enumerate((
        (-27, -20, -14, .92, "algiz"), (25, -20, 10, .95, "othala"), (-2, -22, 3, 1, "tiwaz"), (2, -64, -5, 1.2, "raido"),
    )):
        fill = ("#40504F", "#384745", "#4A5B58", "#4A5B58")[index]
        stones.append(
            f'<g transform="translate({x} {y}) rotate({turn}) scale({size})"><path d="M-15 17C-20 4 -17 -15 -8 -20C2 -24 14 -19 17 -8C20 4 18 14 12 19C4 23 -10 23 -15 17Z" '
            f'fill="{fill}" stroke="#1A2524" stroke-width="1.4"/><path d="M-12 -10C-8 -17 0 -19 7 -17" fill="none" stroke="{CREAM}" stroke-width="1.2" opacity=".5" stroke-linecap="round"/>'
            f'<path d="{glyphs[name]}" fill="none" stroke="{colour}" stroke-width="5" opacity=".25" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path class="twinkle" style="animation-name:ember-glow;animation-delay:-{index * .9:.1f}s" d="{glyphs[name]}" fill="none" stroke="{colour}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'
        )
    return "<style>@keyframes ember-glow{50%{opacity:.5}}</style>" + "".join(stones)


def cork(y: float, half: float, tall: float = 15) -> str:
    return (
        f'<path d="M{-half} {y}L{-half - 2} {y - tall}Q0 {y - tall - 4} {half + 2} {y - tall}L{half} {y}Z" fill="{CORK}" stroke="{CREAM}" stroke-width="1.2"/>'
        f'<path d="M{half * .3:.1f} {y}L{half * .4:.1f} {y - tall - 1}Q{half} {y - tall - 1} {half + 2} {y - tall}L{half} {y}Z" fill="{CORK_SHADE}" opacity=".55"/>'
        f'<g fill="{CORK_SHADE}"><circle cx="{-half * .5:.1f}" cy="{y - tall * .6:.1f}" r="1.1"/><circle cx="0" cy="{y - tall * .3:.1f}" r=".9"/></g>'
    )


def lid(y: float, half: float, colour: str) -> str:
    """A turned lid with a knob."""
    deep = blend(colour, "#150C28", .4)
    return (
        f'<g fill="{deep}" stroke="{CREAM}" stroke-width="1.3" stroke-linejoin="round"><circle cy="{y - 21}" r="5"/>'
        f'<path d="M{-half} {y - 5}Q{-half * .5:.1f} {y - 17} 0 {y - 17}T{half} {y - 5}Z"/><rect x="{-half - 3}" y="{y - 6}" width="{2 * half + 6}" height="7" rx="2.5"/></g>'
    )


def rag(y: float, half: float, colour: str) -> str:
    """A cloth over the mouth, tied with string."""
    deep = blend(colour, "#150C28", .5)
    return (
        f'<path d="M{-half} {y}C{-half} {y - 15} {half} {y - 15} {half} {y}L{half + 8} {y + 11}L{half * .55:.1f} {y + 7}L{half * .2:.1f} {y + 13}'
        f'L{-half * .25:.1f} {y + 7}L{-half * .6:.1f} {y + 12}L{-half - 8} {y + 10}Z" fill="{deep}" stroke="{CREAM}" stroke-width="1.3" stroke-linejoin="round"/>'
        f'<path d="M{-half} {y}Q0 {y + 5} {half} {y}" fill="none" stroke="{CREAM}" stroke-width="2"/>'
        f'<path d="M{half * .5:.1f} {y + 2}q9 4 5 13M{half * .5:.1f} {y + 2}q-3 8 -8 11" fill="none" stroke="{CREAM}" stroke-width="1.4" stroke-linecap="round"/>'
    )


# Glass, contents and stopper of each vessel. At most 130 tall, or it hits the names above it.
VESSELS = {
    "stardust": ("M-13 -112V-98A51 51 0 0 0 -20 -3Q-20 0 -16 0H16Q20 0 20 -3A51 51 0 0 0 13 -98V-112Z", stardust, lambda c: cork(-111, 11)),
    "moonwater": ("M-12 -112V-92C-14 -76 -45 -60 -45 -27Q-45 0 -22 0H22Q45 0 45 -27C45 -60 14 -76 12 -92V-112Z", moonwater, lambda c: cork(-111, 10)),
    "nightshade": ("M-40 -100V-94Q-50 -90 -50 -80V-10Q-50 0 -40 0H40Q50 0 50 -10V-80Q50 -90 40 -94V-100Z", nightshade, lambda c: lid(-100, 40, c)),
    "ember": ("M-30 -104V-96C-52 -90 -56 -70 -56 -46Q-56 0 -34 0H34Q56 0 56 -46C56 -70 52 -90 30 -96V-104Z", ember, lambda c: lid(-104, 30, c)),
    "toadstool": ("M-48 0V-62C-48 -124 48 -124 48 -62V0Z", toadstool, None),
    "fern": ("M-38 -110V-106Q-46 -103 -46 -94V-9Q-46 0 -37 0H37Q46 0 46 -9V-94Q46 -103 38 -106V-110Z", fern, lambda c: rag(-111, 40, c)),
    "whisker": ("M-32 -104V-98C-50 -92 -54 -80 -54 -66V-14Q-54 0 -40 0H40Q54 0 54 -14V-66C54 -80 50 -92 32 -98V-104Z", whisker, lambda c: rag(-105, 34, c)),
    "rune": ("M-18 -112V-100Q-18 -94 -26 -93L-40 -90Q-46 -88 -46 -80V-8Q-46 0 -38 0H38Q46 0 46 -8V-80Q46 -88 40 -90L26 -93Q18 -94 18 -100V-112Z", rune, lambda c: cork(-111, 16)),
}


def vessel(item: brew.Ingredient) -> str:
    """A jar about 110 wide that stands on the origin."""
    glass, contents, stopper = VESSELS[item.key]
    colour = accent(item.key, DARK)
    light, dark = blend(colour, "#1A1030", .34), blend(colour, "#0C0718", .1)
    base = ""
    if item.key == "toadstool":  # a cloche: a wooden foot instead of a stopper
        base = (
            f'<g stroke="{CREAM}" stroke-width="1.3"><path d="M-60 0V-7Q-60 -10 -57 -10H57Q60 -10 60 -7V0Z" fill="{CORK_SHADE}"/><circle cy="-123" r="5.5" fill="{light}"/></g>'
        )
    lift = -10 if base else 0
    return (
        f'<radialGradient id="glass-{item.key}" cx=".5" cy=".62" r=".72"><stop stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></radialGradient>'
        f'<radialGradient id="halo-{item.key}"><stop stop-color="{colour}" stop-opacity=".34"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="in-{item.key}"><path d="{glass}"/></clipPath>'
        f'<ellipse cy="-52" rx="92" ry="80" fill="url(#halo-{item.key})"/>{base}<g transform="translate(0 {lift})">'
        f'<path d="{glass}" fill="url(#glass-{item.key})"/><g clip-path="url(#in-{item.key})">{contents(colour)}</g>'
        f'<g clip-path="url(#in-{item.key})"><path d="{glass}" fill="none" stroke="{CREAM}" stroke-width="13" opacity=".09"/>'
        f'<path d="{glass}" transform="translate(7 5) scale(.92)" fill="none" stroke="{CREAM}" stroke-width="2.4" opacity=".5" '
        'stroke-dasharray="0 26 26 9 9 2000" stroke-linecap="round"/></g>'
        f'<path d="{glass}" fill="none" stroke="{CREAM}" stroke-width="1.7" stroke-linejoin="round"/>'
        f'{stopper(colour) if stopper else ""}</g>'
    )


def label(item: brew.Ingredient) -> str:
    return f"{item.label}: colours the potion {item.effect}"


def caption(x: float, y: float, item: brew.Ingredient, theme: Theme, scale: float = 1) -> str:
    return grimoire.heading(x, y, item.label, theme.text, 19 * scale, anchor="middle") + (
        f'<text x="{x:g}" y="{y + 18 * scale:g}" fill="{accent(item.key, theme)}" font-family="{grimoire.TEXT}" font-style="italic" '
        f'font-size="{17 * scale:g}" text-anchor="middle">{esc(item.effect)}</text>'
    )


STYLE = grimoire.font_css("display", "text-italic") + CSS


def render(item: brew.Ingredient, theme: Theme) -> str:
    """The jar on its own, for the live page."""
    body = f'<g transform="translate({WIDTH / 2:g} 184) scale(1.3)">{vessel(item)}</g>{caption(WIDTH / 2, 212, item, theme, 1.25)}'
    return library.svg(WIDTH, HEIGHT, label(item), STYLE, body)


# ------------------------------------------------------------------ the shelves

def edges(column: int) -> tuple[int, int]:
    """Left side and width of a slice, in whole pixels of the page. See library.PAGE."""
    left, right = (round(library.PAGE * step / PER_ROW) for step in (column, column + 1))
    return left, right - left


def render_slice(index: int, theme: Theme) -> str:
    item = brew.INGREDIENTS[index]
    row, column = divmod(index, PER_ROW)
    x, pixels = edges(column)
    left, width = x * library.UNIT, pixels * library.UNIT
    top = cauldron.HEIGHT + STOREY * row
    base = top + STOREY - CAPTION
    stars = [(sx, sy) for sx, sy in library.star_grid(base) if top - 5 < sy < base + 5 and left - 5 < sx < left + width + 5]
    middle = left + width / 2
    body = (
        library.wallpaper(ROOM_HEIGHT, theme, stars) + library.board(base, theme)
        + f'<g transform="translate({middle:.2f} {base})">{vessel(item)}</g>' + caption(round(middle, 2), base + 38, item, theme)
    )
    return library.svg(
        width, STOREY, label(item), STYLE, body, left=left, top=top, fit=library.FILL,
        shown=(pixels, round(STOREY / library.UNIT)),
    )


def room_html() -> str:
    """The cauldron and the jars, without white space between the images: it would show as gaps in the room."""
    def picture(name: str, alt: str, share: float) -> str:
        dark, light = (
            f"{IMAGES}/{path.name}?v={hashlib.sha256(path.read_bytes()).hexdigest()[:16]}"
            for path in (OUT_DIR / f"{name}-{theme.name}.svg" for theme in THEMES)
        )
        return (
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}">'
            f'<source media="(prefers-color-scheme: light)" srcset="{light}">'
            f'<img src="{dark}" alt="{esc(alt)}" width="{share:.6f}%" align="top"></picture>'
        )

    tiles = [picture("cauldron", "The Witch Cauldron: a pot over a fire, bubbling in the colours of its seven ingredients. "
                     "Beside it, a spell book sings and a cat stalks a spark.", 100)]
    for index, item in enumerate(brew.INGREDIENTS):
        # Rounded up a hair, as in the library.
        share = math.ceil(edges(index % PER_ROW)[1] / library.PAGE * 1e8) / 1e6
        url = f"{ISSUES}?title={quote(f'brew: {item.key}', safe='')}&body={quote(ISSUE_BODY, safe='')}"
        tiles.append(f'<a href="{esc(url)}">{picture(f"shelf-{item.key}", f"Add {item.label.lower()}: {item.effect}", share)}</a>')
    return '<p align="center">' + "\n>".join(tile[:-1] for tile in tiles) + "></p>"


def update_readme() -> None:
    text = README_PATH.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise RuntimeError("The README is missing the BREW:SHELF markers")
    head, rest = text.split(START, 1)
    README_PATH.write_text(f"{head}{START}\n{room_html()}\n{END}{rest.split(END, 1)[1]}", encoding="utf-8")


def render_all() -> list[Path]:
    paths = []
    for index, item in enumerate(brew.INGREDIENTS):
        paths += write_pair(OUT_DIR / item.key, lambda theme: render(item, theme))
        paths += write_pair(OUT_DIR / f"shelf-{item.key}", lambda theme: render_slice(index, theme))
    return paths
