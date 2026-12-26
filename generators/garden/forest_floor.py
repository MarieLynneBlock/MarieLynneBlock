"""Scenery around the commit tree: moon, distant pines, mist, fireflies, a hut and two cats.

Only the moon carries data: it shows the real phase on the day the history was refreshed,
and its halo is as bright as the caller asks for.
"""

from __future__ import annotations

import math
import random

import grimoire
from nord import NORD13, Theme, cover_gradient

CSS = (
    "@keyframes drift{0%,100%{transform:translateX(-30px)}50%{transform:translateX(30px)}}"
    ".mist{animation:drift 26s ease-in-out infinite}"
    "@keyframes glow{0%,100%{opacity:0;transform:translate(0,0)}50%{opacity:.95;transform:translate(8px,-14px)}}"
    ".firefly{opacity:.5;animation:glow 6s ease-in-out infinite}"
    "@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}"
    ".eyes{animation:blink 5.5s linear infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes tail{0%,100%{transform:rotate(-12deg)}50%{transform:rotate(14deg)}}"
    ".tail{animation:tail 4s ease-in-out infinite}"
    "@keyframes tip{0%,100%{transform:rotate(-26deg)}50%{transform:rotate(30deg)}}"
    ".tip{animation:tip 4s ease-in-out -.7s infinite}"
    "@keyframes look{0%,22%,100%{transform:rotate(0)}28%,48%{transform:rotate(11deg)}56%,78%{transform:rotate(-9deg)}86%{transform:rotate(0)}}"
    ".look{animation:look 11s ease-in-out infinite}"
    "@keyframes twitch{0%,60%,66%,72%,100%{transform:rotate(0)}63%,69%{transform:rotate(17deg)}}"
    ".ear{animation:twitch 6.5s ease-in-out infinite}"
    "@keyframes wiggle{0%,58%,82%,100%{transform:rotate(0)}62%,70%,78%{transform:rotate(3.5deg)}66%,74%{transform:rotate(-2.5deg)}}"
    ".wiggle{animation:wiggle 8s ease-in-out infinite}"
    "@keyframes lure{0%,100%{transform:translate(0,0)}25%{transform:translate(9px,-12px)}50%{transform:translate(2px,-21px)}75%{transform:translate(-7px,-8px)}}"
    ".lure{animation:lure 8s ease-in-out infinite}"
    "@keyframes follow{0%,100%{transform:rotate(3deg)}25%{transform:rotate(-7deg)}50%{transform:rotate(-15deg)}75%{transform:rotate(-3deg)}}"
    ".follow{animation:follow 8s ease-in-out .15s infinite both}"
    "@keyframes smoke{0%{transform:translate(0,3px) scale(.3);opacity:0}12%{opacity:.6}"
    "35%{transform:translate(3px,-17px) scale(.8)}65%{transform:translate(-2px,-35px) scale(1.3);opacity:.4}"
    "100%{transform:translate(-15px,-60px) scale(2);opacity:0}}"
    "@keyframes sway-smoke{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(5deg)}}"
    ".plume{animation:sway-smoke 6.4s ease-in-out infinite}"
    ".smoke{animation:smoke 9.1s linear infinite;transform-box:fill-box;transform-origin:center}"
    "@media(prefers-reduced-motion:reduce)"
    "{.mist,.firefly,.eyes,.tail,.tip,.look,.ear,.wiggle,.lure,.follow,.hearth,.plume,.smoke{animation:none}}"
)


# Silhouettes against the cover-coloured sky: the pines from far to near, and the earth.
PINES = {"dark": ("#1F194A", "#19143D", "#130F30"), "light": ("#DDD5E2", "#D5CBDC", "#CBC0D5")}
# The lit part of the moon, and the light right around it.
MOONLIGHT = {"dark": ("#F1E3BC", "#F1E3BC"), "light": ("#F3CF85", "#F6D58E")}
EARTH = {"dark": "#0D0A20", "light": "#DAD1DF"}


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
        f'fill="{EARTH[theme.name]}"/>'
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
    colour = _blend("#2F2A55" if theme.name == "dark" else theme.grid, "#6D9E65" if theme.name == "dark" else "#617F45", .5)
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
    lit, warm = MOONLIGHT[theme.name]
    radius, strength = halo
    strength *= 1 if theme.name == "dark" else .6
    # Moonlight: strongest at the rim of the moon, then falling away quickly and taking on the colour of the brew.
    light = "".join(
        f'<stop offset="{(32 + (radius - 32) * t) / radius:.3f}" stop-color="{_blend(theme.accent, warm, min(1, .3 + 1.6 * t))}" '
        f'stop-opacity="{strength * (1 - t) ** 1.9:.3f}"/>' for t in (0, .15, .3, .5, .7, 1)
    )
    parts = [
        f'<defs>{cover_gradient(theme)}<radialGradient id="moonlight">{light}</radialGradient></defs>',
        f'<path d="M12 0H{width - 12}a12 12 0 0 1 12 12V{base + 30:g}H0V12a12 12 0 0 1 12 -12Z" fill="url(#cover)"/>',
        '<defs><filter id="soft" x="-50%" y="-150%" width="200%" height="400%" '
        'color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="14"/></filter></defs>',
        stars,
        f'<circle class="halo" cx="812" cy="78" r="{radius:.0f}" fill="url(#moonlight)"/>',
        f'<g class="moon" data-phase="{phase:.3f}"><title>{grimoire.moon_name(phase)}</title>'
        f"{grimoire.moon(812, 78, 32, phase, lit, theme.text)}</g>",
        f'<path d="{_pines(rng, width, base + 14, 80, 235, 44)}" fill="{PINES[theme.name][0]}"/>',
        f'<path d="{_pines(rng, width, base + 17, 56, 200, 34)}" fill="{PINES[theme.name][1]}"/>',
        f'<ellipse class="mist" cx="{width / 2:g}" cy="{base - 34:g}" rx="420" ry="16" '
        f'fill="{theme.muted}" opacity=".16" filter="url(#soft)"/>',
        f'<path d="{_pines(rng, width, base + 20, 28, 135, 40)}" fill="{PINES[theme.name][2]}"/>',
    ]
    return "".join(parts)


CAT, HUT = .68, 1.25  # drawing scales that keep a cat well below the height of the door


def _coat(theme: Theme) -> tuple[str, str]:
    """Fur, and the thin line of light around it."""
    return ("#05070F", theme.muted) if theme.name == "dark" else (theme.text, theme.text)


def _tail(base: str, tip: str, root: tuple[float, float], joint: tuple[float, float], theme: Theme) -> str:
    """A tail in two parts, so that the tip lags behind the rest."""
    fur, rim = _coat(theme)

    def strokes(path: str) -> str:
        return "".join(
            f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>'
            for colour, width in ((rim, 5.8), (fur, 3.8))
        )

    return (
        f'<g class="tail" style="transform-origin:{root[0]}px {root[1]}px">{strokes(base)}'
        f'<g class="tip" style="transform-origin:{joint[0]}px {joint[1]}px">{strokes(tip)}</g>'
        # The base's fur once more, to hide the seam where the tip begins.
        f'<path d="{base}" fill="none" stroke="{fur}" stroke-width="3.8" stroke-linecap="round"/></g>'
    )


def _eyes(left: float, right: float, y: float, delay: float = 0) -> str:
    return (
        f'<g class="eyes" fill="{NORD13}" style="animation-delay:-{delay}s"><ellipse cx="{left}" cy="{y}" rx="1.9" ry="2.3"/>'
        f'<ellipse cx="{right}" cy="{y}" rx="1.9" ry="2.3"/></g>'
    )


def _sitting_cat(x: float, y: float, theme: Theme) -> str:
    """The lookout: sits upright, turns its head and twitches an ear."""
    fur, rim = _coat(theme)
    coat = f'fill="{fur}" stroke="{rim}" stroke-width="1.1" stroke-linejoin="round"'
    return (
        f'<g class="cat" transform="translate({x:g} {y:g}) scale({CAT})">'
        + _tail("M9 -3C17 -1 23 -3 25 -8", "M25 -8C27 -13 24 -17 28 -21", (9, -3), (25, -8), theme) +
        f'<path d="M-11 0C-13 -13 -9 -20 -6 -25H5C10 -18 13 -10 12 0Z" {coat}/>'
        f'<g class="look" style="transform-origin:0px -24px">'
        f'<path class="ear" d="M2 -34L9 -41L9.6 -31Z" {coat} style="transform-origin:6px -33px"/>'
        f'<path d="M-7 -23C-11 -27 -11 -32 -10 -41L-4 -35H3L9.4 -34C10 -30 9 -26 6 -23C3 -21 -4 -21 -7 -23" {coat}/>'
        f'{_eyes(-4.4, 3.6, -29.5)}</g></g>'
    )


def _stalking_cat(x: float, y: float, theme: Theme) -> str:
    """The hunter: crouches, follows a firefly with its head and wiggles before the jump it never makes."""
    fur, rim = _coat(theme)
    coat = f'fill="{fur}" stroke="{rim}" stroke-width="1.1" stroke-linejoin="round"'
    glow = NORD13 if theme.name == "dark" else theme.accent
    return (
        f'<g class="cat" transform="translate({x:g} {y:g}) scale({CAT})">'
        f'<g class="wiggle" style="transform-origin:14px 0px">'
        + _tail("M-20 -7C-27 -5 -31 -8 -32 -14", "M-32 -14C-33 -20 -29 -22 -31 -27", (-20, -7), (-32, -14), theme) +
        f'<path d="M-20 0C-27 -7 -23 -20 -12 -20C-3 -20 1 -14 9 -14L20 -4C25 -3 25 0 21 0Z" {coat}/>'
        f'<path d="M-9 0C-4 -3 -5 -10 -11 -11" fill="none" stroke="{rim}" stroke-width=".8" opacity=".6"/></g>'
        f'<g class="follow" style="transform-origin:10px -13px">'
        f'<path class="ear" d="M7 -23L7 -31L14 -25Z" {coat} style="transform-origin:10px -24px;animation-delay:-3s"/>'
        f'<path d="M7 -11C3 -15 4 -21 7 -24L13 -25H16L22 -30C24 -23 25 -17 22 -13C19 -9 11 -8 7 -11Z" {coat}/>'
        f'{_eyes(11.5, 18.5, -18, 2.1)}</g>'
        f'<circle class="lure" cx="43" cy="-15" r="2.8" fill="{glow}"/></g>'
    )


def _hut(x: float, y: float, theme: Theme) -> str:
    """A crooked hut under a roof like a witch's hat, with a fire burning inside."""
    dark = theme.name == "dark"
    roof, rim = _coat(theme)
    roof = "#120C2A" if dark else roof
    wall, timber = ("#3A2D63", "#17102F") if dark else ("#BBA9B8", "#4A3A5C")
    line = f'stroke="{rim}" stroke-width=".8" stroke-linejoin="round"'
    # Soft puffs of uneven size, close enough to read as one plume but far enough apart to billow.
    smoke = '<g class="plume" style="transform-origin:29px -96px">' + "".join(
        f'<circle class="smoke" cx="29" cy="-99" r="{radius}" fill="url(#puff)" opacity=".12" '
        f'style="animation-delay:-{delay}s"/>'
        for radius, delay in ((7, 0), (9.5, 1.2), (6, 2.1), (8.5, 3.5), (10, 4.6), (6.5, 5.6), (9, 6.9), (7.5, 8))
    ) + "</g>"
    shingles = (
        "M-35 -43Q-29 -38 -23 -42Q-16 -37 -9 -41Q-2 -36 6 -41Q13 -37 20 -42Q27 -38 34 -43"
        "M-24 -56Q-19 -51 -13 -55Q-7 -50 0 -55Q7 -50 13 -55Q18 -51 22 -55"
        "M-16 -71Q-12 -66 -6 -70Q0 -65 6 -70Q9 -67 12 -71"
    )
    return (
        '<defs><radialGradient id="hearth">'
        f'<stop offset="0" stop-color="{NORD13}" stop-opacity="{.5 if dark else .7}"/>'
        f'<stop offset="1" stop-color="{NORD13}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="puff"><stop offset="0" stop-color="{theme.accent}" stop-opacity=".75"/>'
        f'<stop offset=".5" stop-color="{theme.accent}" stop-opacity=".4"/>'
        f'<stop offset="1" stop-color="{theme.accent}" stop-opacity="0"/></radialGradient></defs>'
        f'<g class="hut" transform="translate({x:g} {y:g}) scale({HUT})">{smoke}'
        f'<path d="M23 -52L24 -91L22 -92V-96H36V-92L34 -91L35 -44Z" fill="{wall}" {line}/>'
        f'<path d="M-33 1C-34 -14 -36 -26 -39 -40H35C34 -26 32 -12 32 1Z" fill="{wall}" {line}/>'
        f'<path d="M-31 1L-34.5 -36M28 1L30.5 -36M-28 -8H-8" fill="none" '
        f'stroke="{timber}" stroke-width="2"/>'
        # The roof, with its tip bent over by the wind.
        f'<path d="M-53 -33C-36 -40 -23 -60 -15 -86C-11 -100 0 -110 14 -106C7 -103 5 -96 8 -86'
        f'C14 -61 30 -43 51 -35C44 -31 38 -34 32 -32C24 -30 17 -34 8 -32C-1 -30 -8 -34 -17 -31C-26 -29 -33 -33 -40 -31C-45 -30 -49 -31 -53 -33Z" '
        f'fill="{roof}" {line}/>'
        f'<path d="{shingles}" fill="none" stroke="{rim if dark else theme.muted}" stroke-width=".8" opacity=".45"/>'
        f'<g class="hearth"><circle cx="-18" cy="-19" r="26" fill="url(#hearth)"/>'
        f'<circle cx="-2" cy="-82" r="11" fill="url(#hearth)"/></g>'
        f'<path d="M-25 -11V-20C-25 -28 -11 -28 -11 -20V-11Z" fill="{NORD13}" stroke="{timber}" stroke-width="1.6"/>'
        f'<path d="M-18 -26V-11M-25 -18H-11" stroke="{timber}" stroke-width="1.2"/>'
        f'<circle cx="-2" cy="-82" r="3.6" fill="{NORD13}" stroke="{timber}" stroke-width="1.2"/>'
        f'<path d="M-2 -85.6V-78.4M-5.6 -82H1.6" stroke="{timber}" stroke-width=".9"/>'
        f'<path d="M0 1V-18C0 -30 19 -30 19 -18V1Z" fill="{timber}" {line}/>'
        f'<path d="M6 1V-25M12.6 1V-25" stroke="{wall}" stroke-width=".7" opacity=".7"/>'
        f'<circle cx="15.6" cy="-11" r="1.3" fill="{NORD13}"/></g>'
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
        + _sitting_cat(centre - 60, round(ground(centre - 60, width, base) + 2, 1), theme)
        + _stalking_cat(centre + 78, round(ground(centre + 78, width, base) + 2, 1), theme)
        + grass(width, base, theme) + fireflies
    )
