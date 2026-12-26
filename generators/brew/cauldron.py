"""The hearth above the ingredient shelves: a cauldron bubbling in the colours of what is in the pot.

It is a room in the same house as the library, so it borrows the wall, the boards and the candle
from there and the cat from the forest. Iron, stone and fire keep their colours, like the books do;
only the room around them is light or dark.
"""

from __future__ import annotations

import math
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import brew  # noqa: E402
import grimoire  # noqa: E402
from banner import accent  # noqa: E402
from library import library  # noqa: E402
from nord import ASSETS, DARK, NORD11, NORD12, NORD13, Theme  # noqa: E402

forest_floor = library.forest_floor
OUT_STEM = ASSETS / "brew" / "cauldron"

ROOM, CREAM = library.ROOM, library.CREAM
FLOOR = 432         # top of the board that everything stands on
HEIGHT = FLOOR + 16
MANTEL = 82         # top of the board over the fire, below the title
POT_X, RIM_Y = 450, 276
INK, RUBRIC = "#5A2B52", "#A32B66"  # the two inks of the spell book
IRON = ("#0E0819", "#46345F", "#1A1029")   # shadow, light and turned-away side of the pot

CSS = (
    grimoire.RING_CSS + forest_floor.CSS
    + "@keyframes flicker{0%,100%{transform:scale(1) rotate(-2deg)}30%{transform:scale(.93,1.08) rotate(2deg)}"
    "65%{transform:scale(1.04,.9) rotate(-1deg)}}.flicker{animation:flicker 1.7s ease-in-out infinite}"
    "@keyframes firelight{0%,100%{opacity:1}40%{opacity:.82}70%{opacity:.94}}.firelight{animation:firelight 3.1s ease-in-out infinite}"
    "@keyframes bubble{0%{transform:scale(.2);opacity:0}15%{opacity:1}80%{opacity:.9}"
    "100%{transform:translate(var(--x),-120px) scale(1.25);opacity:0}}"
    ".bubble{animation:bubble 5.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes simmer{0%,100%{transform:scale(1)}50%{transform:scale(.55)}}"
    ".simmer{animation:simmer 2.3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes vapour{0%{transform:translateY(6px) scale(.4);opacity:0}25%{opacity:.8}"
    "100%{transform:translate(var(--x),-110px) scale(1.5);opacity:0}}"
    ".vapour{animation:vapour 8s linear infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes sing{0%{transform:translate(0,8px);opacity:0}20%,60%{opacity:1}100%{transform:translate(42px,-74px) rotate(14deg);opacity:0}}"
    ".note{animation:sing 7.5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    "@keyframes dangle{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}.dangle{animation:dangle 6s ease-in-out infinite}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def slot_colours(keys: list[str], empty: str) -> str:
    """CSS variables --c0 (oldest) to --c6; an underfilled pot repeats what it has."""
    # The pot hangs in the dark of the fireplace in both themes, so its colours are always the bright ones.
    colours = [accent(k, DARK) for k in keys] or [empty]
    return ";".join(f"--c{i}:{colours[i % len(colours)]}" for i in range(brew.POT_SIZE))


def slot_stops() -> str:
    return "".join(
        f'<stop offset="{i / (brew.POT_SIZE - 1):.3f}" style="stop-color:var(--c{i})"/>' for i in range(brew.POT_SIZE)
    )


def fireplace(theme: Theme) -> str:
    """A stone arch with a wooden mantel, and the dark inside it lit by the fire."""
    dark = theme.name == "dark"
    fills = ("#3A2B57", "#33254E", "#423161") if dark else ("#BCADC8", "#B0A0BE", "#C8BBD2")
    joint = "#1D1233" if dark else "#8E7A9E"
    inner, outer, spring = 148, 190, 262
    stones = []

    def stone(path: str) -> None:
        stones.append(f'<path d="{path}" fill="{fills[len(stones) * 5 % 7 % 3]}"/>')

    count = 13
    for index in range(count):  # the arch, one wedge after the other; the keystone sticks out
        low, high = (math.pi * (1 + step / count) for step in (index, index + 1))
        far = outer + (7 if index == count // 2 else 0)
        corners = [(r * math.cos(a), r * .82 * math.sin(a)) for r, a in ((inner, low), (far, low), (far, high), (inner, high))]
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = ((POT_X + x, spring + y) for x, y in corners)
        stone(f"M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}A{far} {far * .82:.1f} 0 0 1 {cx:.1f} {cy:.1f}L{dx:.1f} {dy:.1f}"
              f"A{inner} {inner * .82:.1f} 0 0 0 {ax:.1f} {ay:.1f}Z")
    for side in (-1, 1):
        y = spring
        for index, tall in enumerate((36, 30, 40, 31, 33)):
            wide = outer + (6 if index % 2 else 0)
            left = POT_X + (inner if side > 0 else -wide)
            stone(f"M{left} {y}h{wide - inner}v{tall}h{inner - wide}Z")
            y += tall
    opening = f"M{POT_X - inner} {FLOOR}V{spring}A{inner} {inner * .82:.1f} 0 0 1 {POT_X + inner} {spring}V{FLOOR}Z"
    wood, edge, shade = library.WOOD[theme.name]
    return (
        f'<g stroke="{joint}" stroke-width="2.2" stroke-linejoin="round">{"".join(stones)}</g>'
        f'<clipPath id="opening"><path d="{opening}"/></clipPath>'
        f'<radialGradient id="soot" gradientUnits="userSpaceOnUse" cx="{POT_X}" cy="{FLOOR - 8}" r="230">'
        '<stop stop-color="#7A3524"/><stop offset=".35" stop-color="#46203A"/><stop offset=".8" stop-color="#1A0F2B"/>'
        '<stop offset="1" stop-color="#110A20"/></radialGradient>'
        f'<path d="{opening}" fill="#110A20"/><path class="firelight" d="{opening}" fill="url(#soot)"/>'
        f'<path d="{opening}" fill="none" stroke="#0B0616" stroke-width="3"/>'
        # the mantel
        f'<path d="M{POT_X - 206} {MANTEL + 12}h412l-9 12h-394Z" fill="{shade}"/><path d="M{POT_X - 212} {MANTEL}h424v12h-424Z" fill="{wood}"/>'
        f'<path d="M{POT_X - 212} {MANTEL}h424v2.5h-424Z" fill="{edge}"/>'
    )


def fire() -> str:
    """Logs, embers, and flames of three colours that lick the bottom of the pot."""
    logs = "".join(
        f'<g transform="translate({POT_X + x} {FLOOR - y}) rotate({turn})"><rect x="-46" y="-8" width="92" height="16" rx="8" '
        f'fill="{fill}" stroke="#1A0D14" stroke-width="1.2"/><ellipse cx="{end}" rx="5" ry="7.5" fill="#A8714F" stroke="#1A0D14"/>'
        f'<ellipse cx="{end}" rx="2.4" ry="3.8" fill="none" stroke="#5E3529"/>'
        '<path d="M-28 -3h22M-8 3h30M8 -3h16" stroke="#1A0D14" stroke-width="1" opacity=".6"/></g>'
        for x, y, turn, fill, end in ((-24, 9, -4, "#5A3430", -41), (28, 9, 5, "#4E2C2C", 41), (2, 20, -7, "#653B33", 41))
    )

    def flames(shapes: tuple, colour: str, delay: float) -> str:
        return "".join(
            f'<path class="flicker" style="transform-origin:{POT_X + x}px {FLOOR - 12}px;animation-delay:-{delay + i * .37:.2f}s" '
            f'd="M{POT_X + x} {FLOOR - 12 - h}c{w * .2:.1f} {h * .3:.1f} {w} {h * .42:.1f} {w * .8:.1f} {h * .74:.1f}'
            f"c{-w * .1:.1f} {h * .2:.1f} {-w * .5:.1f} {h * .26:.1f} {-w * .8:.1f} {h * .26:.1f}"
            f"s{-w * .8:.1f} {-h * .08:.1f} {-w * .8:.1f} {-h * .3:.1f}"
            f'c0 {-h * .28:.1f} {w * .7:.1f} {-h * .36:.1f} {w * .8:.1f} {-h * .7:.1f}Z" fill="{colour}"/>'
            for i, (x, h, w) in enumerate(shapes)
        )

    return (
        flames(((-58, 40, 15), (-34, 56, 18), (-8, 50, 18), (18, 58, 19), (42, 48, 17), (62, 34, 13)), NORD11, 0)
        + flames(((-46, 36, 12), (-20, 46, 14), (6, 40, 13), (30, 46, 14), (52, 30, 11)), NORD12, .5)
        + flames(((-34, 26, 9), (-8, 30, 10), (18, 32, 10), (40, 24, 8)), NORD13, .9)
        + logs
        + f'<g fill="{NORD13}">' + "".join(
            f'<circle class="simmer" style="animation-delay:-{i * .6:.1f}s" cx="{POT_X + x}" cy="{FLOOR - y}" r="{r}"/>'
            for i, (x, y, r) in enumerate(((-70, 4, 2), (-52, 3, 1.5), (-2, 5, 2), (60, 4, 1.6), (76, 3, 2.1)))
        ) + "</g>"
    )


def pot(glow: str) -> str:
    """The iron pot on its three legs, with the rim on y = 0."""
    body = "M-92 2C-132 66 -84 116 0 116S132 66 92 2Z"
    rivets = "".join(f'<circle cx="{x}" cy="{20 + 9 * (1 - (x / 100) ** 2):.1f}" r="2.1"/>' for x in range(-84, 85, 24))
    corners = "L".join(f"{27 * math.sin(a):.1f} {-27 * math.cos(a):.1f}" for a in (0, math.tau / 3, 2 * math.tau / 3))
    surface = "".join(
        f'<ellipse class="simmer" cx="{x}" cy="{y}" rx="{r}" ry="{r * .45:.1f}" style="fill:var(--c{slot});animation-delay:-{slot * .4:.1f}s" '
        f'stroke="{CREAM}" stroke-width=".9" stroke-opacity=".7"/>'
        for x, y, r, slot in ((-62, 1, 6, 4), (-38, -4, 8, 6), (-14, 4, 6, 0), (10, -3, 9, 5), (36, 3, 7, 1), (60, -2, 6, 3))
    )
    drips = "".join(
        f'<path d="M{x - w} 9q1 {h * .5:g} 1 {h}a{w - 1} {w - 1} 0 0 0 {2 * w - 2} 0q0 {-h * .5:g} 1 {-h}Z" style="fill:var(--c{slot})"/>'
        for x, w, h, slot in ((-58, 5, 17, 1), (-45, 4, 8, 1), (49, 5, 13, 5), (62, 4, 22, 5))
    )
    return (
        f'<linearGradient id="iron"><stop stop-color="{IRON[0]}"/><stop offset=".3" stop-color="{IRON[1]}"/>'
        f'<stop offset="1" stop-color="{IRON[2]}"/></linearGradient>'
        '<radialGradient id="underlight" gradientUnits="userSpaceOnUse" cx="0" cy="138" r="96">'
        f'<stop stop-color="{NORD12}" stop-opacity=".95"/><stop offset="1" stop-color="{NORD12}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="liquid">{slot_stops()}</linearGradient>'
        '<path d="M-66 96l-12 58M66 96l12 58" stroke="#0E0819" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M-69 97l-12 56M63 97l12 56" stroke="#5B4676" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M-101 24a17 17 0 1 0 -8 32M101 24a17 17 0 1 1 8 32" fill="none" stroke="#0E0819" stroke-width="8"/>'
        f'<path d="M-102 23a18 18 0 1 0 -8 33M102 23a18 18 0 1 1 8 33" fill="none" stroke="{CREAM}" stroke-width="1.2" opacity=".6"/>'
        f'<path d="{body}" fill="url(#iron)"/><path class="firelight" d="{body}" fill="url(#underlight)"/>'
        f'<path d="{body}" fill="none" stroke="{CREAM}" stroke-width="1.4" opacity=".75"/>'
        f'<g fill="none" stroke="{CREAM}" stroke-width="1" opacity=".5"><path d="M-104 24Q0 52 104 24M-110 34Q0 62 110 34"/></g>'
        f'<g fill="{CREAM}" opacity=".55" transform="translate(0 11)">{rivets}</g>'
        # the family emblem, as on the first book of the library
        f'<g transform="translate(0 74) scale(.76)">{grimoire.ring(42, CREAM, glow)}<g fill="none" stroke="{CREAM}" stroke-width="1.8" '
        f'stroke-linejoin="round"><path d="M{corners}Z"/><circle r="10"/></g><circle class="simmer" r="4.4" fill="{glow}"/></g>'
        f'<ellipse rx="102" ry="16" fill="{IRON[0]}" stroke="{CREAM}" stroke-width="1.4"/>'
        f'<path d="M-100 3A102 16 0 0 0 100 3" fill="none" stroke="#6B5488" stroke-width="3"/>'
        '<ellipse cy="1" rx="90" ry="11" fill="url(#liquid)"/>'
        f'<path d="M-78 -2Q-40 -9 0 -9" fill="none" stroke="{CREAM}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>'
        f"{surface}{drips}"
    )


def steam(glow: str) -> str:
    """Vapour in the colour of the newest ingredient, and one bubble for each of the seven."""
    puffs = "".join(
        f'<circle class="vapour" cx="{x}" cy="-8" r="{r}" fill="url(#vapour)" opacity=".3" style="--x:{drift}px;animation-delay:-{i}s"/>'
        for i, (x, r, drift) in enumerate((
            (-50, 32, 14), (22, 36, -10), (-14, 34, 20), (56, 30, -26), (-34, 36, -8), (38, 32, 12), (4, 38, -16), (-60, 28, 30),
        ))
    )
    bubbles = "".join(
        f'<g class="bubble" style="--x:{drift}px;animation-delay:-{i * .8:.1f}s"><circle cx="{(i * 3 % 7 - 3) * 24}" cy="-6" r="{r}" '
        f'style="fill:var(--c{i})" fill-opacity=".85" stroke="{CREAM}" stroke-width=".9" stroke-opacity=".7"/>'
        f'<circle cx="{(i * 3 % 7 - 3) * 24 - r * .35:.1f}" cy="{-6 - r * .35:.1f}" r="{r * .22:.1f}" fill="{CREAM}"/></g>'
        for i, (r, drift) in enumerate(((7, 12), (9, -8), (6, 10), (8, -14), (10, 8), (6.5, -10), (8.5, -4)))
    )
    return (
        f'<radialGradient id="vapour"><stop stop-color="{glow}" stop-opacity=".55"/><stop offset=".5" stop-color="{glow}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>{puffs}{bubbles}'
    )


def page_note(side: int, stave: int, t: float, step: int, fill: str) -> str:
    """A small note on a page of the spell book, `step` half-gaps above the lowest line of its curved stave."""
    x = side * (10 + 48 * t + 4 * t * t)  # the same curve as the stave lines, so the head sits on a line or in a gap
    y = stave + 12 - 16 * t + 15 * t * t - 3 * step
    return (
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="2.9" ry="2.2" transform="rotate(-20 {x:.1f} {y:.1f})" fill="{fill}"/>'
        f'<path d="M{x + 2.5:.1f} {y - .5:.1f}v-9" stroke="{fill}" stroke-width="1"/>'
    )


def spell_book(x: float, glow: str, theme: Theme) -> str:
    """A song that is also a spell: an open book on a lectern, with its notes drifting off to the pot."""
    wood, edge, shade = library.WOOD[theme.name]
    line = theme.text
    staves = "".join(
        f'<path d="M{side * 10} {y}Q{side * 34} {y - 8} {side * 62} {y - 1}"/>' for side in (-1, 1) for y in (-40, -34, -28, -18, -12, -6)
    )
    written = "".join(
        page_note(side, stave, t, step, fill)
        for side, stave, t, step, fill in (
            (-1, -40, .9, 2, INK), (-1, -40, .66, 1, INK), (-1, -40, .42, 3, RUBRIC), (-1, -40, .18, 2, INK),
            (-1, -18, .84, 3, INK), (-1, -18, .56, 2, RUBRIC), (-1, -18, .28, 1, INK),
            (1, -40, .18, 1, INK), (1, -40, .42, 2, INK), (1, -40, .66, 3, RUBRIC), (1, -40, .9, 2, INK),
            (1, -18, .24, 2, RUBRIC), (1, -18, .54, 3, INK), (1, -18, .84, 1, INK),
        )
    )
    # Each rising note is drawn around the middle of its (first) head.
    head = '<ellipse cx="{}" cy="{}" rx="5" ry="3.7" transform="rotate(-22 {} {})"/>'
    stem = '<path d="M{} {}V{}" fill="none" stroke="{}" stroke-width="1.7" stroke-linecap="round"/>'
    quaver = head.format(0, 0, 0, 0) + stem.format(4.3, -1, -23, glow) + '<path d="M3.5 -24C5 -17 13 -16 9.5 -6C10 -12 7 -14 3.5 -15Z"/>'
    pair = (
        head.format(0, 0, 0, 0) + head.format(16, -3, 16, -3) + stem.format(4.3, -1, -21, glow) + stem.format(20.3, -4, -24, glow)
        + '<path d="M3.45 -23L21.15 -26.3V-21L3.45 -17.7Z"/>'
    )
    notes = "".join(
        f'<g transform="translate({nx} {ny})"><g class="note" fill="{glow}" style="animation-delay:-{i * 1.9:.1f}s">{shape}</g></g>'
        for i, (nx, ny, shape) in enumerate(((-34, -76, quaver), (4, -86, pair), (30, -72, quaver), (-12, -68, pair)))
    )
    return (
        f'<g transform="translate({x} {FLOOR})">'
        f'<g stroke="{line}" stroke-width="1" stroke-linejoin="round" stroke-opacity=".7">'
        f'<path d="M-40 0Q-38 -13 -9 -17H9Q38 -13 40 0Z" fill="{wood}"/>'
        f'<path d="M-8 -16Q-14 -44 -6 -62Q-13 -84 -8 -112H8Q13 -84 6 -62Q14 -44 8 -16Z" fill="{wood}"/>'
        f'<ellipse cy="-62" rx="10" ry="6" fill="{edge}"/><path d="M-62 -112H62L54 -101H-54Z" fill="{shade}"/>'
        f'<path d="M-70 -121H70V-111H-70Z" fill="{wood}"/></g>'
        f'<g transform="translate(0 -122)"><path d="M-72 0V-50Q-34 -64 0 -48Q34 -64 72 -50V0Q34 -9 0 3Q-34 -9 -72 0Z" fill="#541A38" '
        f'stroke="{line}" stroke-width="1" stroke-opacity=".7"/>'
        f'<path d="M-67 -4V-53Q-32 -66 0 -50Q32 -66 67 -53V-4Q32 -14 0 0Q-32 -14 -67 -4Z" fill="{CREAM}"/>'
        '<path d="M0 -50V0Q-7 -5 -14 -6V-54Q-7 -53 0 -50ZM0 -50V0Q7 -5 14 -6V-54Q7 -53 0 -50Z" fill="#B9A67E" opacity=".45"/>'
        f'<g fill="none" stroke="#8F7E62" stroke-width=".9">{staves}</g>{written}'
        f'<path d="M4 -4V16l4 -5l4 5V-5Z" fill="{glow}"/>{notes}</g></g>'
    )


def herbs(theme: Theme) -> str:
    """Bunches drying on a rail, hung by their stems."""
    wood, edge, _ = library.WOOD[theme.name]
    dark = theme.name == "dark"
    string = theme.muted
    bunches = []
    # x, length, stems, colour of the leaves, colour of the flowers
    for index, (x, long, leaf, flower) in enumerate((
        (706, 66, "#7F9F6B" if dark else "#5B7A45", "#B48EAD" if dark else "#7E4F86"),
        (754, 80, "#6D9E65" if dark else "#4C7040", None),
        (802, 62, "#8A9468" if dark else "#6F7440", "#EBCB8B" if dark else "#B5792A"),
        (846, 72, "#6F9A8C" if dark else "#477468", "#BF616A" if dark else "#A33C4E"),
    )):
        stems, leaves, blooms = [], [], []
        for step in range(-3, 4):
            reach = long * (1 - abs(step) * .05)
            ex = step * 6.6
            stems.append(f"M0 22Q{step * 1.2:.1f} 40 {ex:.1f} {22 + reach:.1f}")
            for part in range(5):
                t = .34 + part * .15
                lx, ly = ex * t ** 1.5, 22 + reach * t
                for side in (-1, 1):
                    leaves.append(f"M{lx:.1f} {ly:.1f}q{side * 6:.1f} 0 {side * 7:.1f} 9q{-side * 6:.1f} -1 {-side * 7:.1f} -9Z")
            blooms.append(f'<circle cx="{ex:.1f}" cy="{22 + reach:.1f}" r="3.2"/><circle cx="{ex + 1.8:.1f}" cy="{16 + reach:.1f}" r="2.3"/>')
        bunches.append(
            f'<g class="dangle" style="transform-origin:{x}px 36px;animation-delay:-{index * 1.7:.1f}s"><g transform="translate({x} 36)">'
            f'<path d="M0 0V20" stroke="{string}" stroke-width="1.2"/><path d="{"".join(stems)}" fill="none" stroke="{leaf}" stroke-width="1.3"/>'
            f'<path d="{"".join(leaves)}" fill="{leaf}"/>' + (f'<g fill="{flower}">{"".join(blooms)}</g>' if flower else "")
            + f'<path d="M-4 20h8M-4.5 24h9" stroke="{CREAM if dark else theme.text}" stroke-width="1.8" stroke-linecap="round"/></g></g>'
        )
    return (
        f'<path d="M680 30H872V37H680Z" fill="{wood}"/><path d="M680 30H872v2H680Z" fill="{edge}"/>'
        f'<path d="M694 0V30M858 0V30" stroke="{edge}" stroke-width="2.4"/>{"".join(bunches)}'
    )


def scene(keys: list[str], theme: Theme) -> str:
    """Everything on and above the first board, without the wall behind it."""
    glow = accent(keys[-1], theme) if keys else theme.muted
    bright = accent(keys[-1], DARK) if keys else DARK.muted  # inside the fireplace it is always night
    return (
        fireplace(theme) + library.candle(336, MANTEL, glow) + library.candle(630, MANTEL, glow)
        # firelight that spills out over the floor
        + f'<radialGradient id="spill"><stop stop-color="{NORD12}" stop-opacity=".42"/><stop offset="1" stop-color="{NORD12}" stop-opacity="0"/>'
        f'</radialGradient><ellipse class="firelight" cx="{POT_X}" cy="{FLOOR}" rx="330" ry="86" fill="url(#spill)"/>'
        + f'<g clip-path="url(#opening)">{fire()}<g transform="translate({POT_X} {RIM_Y})">{pot(bright)}{steam(bright)}</g></g>'
        + spell_book(136, glow, theme) + herbs(theme)
        + f'<g transform="translate(762 {FLOOR + 1}) scale(-2.7 2.7)">{forest_floor._stalking_cat(0, 0, replace(theme, accent=glow))}</g>'
    )


def render(state: dict, theme: Theme) -> str:
    import jars  # the shelves below, which know how tall the room is

    keys = brew.pot(state)
    glow = accent(keys[-1], theme) if keys else theme.muted
    title = f"The Witch Cauldron, now brewing: {brew.potion_name(keys)}"
    body = (
        f'<g style="{slot_colours(keys, DARK.muted)}">'
        + library.wallpaper(jars.ROOM_HEIGHT, theme, library.star_grid(FLOOR - 4)) + library.board(FLOOR, theme)
        + scene(keys, theme) + "</g>"
        + grimoire.heading(library.MARGIN, 42, "The Witch ", theme.text, 24, second="Cauldron", second_fill=glow)
    )
    return library.svg(
        ROOM, HEIGHT, title, grimoire.font_css("display") + CSS, body, fit=library.FILL,
        shown=(library.PAGE, round(HEIGHT / library.UNIT)),
    )
