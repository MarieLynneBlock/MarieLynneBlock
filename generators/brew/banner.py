"""The banner: a ringed alchemy flask beside the name.

The composition never changes. A brew only sets the one accent colour, through
a CSS variable that the live page sets as well.
"""

from __future__ import annotations

import colorsys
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
    ASSETS, REPO_ROOT, Theme, esc, svg_open, text, update_readme_asset_links,
)

OUT_STEM = ASSETS / "header" / "brew"
PREVIEW_STEM = REPO_ROOT / "docs" / "banner"
README_PATH = REPO_ROOT / "README.md"
LINK_RE = re.compile(r"assets/header/brew-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])")

WIDTH, HEIGHT = 1200, 300
EMBLEM_X, EMBLEM_Y, EMBLEM_R = 154, 150, 108
FLASK_Y, FLASK_SCALE = 14, .88     # sits low in the ring, leaving room for the vapour
MOUTH_Y = FLASK_Y - 66 * FLASK_SCALE   # relative to the centre of the ring
ACCENT = "var(--accent)"   # the single colour of the banner, set by the newest ingredient
FIRST, LAST = "Marie-Lynne", "Block"
NAME = f"{FIRST} {LAST}"
TEXT_X = 312
TAGLINES = [
    "AI Expert · Technology Coach",
    "Music Technologist",
    "Creative Coder · Mathemagician · Binary Bard",
    "Sound Designer · Producer · Mastering Engineer",
    "Humanising the AI era, one commit at a time",
]
TAGLINE_S = 4
# Fixed stars in the quiet right-hand side: x, y, radius.
STARS = ((1034, 222, 6), (1084, 148, 10), (1136, 206, 5))

CSS = (
    "@keyframes puff{0%{transform:translate(0,8px) scale(.38);opacity:0}20%{opacity:.7}60%{opacity:.4}"
    "100%{transform:translate(var(--x),-80px) scale(1.3);opacity:0}}"
    ".puff{opacity:0;animation:puff 9s linear infinite}"
    "@keyframes escape{0%{transform:translateY(10px);opacity:0}15%{opacity:.9}50%{transform:translate(var(--x),-24px)}"
    "88%{transform:translate(calc(var(--x)*-.4),-50px);opacity:.8}100%{transform:translate(calc(var(--x)*-.4),-54px) scale(1.9);opacity:0}}"
    ".escape{opacity:0;animation:escape 6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes twinkle{50%{opacity:.25}}.twinkle{animation:twinkle 4s ease-in-out infinite}"
    "@keyframes slide{to{transform:translateX(40px)}}.liquid{animation:slide 3.2s linear infinite}"
    "@keyframes bubble{0%{transform:none;opacity:0}15%{opacity:1}55%{transform:translate(var(--x),-62px)}85%{opacity:.9}"
    "100%{transform:translate(var(--x),-104px);opacity:0}}.bubble{animation:bubble 4.6s ease-in infinite}"
    f"@keyframes line{{0%{{opacity:0}}2%,{100 / len(TAGLINES) - 2:g}%{{opacity:1}}{100 / len(TAGLINES):g}%,100%{{opacity:0}}}}"
    f".line{{opacity:0;animation:line {TAGLINE_S * len(TAGLINES)}s linear infinite}}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}.line-0{opacity:1}}"
)


BAT = ("M0 -3L2 -6L3 -2Q10 -11 24 -8Q18 -4 18 3Q12 -1 9 4Q5 1 0 7"
       "Q-5 1 -9 4Q-12 -1 -18 3Q-18 -4 -24 -8Q-10 -11 -3 -2L-2 -6Z")   # for the nightshade jar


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
    return "".join(
        f'<g data-moon="{m}">{grimoire.moon(WIDTH - 64, 60, 17, m / 8, theme.text, theme.text)}</g>' for m in moons
    )


def stars(theme: Theme) -> str:
    return f'<g fill="{theme.text}" opacity=".5">' + "".join(
        f'<path class="twinkle" style="animation-delay:-{i * 1.4:.1f}s" '
        f'd="M{x} {y - r}q0 {r} {r} {r}q-{r} 0 -{r} {r}q0 -{r} -{r} -{r}q{r} 0 {r} -{r}Z"/>'
        for i, (x, y, r) in enumerate(STARS)
    ) + "</g>"


def vapour() -> str:
    """Soft puffs in the accent colour, and a few bubbles that slip out and pop."""
    puffs = "".join(
        f'<circle class="puff" r="{r}" fill="url(#puff)" style="--x:{x}px;animation-delay:-{i * .6:.1f}s"/>'
        for i, (x, r) in enumerate((
            (-6, 24), (2, 22), (9, 25), (14, 22), (15, 24), (11, 22), (4, 25), (-3, 22),
            (-10, 24), (-15, 22), (-16, 25), (-14, 22), (-11, 24), (-9, 22), (-7, 25),
        ))
    )
    bubbles = "".join(
        f'<circle class="escape" cx="{x}" r="{r}" style="--x:{drift}px;animation-delay:-{i * 2}s"/>'
        for i, (x, r, drift) in enumerate(((-4, 2.6, -9), (3, 3.4, 11), (0, 2, -6)))
    )
    return (
        '<defs><radialGradient id="puff"><stop stop-color="var(--accent)" stop-opacity=".6"/>'
        '<stop offset=".5" stop-color="var(--accent)" stop-opacity=".22"/>'
        '<stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></radialGradient></defs>'
        f'<g transform="translate(0 {MOUTH_Y:.1f})">{puffs}'
        f'<g fill="none" stroke="{ACCENT}" stroke-width="1.4">{bubbles}</g></g>'
    )


def flask(theme: Theme) -> str:
    """Round flask centred on the origin; its liquid is a travelling sine wave."""
    # Two periods of 40 units on either side, so sliding by one period loops seamlessly.
    surface = "M-80 6" + "".join(f"q10 {-7 if i % 2 == 0 else 7} 20 0" for i in range(8)) + "V70H-80Z"
    outline = "M-12 -66V-26A47 47 0 1 0 12 -26V-66"
    bubbles = "".join(
        f'<circle class="bubble" cx="{x}" cy="50" r="{r}" style="--x:{-x * .8:g}px;animation-delay:-{d}s"/>'
        for x, r, d in ((-14, 3, 0), (10, 3.6, 1.6), (2, 2.2, 3.1))
    )
    return (
        f'<clipPath id="flask"><path d="{outline}Z"/></clipPath>'
        f'<g clip-path="url(#flask)"><path class="liquid" d="{surface}" fill="{ACCENT}"/></g>'
        f'<g fill="none" stroke="{theme.text}" stroke-width="1.4">{bubbles}</g>'
        f'<g fill="none" stroke="{theme.text}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{outline}"/><path d="M-19 -66H19"/><path d="M-34 6A36 36 0 0 1 -23 -13" opacity=".6"/></g>'
    )


def lettering(theme: Theme) -> str:
    title = (
        f'<text x="{TEXT_X}" y="160" fill="{theme.text}" font-family="{grimoire.SERIF}" font-size="84">'
        f'{esc(FIRST)} <tspan font-style="italic" fill="{theme.accent}">{esc(LAST)}</tspan></text>'
    )
    lines = "".join(
        f'<g class="line line-{i}" style="animation-delay:{i * TAGLINE_S - .4:g}s">'
        f'{text(TEXT_X + 4, 204, line, theme.text, 20)}</g>'
        for i, line in enumerate(TAGLINES)
    )
    return title + lines


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio."""
    def luminance(colour: str) -> float:
        channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        channels = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in channels]
        return .2126 * channels[0] + .7152 * channels[1] + .0722 * channels[2]

    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + .05) / (low + .05)


def accent(key: str, theme: Theme) -> str:
    """The ingredient's colour, a little livelier, and light or deep enough to write a name in."""
    rgb = [int(brew.BY_KEY[key].colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    hue, light, saturation = colorsys.rgb_to_hls(*rgb)
    saturation, step = min(1, saturation * 1.4), .01 if theme.name == "dark" else -.01
    while True:
        channels = colorsys.hls_to_rgb(hue, light, saturation)
        colour = "#" + "".join(f"{round(c * 255):02X}" for c in channels)
        if contrast(colour, theme.bg) >= 4.6 or not 0 < light < 1:
            return colour
        light += step


def scene(keys: list[str], moons: tuple[int, ...], theme: Theme) -> str:
    colour = accent(keys[-1], theme) if keys else theme.muted
    theme = replace(theme, accent=ACCENT)
    return (
        svg_open(WIDTH, HEIGHT, theme, f"{NAME}. Now brewing: {brew.potion_name(keys)}", f'style="--accent:{colour}"')
        + f"<defs><style>{grimoire.font_css('roman', 'italic')}{grimoire.RING_CSS}{CSS}</style>"
        "</defs>" + moon(moons, theme) + stars(theme)
        + f'<g transform="translate({EMBLEM_X} {EMBLEM_Y})">{grimoire.ring(EMBLEM_R, theme.text, theme.accent)}{vapour()}'
        f'<g transform="translate(0 {FLASK_Y}) scale({FLASK_SCALE})">{flask(theme)}</g></g>'
        + lettering(theme) + "</svg>"
    )


def render(state: dict, theme: Theme) -> str:
    return scene(brew.pot(state), (state["moon"],), theme)


def render_preview(theme: Theme) -> str:
    """An empty flask with every moon, for the live page to colour in."""
    return scene([], tuple(range(8)), theme)


def update_readme_links(paths: list[Path]) -> None:
    update_readme_asset_links(paths, README_PATH, LINK_RE, "banner")
