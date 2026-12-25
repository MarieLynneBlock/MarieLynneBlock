"""The cauldron above the ingredient jars, bubbling in the colours of what is in the pot."""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import brew  # noqa: E402
from banner import README_PATH, tint  # noqa: E402
from nord import ASSETS, NORD12, NORD13, Theme, esc, update_readme_asset_links  # noqa: E402

OUT_STEM = ASSETS / "brew" / "cauldron"
LINK_RE = re.compile(r"assets/brew/cauldron-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])")

WIDTH, HEIGHT = 360, 220
FLOOR = 118   # the rim is at the origin

CSS = (
    "@keyframes flame{50%{transform:scaleY(.7)}}"
    ".flame{animation:flame 1.1s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}"
    "@keyframes bubble{0%{transform:scale(.2);opacity:0}20%{opacity:1}80%{transform:translateY(-46px);opacity:.9}"
    "100%{transform:translateY(-56px) scale(1.4);opacity:0}}"
    ".bubble{animation:bubble 3.5s ease-out infinite;transform-box:fill-box;transform-origin:center}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def slot_colours(keys: list[str], theme: Theme) -> str:
    """CSS variables --c0 (oldest) to --c6; an underfilled pot repeats what it has."""
    colours = [tint(brew.BY_KEY[k].colour, theme) for k in keys] or [theme.muted]
    return ";".join(f"--c{i}:{colours[i % len(colours)]}" for i in range(brew.POT_SIZE))


def slot_stops() -> str:
    return "".join(
        f'<stop offset="{i / (brew.POT_SIZE - 1):.3f}" style="stop-color:var(--c{i})"/>' for i in range(brew.POT_SIZE)
    )


def render(state: dict, theme: Theme) -> str:
    keys = brew.pot(state)
    title = f"A cauldron, now brewing: {brew.potion_name(keys)}"
    flames = "".join(
        f'<path class="flame" style="animation-delay:-{d}s" d="M{x} {FLOOR}q-12 -11 0 -{h}q12 {h - 11} 0 {h}Z" fill="{c}"/>'
        for x, h, c, d in ((-34, 26, NORD12, 0), (-12, 36, NORD13, .5), (11, 31, NORD12, .9), (33, 28, NORD13, .3))
    )
    bubbles = "".join(
        f'<circle class="bubble" style="animation-delay:-{i * .5:.1f}s;fill:var(--c{i})" cx="{(i * 3 % 7 - 3) * 18}" cy="-1" r="{5 + i * 2 % 5}"/>'
        for i in range(brew.POT_SIZE)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'role="img" aria-label="{esc(title)}" style="{slot_colours(keys, theme)}"><title>{esc(title)}</title>'
        f'<defs><style>{CSS}</style><linearGradient id="liquid">{slot_stops()}</linearGradient></defs>'
        f'<g transform="translate({WIDTH // 2} 82)">'
        f'<g fill="{theme.panel}" stroke="{theme.text}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">'
        '<path d="M-52 70l-14 48M52 70l14 48" stroke-width="5"/>'
        '<path d="M-80 0C-116 52 -64 86 0 86S116 52 80 0Z"/>'
        '<path d="M-92 20a13 13 0 1 0 -2 24M92 20a13 13 0 1 1 2 24" fill="none"/>'
        '<ellipse rx="90" ry="12"/></g>'
        '<ellipse rx="78" ry="7.5" fill="url(#liquid)"/>'
        f'<g transform="translate(0 47)" fill="none" stroke="{theme.accent}" stroke-width="1.8">'
        f'<circle r="20"/><path d="M0 -20L17.3 10H-17.3Z"/><circle r="3.4" fill="{theme.accent}"/></g>'
        f"{flames}{bubbles}</g></svg>"
    )


def update_readme_links(paths: list[Path]) -> None:
    update_readme_asset_links(paths, README_PATH, LINK_RE, "cauldron")
