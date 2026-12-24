"""The banner: a ringed cauldron beside the name, with steam and small details from the pot.

Each ingredient owns one layer with POT_SIZE ranks; one more in the pot reveals one
more rank. Positions never depend on the pot, so the live page can load the preview
(every rank drawn) and simply hide what has not been brewed yet.
"""

from __future__ import annotations

import math
import random
import re
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import brew  # noqa: E402
import grimoire  # noqa: E402
from nord import (  # noqa: E402
    ASSETS, NORD11, NORD12, NORD13, REPO_ROOT, Theme, esc, svg_open, text, update_readme_asset_links,
)

OUT_STEM = ASSETS / "header" / "brew"
PREVIEW_STEM = REPO_ROOT / "docs" / "banner"
README_PATH = REPO_ROOT / "README.md"
LINK_RE = re.compile(r"assets/header/brew-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])")

WIDTH, HEIGHT = 1200, 300
EMBLEM_X, EMBLEM_Y, EMBLEM_R = 154, 150, 108
LINE_Y = 250                     # the hairline small things stand on
# The pot is drawn in its own coordinates, then scaled into the ring.
POT_X, POT_Y, POT_FLOOR = 0, -52, 66
POT_SCALE = .6
RIM_Y = EMBLEM_Y + POT_Y * POT_SCALE
# One pop colour, from the violet light in the profile photo; deeper on parchment to stay readable.
POP = {"dark": "#D07BEB", "light": "#8A22A8"}
FIRST, LAST = "Marie-Lynne", "Block"
NAME = f"{FIRST} {LAST}"
TEXT_X = 296
TAGLINES = [
    "AI Expert · Technology Coach",
    "Music Technologist",
    "Creative Coder · Mathemagician · Binary Bard",
    "Sound Designer · Producer · Mastering Engineer",
    "Humanising the AI era, one commit at a time",
]
TAGLINE_S = 4
GLYPHS = ("λ", "{ }", "ᚱ", "</>", "ᛗ", ";", "ᛒ", "∞", "ᛉ", "&&", "ᚨ", "π", "ᛟ", "01")
RANKS = range(1, brew.POT_SIZE + 1)

CSS = (
    "@keyframes sway{from{transform:rotate(-.7deg)}to{transform:rotate(.9deg)}}"
    f".sway{{animation:sway 9s ease-in-out infinite alternate;transform-origin:{EMBLEM_X}px {RIM_Y:g}px}}"
    "@keyframes twinkle{50%{opacity:.25}}.twinkle{animation:twinkle 4s ease-in-out infinite}"
    "@keyframes shoot{0%,88%{transform:none;opacity:0}90%{opacity:1}97%,100%{transform:translate(-190px,62px);opacity:0}}"
    ".shoot{opacity:0;animation:shoot 13s linear infinite}"
    "@keyframes drift{from{transform:translateX(-34px)}to{transform:translateX(34px)}}"
    ".drift{animation:drift 14s ease-in-out infinite alternate}"
    "@keyframes fly{0%,100%{transform:none}25%{transform:translate(-46px,-16px)}50%{transform:translate(-84px,6px)}"
    "75%{transform:translate(-32px,18px)}}.fly{animation:fly 15s ease-in-out infinite}"
    "@keyframes flap{50%{transform:scaleY(.35)}}.flap{animation:flap .42s ease-in-out infinite}"
    "@keyframes spark{0%{transform:none;opacity:0}12%{opacity:1}100%{transform:translate(var(--dx),-150px);opacity:0}}"
    ".spark{animation:spark 4s ease-out infinite}"
    "@keyframes flame{50%{transform:scaleY(.7)}}"
    ".flame{animation:flame 1.1s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}"
    "@keyframes blink{0%,44%,48%,100%{transform:none}46%{transform:scaleY(.06)}}"
    ".blink{animation:blink 7s linear infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes bob{from{transform:rotate(-2.5deg)}to{transform:rotate(2.5deg)}}"
    ".bob{animation:bob 4s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 100%}"
    "@keyframes rise{0%{transform:translateY(26px);opacity:0}25%,70%{opacity:.95}100%{transform:translateY(-34px);opacity:0}}"
    ".rise{animation:rise 9s ease-in-out infinite}"
    "@keyframes bubble{0%{transform:scale(.2);opacity:0}20%{opacity:1}80%{transform:translateY(-34px);opacity:.9}"
    "100%{transform:translateY(-42px) scale(1.4);opacity:0}}"
    ".bubble{animation:bubble 3.5s ease-out infinite;transform-box:fill-box;transform-origin:center}"
    f"@keyframes line{{0%{{opacity:0}}2%,{100 / len(TAGLINES) - 2:g}%{{opacity:1}}{100 / len(TAGLINES):g}%,100%{{opacity:0}}}}"
    f".line{{opacity:0;animation:line {TAGLINE_S * len(TAGLINES)}s linear infinite}}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}.line-0{opacity:1}}"
)


def delay(rng: random.Random, longest: float) -> str:
    """A negative delay, so everything is already moving when the image loads."""
    return f'style="animation-delay:-{rng.uniform(0, longest):.1f}s"'


# ----------------------------------------------------------------------------- ingredient layers
# Each returns the markup one more helping adds. `n` runs from 1 to POT_SIZE.

def stardust(n: int, rng: random.Random, theme: Theme) -> str:
    parts = []
    for i in range(4):
        x, y, r = rng.uniform(300, WIDTH - 20), rng.uniform(14, 92), rng.uniform(3.5, 9 if i < 1 else 5.5)
        parts.append(
            f'<path class="twinkle" {delay(rng, 4)} d="M{x:.0f} {y - r:.1f}q0 {r:.1f} {r:.1f} {r:.1f}q-{r:.1f} 0 -{r:.1f} {r:.1f}'
            f'q0 -{r:.1f} -{r:.1f} -{r:.1f}q{r:.1f} 0 {r:.1f} -{r:.1f}Z"/>'
        )
    if n % 2 == 0:
        x, y = rng.uniform(560, 1000), rng.uniform(16, 40)
        parts.append(
            f'<path class="shoot" {delay(rng, 13)} d="M{x:.0f} {y:.0f}l70 -23" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'
        )
    return "".join(parts)


def moonwater(n: int, rng: random.Random, theme: Theme) -> str:
    return "".join(
        f'<ellipse class="drift" {delay(rng, 28)} cx="{rng.uniform(420, WIDTH - 120):.0f}" cy="{rng.uniform(LINE_Y - 8, LINE_Y + 4):.0f}" '
        f'rx="{rng.uniform(110, 200):.0f}" ry="{rng.uniform(5, 10):.0f}" fill="url(#mist)"/>'
        for _ in range(3)
    )


BAT = ("M0 -3L2 -6L3 -2Q10 -11 24 -8Q18 -4 18 3Q12 -1 9 4Q5 1 0 7"
       "Q-5 1 -9 4Q-12 -1 -18 3Q-18 -4 -24 -8Q-10 -11 -3 -2L-2 -6Z")


def nightshade(n: int, rng: random.Random, theme: Theme) -> str:
    parts = []
    for lo, hi in ((930, 1050), (1050, 1170)):
        x, y = rng.uniform(lo, hi), rng.uniform(104, 206)
        parts.append(
            f'<g transform="translate({x:.0f} {y:.0f}) scale({rng.uniform(.5, .95):.2f})">'
            f'<g class="fly" {delay(rng, 15)}><path class="flap" {delay(rng, .4)} d="{BAT}"/></g></g>'
        )
    return "".join(parts)


def ember(n: int, rng: random.Random, theme: Theme) -> str:
    side = 1 if n % 2 else -1
    x, h = POT_X + side * (6 + n * 7), 62 - n * 4
    flame = (
        f'<path class="flame" {delay(rng, 1)} fill="{(NORD11, NORD12, NORD13)[n % 3]}" '
        f'd="M{x} {POT_FLOOR}q-15 -14 0 -{h}q15 {h - 14} 0 {h}Z"/>'
    )
    sparks = "".join(
        f'<circle class="spark" cx="{POT_X + s * rng.uniform(62, 104):.0f}" cy="{rng.uniform(POT_FLOOR - 28, POT_FLOOR - 4):.0f}" '
        f'r="{rng.uniform(1.4, 3):.1f}" style="--dx:{s * rng.uniform(5, 70):.0f}px;animation-delay:-{rng.uniform(0, 4):.1f}s"/>'
        for s in (-1, 1, -1, 1)
    )
    return flame + sparks


def toadstool(n: int, rng: random.Random, theme: Theme) -> str:
    parts = []
    for slot in (n - 1, n + 6):
        x, s = 330 + slot * 5 % 14 * 60 + rng.uniform(-3, 3), rng.uniform(.5, .85)
        parts.append(
            f'<g transform="translate({x:.0f} {LINE_Y}) scale({s:.2f})">'
            f'<path d="M-4 0Q-2 -10 -4 -17H4Q2 -10 4 0Z" fill="{theme.text if theme.name == "dark" else theme.muted}"/>'
            f'<path d="M-15 -15Q-13 -32 0 -32T15 -15Q0 -10 -15 -15Z"/>'
            f'<g fill="{cream(theme)}"><circle cx="-6" cy="-20" r="2.4"/><circle cx="3" cy="-26" r="2"/>'
            '<circle cx="8" cy="-18" r="1.8"/></g></g>'
        )
    return "".join(parts)


def fern(n: int, rng: random.Random, theme: Theme) -> str:
    parts = []
    for slot in (n - 1, n + 6):
        x = 350 + slot * 5 % 14 * 60 + rng.uniform(-3, 3)
        fronds = []
        for lean in (-1, -.35, .4, 1):
            height, reach = rng.uniform(16, 27), lean * rng.uniform(7, 11)
            fronds.append(f"M0 0Q{reach * .2:.1f} {-height * .7:.1f} {reach:.1f} {-height:.1f}")
            for t in (.35, .5, .65, .8):
                px = 2 * t * (1 - t) * reach * .2 + t * t * reach
                py = -(2 * t * (1 - t) * height * .7 + t * t * height)
                size = 6 * (1.1 - t)
                fronds.append(f"M{px:.1f} {py:.1f}l{size:.1f} {-size * .5:.1f}M{px:.1f} {py:.1f}l{-size:.1f} {-size * .5:.1f}")
        parts.append(
            f'<g transform="translate({x:.0f} {LINE_Y})"><path class="bob" {delay(rng, 8)} '
            f'd="{"".join(fronds)}" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></g>'
        )
    return "".join(parts)


def whisker(n: int, rng: random.Random, theme: Theme) -> str:
    parts = []
    for slot in (n - 1, n + 6):
        x, y, s = 373 + slot * 5 % 14 * 60 + rng.uniform(-2, 2), LINE_Y - 9, rng.uniform(.75, 1.05)
        eyes = "".join(
            f'<path d="M{e - 6} 0Q{e} -7 {e + 6} 0Q{e} 6 {e - 6} 0Z"/>'
            f'<ellipse cx="{e}" cy="-.4" rx="1.3" ry="3.2" fill="{theme.bg}"/>' for e in (-9, 9)
        )
        parts.append(f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g class="blink" {delay(rng, 7)}>{eyes}</g></g>')
    return "".join(parts)


def rune(n: int, rng: random.Random, theme: Theme) -> str:
    parts = []
    for i in (n - 1, n + 6):
        x, y = 965 + (i * 5 % 14) * 15, rng.uniform(112, 208)
        parts.append(
            f'<text class="rise" {delay(rng, 9)} x="{x:.0f}" y="{y:.0f}" font-size="{rng.uniform(15, 22):.0f}" '
            f'font-family="ui-monospace, Menlo, Consolas, monospace" text-anchor="middle">{esc(GLYPHS[i])}</text>'
        )
    return "".join(parts)


# Back to front.
AT_POT = {"ember": ember}   # in the pot's own coordinates
SKY = {"stardust": stardust, "nightshade": nightshade, "rune": rune}
ON_LINE = {"whisker": whisker, "fern": fern, "toadstool": toadstool, "moonwater": moonwater}


def layers(group: dict, amounts: dict[str, int], theme: Theme) -> str:
    parts = []
    for key, draw in group.items():
        colour = tint(brew.BY_KEY[key].colour, theme)
        ranks = "".join(
            f'<g data-ingredient="{key}" data-rank="{n}">{draw(n, random.Random(f"{key}-{n}"), theme)}</g>'
            for n in RANKS if n <= amounts[key]
        )
        if ranks:
            parts.append(f'<g fill="{colour}" color="{colour}">{ranks}</g>')
    return "".join(parts)


def cream(theme: Theme) -> str:
    return theme.text if theme.name == "dark" else theme.bg


def tint(colour: str, theme: Theme) -> str:
    """Nord pastels vanish on parchment, so the light scene steeps them in ink."""
    if theme.name == "dark":
        return colour
    mix = [round(int(colour[i:i + 2], 16) * .68 + int(theme.text[i:i + 2], 16) * .32) for i in (1, 3, 5)]
    return "#" + "".join(f"{c:02X}" for c in mix)


# ----------------------------------------------------------------------------- the scene itself

def moon(moons: tuple[int, ...], theme: Theme) -> str:
    lit = theme.text if theme.name == "dark" else theme.accent
    return "".join(
        f'<g data-moon="{m}">{grimoire.moon(WIDTH - 52, 48, 17, m / 8, lit, lit)}</g>' for m in moons
    )


def steam() -> str:
    """One fine line per ingredient, in its colour, from the pot out over the name."""
    lines = []
    for i in range(brew.POT_SIZE):
        o, x = (i - 3) * 7, EMBLEM_X + (i - 3) * 9
        wave = 15 + i * 2
        lines.append(
            f'<path class="sway" style="animation-duration:{8 + i * 1.3:.1f}s;animation-delay:-{i * 2.7:.1f}s;stroke:var(--c{i})" '
            f'd="M{x} {RIM_Y:g}C{x - 6} 78 {218 + o} {52 + o} {330 + o} {54 + o}S{500 + o} {54 + o + wave} {620 + o} {52 + o}'
            f'S{800 + o} {52 + o - wave} {920 + o} {54 + o}S{1080 + o} {54 + o + wave} 1230 {46 + o}"/>'
        )
    return f'<g mask="url(#fade)" fill="none" stroke-width="2" stroke-linecap="round" opacity=".8">{"".join(lines)}</g>'


def cauldron(theme: Theme) -> str:
    x, y = POT_X, POT_Y
    flames = "".join(
        f'<path class="flame" style="animation-delay:-{d}s" d="M{x + dx} {POT_FLOOR}q-12 -11 0 -{h}q12 {h - 11} 0 {h}Z" fill="{c}"/>'
        for dx, h, c, d in ((-34, 26, NORD12, 0), (-12, 36, NORD13, .5), (11, 31, NORD12, .9), (33, 28, NORD13, .3))
    )
    bubbles = "".join(
        f'<circle class="bubble" style="animation-delay:-{i * .5:.1f}s;fill:var(--c{i})" cx="{x + (i * 3 % 7 - 3) * 18}" cy="{y - 1}" r="{5 + i * 2 % 5}"/>'
        for i in range(brew.POT_SIZE)
    )
    body = (
        f'<g fill="{theme.panel}" stroke="{theme.text}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">'
        f'<path d="M{x - 52} {y + 70}l-14 48M{x + 52} {y + 70}l14 48" stroke-width="5"/>'
        f'<path d="M{x - 80} {y}C{x - 116} {y + 52} {x - 64} {y + 86} {x} {y + 86}S{x + 116} {y + 52} {x + 80} {y}Z"/>'
        f'<path d="M{x - 92} {y + 20}a13 13 0 1 0 -2 24M{x + 92} {y + 20}a13 13 0 1 1 2 24" fill="none"/>'
        f'<ellipse cx="{x}" cy="{y}" rx="90" ry="12"/></g>'
        f'<ellipse cx="{x}" cy="{y}" rx="78" ry="7.5" fill="url(#liquid)"/>'
        f'<g transform="translate({x} {y + 47})" fill="none" stroke="{theme.accent}" stroke-width="1.8">'
        f'<circle r="20"/><path d="M0 -20L17.3 10H-17.3Z"/><circle r="3.4" fill="{theme.accent}"/></g>'
    )
    return body + flames + bubbles


def lettering(name: str, theme: Theme) -> str:
    title = (
        f'<text x="{TEXT_X}" y="164" fill="{theme.text}" font-family="{grimoire.SERIF}" font-size="78">'
        f'{esc(FIRST)} <tspan font-style="italic" fill="{theme.accent}">{esc(LAST)}</tspan></text>'
    )
    lines = "".join(
        f'<g class="line line-{i}" style="animation-delay:{i * TAGLINE_S}s">'
        f'{text(TEXT_X + 4, 205, line, theme.text, 20)}</g>'
        for i, line in enumerate(TAGLINES)
    )
    potion = (
        f'<text x="{WIDTH - 40}" y="279" fill="{theme.muted}" font-family="{grimoire.SERIF}" font-size="18" text-anchor="end">'
        f'now brewing: <tspan data-potion="" font-style="italic">{esc(name)}</tspan></text>'
    )
    return title + lines + potion


def scene(keys: list[str], amounts: dict[str, int], moons: tuple[int, ...], theme: Theme) -> str:
    theme = replace(theme, accent=POP[theme.name])
    # An underfilled pot repeats what it has, so there is always steam in every slot.
    colours = [tint(brew.BY_KEY[k].colour, theme) for k in keys] or [theme.muted]
    slots = ";".join(f"--c{i}:{colours[i % len(colours)]}" for i in range(brew.POT_SIZE))
    name = brew.potion_name(keys)
    stops = "".join(
        f'<stop offset="{i / (brew.POT_SIZE - 1):.3f}" style="stop-color:var(--c{i})"/>' for i in range(brew.POT_SIZE)
    )
    mist = brew.BY_KEY["moonwater"].colour
    return (
        svg_open(WIDTH, HEIGHT, theme, f"{NAME}. A simmering cauldron, now brewing: {name}", f'style="{slots}"')
        + f"<defs><style>{grimoire.font_css('roman', 'italic')}{grimoire.RING_CSS}{CSS}</style>"
        f'<clipPath id="card"><rect width="{WIDTH}" height="{HEIGHT}" rx="12"/></clipPath>'
        f'<linearGradient id="liquid">{stops}</linearGradient>'
        f'<radialGradient id="mist"><stop stop-color="{mist}" stop-opacity=".5"/><stop offset="1" stop-color="{mist}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="thin" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{WIDTH}" y2="0">'
        '<stop stop-color="#fff"/><stop offset=".45" stop-color="#fff" stop-opacity=".75"/><stop offset=".93" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{WIDTH}" height="{HEIGHT}"><rect width="{WIDTH}" height="{HEIGHT}" fill="url(#thin)"/></mask>'
        '</defs><g clip-path="url(#card)">'
        + steam() + moon(moons, theme) + layers(SKY, amounts, theme)
        + f'<g transform="translate({EMBLEM_X} {EMBLEM_Y})">{grimoire.ring(EMBLEM_R, theme.text, theme.accent)}'
        f'<g transform="scale({POT_SCALE})">{cauldron(theme)}{layers(AT_POT, amounts, theme)}</g></g>'
        + f'<path d="M{TEXT_X + 4} {LINE_Y}H{WIDTH - 40}" stroke="{theme.muted}" opacity=".45"/>'
        + layers(ON_LINE, amounts, theme) + lettering(name, theme)
        + "</g></svg>"
    )


def render(state: dict, theme: Theme) -> str:
    keys = brew.pot(state)
    return scene(keys, brew.counts(keys), (state["moon"],), theme)


def render_preview(theme: Theme) -> str:
    """Every rank and every moon, for the live page to switch on and off."""
    return scene([], {i.key: brew.POT_SIZE for i in brew.INGREDIENTS}, tuple(range(8)), theme)


def update_readme_links(paths: list[Path]) -> None:
    update_readme_asset_links(paths, README_PATH, LINK_RE, "banner")
