"""The curios on the bookshelf: what stands on a board while there is room beside the books.

The workflow has a workshop, the books that stand on their own have a music corner. Every curio stands
on 0,0. When a new book needs the room, the last ones in WORKSHOP and MUSIC go first.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass

from nord import Theme

CREAM = "#EFE3C6"  # as in library/library.py, which imports this file
HEAD = -324  # the underside of the board above: a storey without the thickness of the board
BRASS, BRASS_D = "#D8A65A", "#8C6231"
WOOD, WOOD_D = "#7E5A3C", "#543824"
CSS = (
    "@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:.9}80%{opacity:.7}100%{transform:translateY(-34px);opacity:0}}"
    "@keyframes drip{0%,20%{transform:translateY(0) scale(.3);opacity:0}35%{transform:none;opacity:1}60%{transform:translateY(33px);opacity:1}64%,100%{transform:translateY(33px);opacity:0}}"
    "@keyframes sand{0%{transform:scaleY(1)}92%,100%{transform:scaleY(.12)}}@keyframes heap{0%{transform:scaleY(.15)}92%,100%{transform:scaleY(1)}}"
    "@keyframes note{0%{transform:translate(0,12px) scale(.5);opacity:0}18%{opacity:1}75%{opacity:.9}100%{transform:translate(20px,-46px) rotate(14deg);opacity:0}}"
    "@keyframes look{0%,38%,100%{transform:none}44%,60%{transform:translateX(-5px)}68%,86%{transform:translateX(5px)}}"
    "@keyframes conduct{0%,100%{transform:rotate(-16deg)}50%{transform:rotate(20deg)}}"
    "@keyframes glim{0%,100%{opacity:1}50%{opacity:.45}}"
    ".rise{animation:rise 3.6s ease-in infinite}.drip{animation:drip 3s ease-in infinite;transform-box:fill-box;transform-origin:center top}"
    ".sand{animation:sand 24s linear infinite}.heap{animation:heap 24s linear infinite}.note{animation:note 6s ease-out infinite}"
    ".look{animation:look 11s ease-in-out infinite}.conduct{animation:conduct 1.5s ease-in-out infinite}.glim{animation:glim 4s ease-in-out infinite}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def ink(theme: Theme) -> str:
    return CREAM if theme.name == "dark" else "#4A3A5C"


def glass(theme: Theme) -> str:
    return "#1B1640" if theme.name == "dark" else "#F7F2FA"


def still(theme: Theme, glow: str) -> str:
    """A flask over a flame; what boils over drips, very slowly, into a bottle."""
    line = ink(theme)
    bub = "".join(
        f'<circle class="rise" style="animation-delay:-{d}s" cx="{x}" cy="{y}" r="{r}"/>'
        for x, y, r, d in ((-66, -74, 3.4, 0), (-50, -70, 2.4, 1.1), (-58, -78, 2, 2.1), (-78, -72, 2.2, 2.9), (-42, -76, 2.8, 1.8))
    )
    return (
        f'<radialGradient id="warm"><stop stop-color="{glow}" stop-opacity=".42"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
        f'<circle cx="-60" cy="-86" r="92" fill="url(#warm)"/>'
        # burner and tripod
        f'<path d="M-76 0L-73 -13H-47L-44 0Z" fill="{BRASS}"/><path d="M-73 -13h26v4h-27Z" fill="{BRASS_D}"/>'
        f'<g class="flicker" style="transform-origin:-60px -14px"><path d="M-60 -43q15 16 0 29q-15 -11 0 -29Z" fill="{glow}"/><path d="M-60 -31q7 9 0 16q-7 -6 0 -16Z" fill="{CREAM}"/></g>'
        f'<path d="M-97 -47H-23M-91 -47L-101 0M-29 -47L-19 0" fill="none" stroke="{BRASS}" stroke-width="4" stroke-linecap="round"/>'
        # flask
        f'<clipPath id="belly"><circle cx="-60" cy="-84" r="34"/></clipPath><circle cx="-60" cy="-84" r="35" fill="{glass(theme)}" fill-opacity=".75"/>'
        f'<g clip-path="url(#belly)"><path d="M-100 -88q10 -5 20 0t20 0t20 0t20 0V-40H-100Z" fill="{glow}" opacity=".85"/><g fill="none" stroke="{CREAM}" stroke-width="1.4">{bub}</g></g>'
        f'<path d="M-69 -118V-156Q-69 -178 -47 -178Q-32 -178 -18 -166L46 -106Q52 -100 52 -92V-84H43V-90Q43 -96 38 -100L-23 -157Q-34 -166 -43 -166Q-51 -165 -51 -154V-118" fill="{glass(theme)}" fill-opacity=".75" stroke="{line}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<circle cx="-60" cy="-84" r="35" fill="none" stroke="{line}" stroke-width="2.4"/><path d="M-85 -91A26 26 0 0 1 -72 -107" fill="none" stroke="{line}" stroke-width="2.6" stroke-linecap="round" opacity=".7"/>'
        f'<path d="M-74 -124h28v8h-28Z" fill="{BRASS}"/><path d="M-3 -152l9 -9 7 7 -9 9Z" fill="{BRASS}" transform="translate(2 8)"/>'
        # stand, drop, bottle
        f'<path d="M78 0V-112M78 -100H52" stroke="{BRASS_D}" stroke-width="4" stroke-linecap="round"/><path d="M62 0h32v-5h-32Z" fill="{BRASS_D}"/>'
        f'<path class="drip" d="M47.5 -82q5 8 0 11q-5 -3 0 -11Z" fill="{glow}"/>'
        f'<path d="M42 -48V-37Q24 -32 24 -16V-5Q24 0 30 0H65Q71 0 71 -5V-16Q71 -32 53 -37V-48Z" fill="{glass(theme)}" fill-opacity=".75"/><path d="M25.5 -17q11 -4 22 0t22 0V-5Q70 -1.2 65 -1.2H30Q25.5 -1.2 25.5 -5Z" fill="{glow}" opacity=".85"/>'
        f'<path d="M42 -48V-37Q24 -32 24 -16V-5Q24 0 30 0H65Q71 0 71 -5V-16Q71 -32 53 -37V-48M39 -48H56" fill="none" stroke="{line}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'
    )


def hourglass(theme: Theme, glow: str) -> str:
    line = ink(theme)
    return (
        f'<path d="M-17 -76H17Q17 -54 3 -42Q17 -30 17 -8H-17Q-17 -30 -3 -42Q-17 -54 -17 -76Z" fill="{glass(theme)}" fill-opacity=".75" stroke="{line}" stroke-width="2"/>'
        f'<g fill="{glow}"><path class="sand" style="transform-origin:0 -43px" d="M-13.5 -64H13.5Q11 -52 0 -43Q-11 -52 -13.5 -64Z"/><path class="heap" style="transform-origin:0 -9px" d="M-15 -9Q-9 -25 0 -28Q9 -25 15 -9Z"/><path d="M-.8 -44h1.6v34h-1.6Z"/></g>'
        f'<path d="M-24 -84h48v8h-48ZM-24 -8h48v8h-48Z" fill="{BRASS}"/><path d="M-24 -78h48v2h-48ZM-24 -2h48v2h-48Z" fill="{BRASS_D}"/><path d="M-21 -76V-8M21 -76V-8" stroke="{BRASS_D}" stroke-width="3.4"/>'
    )


def pile(books: tuple[tuple, ...]) -> tuple[str, float]:
    y, out = 0, ""
    for x, w, h, dark, light, acc in books:
        y -= h
        out += (
            f'<path d="M{x} {y}h{w}v{h}h{-w}Z" fill="{light}"/><path d="M{x} {y + h - 5}h{w}v5h{-w}Z" fill="{dark}"/><path d="M{x + 9} {y}v{h}M{x + 15} {y}v{h}M{x + w - 15} {y}v{h}" stroke="{acc}" stroke-width="2"/>'
            f'<path d="M{x + w / 2 - 16} {y + h / 2}h32" stroke="{acc}" stroke-width="2.2" stroke-linecap="round" opacity=".8"/>'
        )
    return out, y


def owl(theme: Theme, glow: str) -> str:
    """An owl on a pile of books, keeping watch."""
    stack, y = pile(
        (
            (-46, 92, 19, "#17050B", "#5A1629", "#2BB3A4"),
            (-40, 84, 16, "#080F1A", "#24416A", "#9CC8FF"),
            (-44, 80, 18, "#12040E", "#4A1640", "#8DB6F5"),
        )
    )
    b, d, p = ("#8D7A9F", "#5E4E75", "#CDBED6")
    chest = "".join(
        f'<path d="M{x} {yy}q4.5 6 9 0" />' for yy, xs in ((-34, (-14, -4.5, 5)), (-26, (-18.5, -9, 0.5, 10)), (-18, (-14, -4.5, 5))) for x in xs
    )
    eyes = "".join(
        f'<circle cx="{x}" cy="-58" r="12.5" fill="{p}"/><circle cx="{x}" cy="-58" r="8.5" fill="{glow}"/><g class="blink"><circle cx="{x}" cy="-58" r="8.5" fill="#F3CF85"/><circle cx="{x}" cy="-58" r="4.7" fill="#120B22"/><circle cx="{x + 1.8}" cy="-60" r="1.5" fill="{CREAM}"/></g>'
        for x in (-11, 11)
    )
    return stack + (
        f'<g transform="translate(-3 {y})">'
        f'<path d="M0 -80C22 -80 31 -62 30 -38C29 -14 16 -2 0 -2S-29 -14 -30 -38C-31 -62 -22 -80 0 -80Z" fill="{b}"/>'
        f'<path d="M0 -44C14 -44 20 -34 19 -22C18 -10 10 -4 0 -4S-18 -10 -19 -22C-20 -34 -14 -44 0 -44Z" fill="{p}"/><g fill="none" stroke="{d}" stroke-width="1.8" stroke-linecap="round">{chest}</g>'
        f'<path d="M-29 -46C-38 -28 -34 -12 -20 -4C-20 -20 -22 -34 -29 -46ZM29 -46C38 -28 34 -12 20 -4C20 -20 22 -34 29 -46Z" fill="{d}"/>'
        f'<g class="look"><path d="M-27 -66L-28 -92L-10 -79H10L28 -92L27 -66Q14 -76 0 -70Q-14 -76 -27 -66Z" fill="{d}"/>{eyes}<path d="M0 -54L4.5 -48L0 -41L-4.5 -48Z" fill="{BRASS}"/></g>'
        f'<path d="M-14 -4v5M-9 -4v6M-4 -4v5M4 -4v5M9 -4v6M14 -4v5" stroke="{BRASS}" stroke-width="3.2" stroke-linecap="round"/></g>'
    )


def herbs(theme: Theme, glow: str) -> str:
    """Three bunches drying on a line under the board above."""
    out = f'<path d="M-132 {HEAD}Q0 {HEAD + 30} 132 {HEAD}" fill="none" stroke="{BRASS_D}" stroke-width="2"/>'
    for i, (x, kind, c) in enumerate(((-84, "lav", "#A99AE0"), (0, "sage", "#8FB08A"), (84, "rose", "#E08FA2"))):
        y = HEAD + 30 * (1 - (x / 132) ** 2) / 2
        g = random.Random(i + 4)
        s = ""
        for k in range(9):
            a = (k - 4) * 7.5 + g.uniform(-2, 2)
            L = g.uniform(58, 76)
            r = math.radians(a)
            ex, ey = L * math.sin(r), L * math.cos(r)
            s += f'<path d="M0 10L{ex:.1f} {ey:.1f}" stroke="#6F8F72" stroke-width="1.5"/>'
            if kind == "lav":
                s += "".join(
                    f'<circle cx="{ex * q:.1f}" cy="{ey * q:.1f}" r="{3.1 - abs(q - 0.86) * 8:.1f}" fill="{c}"/>'
                    for q in (0.68, 0.77, 0.86, 0.95, 1.03)
                )
            elif kind == "sage":
                s += "".join(
                    f'<ellipse cx="{ex * q + sd * 4:.1f}" cy="{ey * q:.1f}" rx="6.5" ry="2.7" transform="rotate({sd * 50 + a:.0f} {ex * q + sd * 4:.1f} {ey * q:.1f})" fill="{c}"/>'
                    for q in (0.5, 0.7, 0.9)
                    for sd in (-1, 1)
                )
            elif k % 2 == 0:
                s += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="8" fill="{c}"/><path d="M{ex - 3.5:.1f} {ey:.1f}a3.5 3.5 0 1 1 3.5 3.5" fill="none" stroke="#8E3F56" stroke-width="1.5"/>'
        out += f'<g transform="translate({x} {y:.1f})"><g class="sway" style="animation-delay:-{i * 2.1}s"><path d="M0 0V12" stroke="{BRASS}" stroke-width="2"/><path d="M0 8L-9 -7M0 8L8 -8M0 8L-2 -9" stroke="#6F8F72" stroke-width="1.8"/>{s}<path d="M-5 9h10v7h-10Z" fill="{glow}"/></g></g>'
    return out


def gramophone(theme: Theme, glow: str) -> str:
    """It plays whatever the books on this board are humming, through a horn shaped like a flower."""
    notes = ""
    for i, (x, y, k) in enumerate(((44, -162, 0), (58, -150, 1), (36, -170, 1), (60, -156, 0))):
        d = "M0 0V-19L13 -23V-5" if k == 0 else "M0 0V-20Q9 -17 8 -8"
        heads = '<ellipse cx="-4" cy="0" rx="5" ry="3.8" transform="rotate(-20 -4 0)"/>' + (
            '<ellipse cx="9" cy="-4" rx="5" ry="3.8" transform="rotate(-20 9 -4)"/>' if k == 0 else ""
        )
        notes += f'<g transform="translate({x} {y})"><g class="note" style="animation-delay:-{i * 1.5 + 0.8}s"><path d="{d}" fill="none" stroke="{glow}" stroke-width="2.4"/><g fill="{glow}">{heads}</g></g></g>'
    # The mouth of the horn: an oval of eight petals, seen at an angle. u points out of the horn, v across it.
    cx, cy = 10, -134
    tilt = math.radians(48)
    u = (math.cos(tilt), -math.sin(tilt))
    v = (math.sin(tilt), math.cos(tilt))

    def at(angle, size=1, back=0):
        p, q = 22 * size * math.cos(angle) - back, 45 * size * math.sin(angle)
        return f"{cx + p * u[0] + q * v[0]:.1f} {cy + p * u[1] + q * v[1]:.1f}"

    petals = "M" + at(math.pi / 8) + "".join(f"Q{at((k + 1) * math.pi / 4, 1.24)} {at((k + 1.5) * math.pi / 4)}" for k in range(8)) + "Z"
    folds = "".join(f"M{at((k + 0.5) * math.pi / 4, 0.2, 7)}L{at((k + 0.5) * math.pi / 4, 0.97)}" for k in range(8))
    throat = "M" + "L".join(at(k * math.pi / 12, 0.24, 7) for k in range(24)) + "Z"
    return (
        f'<radialGradient id="horn" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate({cx - 7 * u[0]:.1f} {cy - 7 * u[1]:.1f}) rotate(-48) scale(29 54)"><stop offset=".12" stop-color="#6B4522"/><stop offset=".55" stop-color="{BRASS}"/><stop offset="1" stop-color="#F0CC86"/></radialGradient>'
        f'<path d="M-52 0V-34H40V0Z" fill="{WOOD}"/><path d="M-58 -40H46V-32H-58ZM-58 -6H46V0H-58Z" fill="{WOOD_D}"/><path d="M-38 -26H26V-12H-38Z" fill="none" stroke="{BRASS}" stroke-width="1.8"/><path d="M-6 -23l4 4 -4 4 -4 -4Z" fill="{BRASS}"/>'
        f'<path d="M46 -20H58V-8" fill="none" stroke="{BRASS}" stroke-width="3" stroke-linecap="round"/><circle cx="58" cy="-6" r="4" fill="{WOOD_D}"/>'
        f'<ellipse cx="0" cy="-43" rx="38" ry="6.5" fill="#120B22"/><ellipse cx="0" cy="-45" rx="38" ry="6.5" fill="#2B2148"/><ellipse cx="0" cy="-45" rx="26" ry="4" fill="none" stroke="#6A5A92"/><ellipse cx="0" cy="-45" rx="12" ry="2.3" fill="{glow}"/>'
        f'<path d="M-47 -40V-62Q-47 -74 -40 -82" fill="none" stroke="{BRASS_D}" stroke-width="8" stroke-linecap="round"/><path d="M-46 -60Q-26 -66 -18 -50" fill="none" stroke="{BRASS}" stroke-width="3.6" stroke-linecap="round"/><path d="M-22 -53h8v6h-8Z" fill="{BRASS}"/>'
        f'<g class="breathe" style="transform-origin:-40px -80px"><path d="M-45 -84C-34 -104 -20 -118 {at(-math.pi / 2, 1.02)}L{at(math.pi / 2, 1.02)}C10 -104 -14 -92 -34 -76Z" fill="{BRASS_D}"/>'
        f'<path d="{petals}" fill="url(#horn)" stroke="{BRASS_D}" stroke-width="1.8" stroke-linejoin="round"/><path d="{folds}" fill="none" stroke="{BRASS_D}" stroke-width="1.5" stroke-linecap="round" opacity=".75"/><path d="{throat}" fill="#3A2413"/></g>'
        f'<path d="M-46 -87L-33 -73" stroke="{BRASS}" stroke-width="4" stroke-linecap="round"/>{notes}'
    )


def sprout(theme: Theme, glow: str) -> str:
    """A plant grown by a rule: every branch becomes two smaller ones."""
    branches, leaves = [], []
    rng = random.Random(11)

    def grow(x, y, a, L, n):
        x2, y2 = x + L * math.sin(a), y - L * math.cos(a)
        branches.append(
            f'<path d="M{x:.1f} {y:.1f}Q{(x + x2) / 2 + rng.uniform(-3, 3):.1f} {(y + y2) / 2:.1f} {x2:.1f} {y2:.1f}" stroke-width="{0.9 + n * 0.75:.1f}"/>'
        )
        if n <= 2:
            leaves.append((x2, y2, a))
        if n == 0:
            return
        grow(x2, y2, a - rng.uniform(0.32, 0.5), L * 0.79, n - 1)
        grow(x2, y2, a + rng.uniform(0.3, 0.48), L * 0.77, n - 1)

    grow(0, -46, 0, 42, 5)
    green = ("#8DBB7E", "#6E9E6C", "#A9CF8E")
    lv = "".join(
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="2.9" ry="5.6" transform="rotate({math.degrees(a):.0f} {x:.1f} {y:.1f})" fill="{green[i % 3]}"/>'
        for i, (x, y, a) in enumerate(leaves)
    )
    fl = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="{glow}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="{CREAM}"/>'
        for x, y, a in leaves[3::13]
    )
    return (
        f'<g transform="scale(.86)"><g class="sway" style="transform-origin:0 -44px"><g fill="none" stroke="#5F8468" stroke-linecap="round">{"".join(branches)}</g>{lv}{fl}</g>'
        f'<path d="M-25 -40H25L18 -4Q17 0 12 0H-12Q-17 0 -18 -4Z" fill="#A65C48"/><path d="M-30 -50H30V-38H-30Z" fill="#C27159"/><path d="M-30 -41H30V-38H-30Z" fill="#7F4133"/><path d="M-12 -24q6 -8 12 0t12 0" fill="none" stroke="{CREAM}" stroke-width="2.2" stroke-linecap="round" opacity=".8"/></g>'
    )


def mouse(theme: Theme, glow: str) -> str:
    """The conductor. It keeps an ear out for the cat."""
    stack, y = pile(((-34, 68, 15, "#04141B", "#17566B", "#7FD1E0"), (-29, 60, 13, "#1D0713", "#6A2148", "#FFA9BF")))
    f, d, p = ("#B9AEC6", "#8D819E", "#EDB2BE")
    return stack + (
        f'<g transform="translate(-2 {y})"><path d="M-13 -5C-34 -2 -36 -20 -28 -25" fill="none" stroke="{p}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M-2 -36C-18 -30 -20 -4 -12 0H12C18 -6 14 -30 4 -36Z" fill="{f}"/><path d="M4 -24C12 -18 12 -4 7 -1C0 -4 -2 -16 4 -24Z" fill="{CREAM}" opacity=".75"/>'
        f'<circle cx="-9" cy="-54" r="10" fill="{d}"/><circle cx="-9" cy="-54" r="6.3" fill="{p}"/><path d="M-10 -40C-10 -52 2 -54 9 -48L22 -38Q22 -34 14 -32C4 -29 -9 -29 -10 -40Z" fill="{f}"/><circle cx="4" cy="-55" r="9.5" fill="{f}"/><circle cx="4" cy="-55" r="6" fill="{p}"/>'
        f'<circle cx="22" cy="-37" r="2.5" fill="{p}"/><g class="blink"><circle cx="10" cy="-42" r="2.3" fill="#120B22"/></g><path d="M16 -35l11 2M16 -36l11 -4" stroke="{ink(theme)}" stroke-width=".9" opacity=".7"/>'
        f'<path d="M0 -29L-7 -33V-25ZM0 -29L7 -33V-25Z" fill="{glow}" transform="translate(4 0)"/>'
        f'<g class="conduct" style="transform-origin:8px -20px"><path d="M7 -20L20 -27" stroke="{d}" stroke-width="4.5" stroke-linecap="round"/><path d="M19 -25L34 -50" stroke="{ink(theme)}" stroke-width="2" stroke-linecap="round"/></g>'
        f'<path d="M-10 0h9M5 0h9" stroke="{p}" stroke-width="4" stroke-linecap="round"/></g>'
    )


def lights(theme: Theme, glow: str, width: float) -> str:
    """Paper stars on a string, along the board above."""
    out = ""
    n = max(1, round((width - 60) / 92))
    step = (width - 60) / n
    cols = (glow, "#F3CF85", "#9CC8FF", "#A9CF8E", "#C9B4FF")
    for i in range(n):
        a = 30 + i * step
        b = a + step
        m = (a + b) / 2
        drop = (22, 40, 28, 44, 26)[i % 5]
        out += f'<path d="M{a:.1f} {HEAD}Q{m:.1f} {HEAD + 34} {b:.1f} {HEAD}" fill="none" stroke="{ink(theme)}" stroke-width="1.2" opacity=".55"/>'
        y = HEAD + 17 + drop
        c = cols[i % 5]
        pts = (
            "".join(
                ("M" if k == 0 else "L")
                + f"{(13 if k % 2 == 0 else 5.6) * math.sin(k * math.pi / 5):.1f} {-(13 if k % 2 == 0 else 5.6) * math.cos(k * math.pi / 5):.1f}"
                for k in range(10)
            )
            + "Z"
        )
        out += f'<path d="M{m:.1f} {HEAD + 17}V{y - 12}" stroke="{ink(theme)}" stroke-width="1.2" opacity=".55"/><g transform="translate({m:.1f} {y})"><circle class="glim" style="animation-delay:-{i * 1.1}s" r="24" fill="{c}" fill-opacity=".16"/><path d="{pts}" fill="{c}" stroke="{c}" stroke-width="3" stroke-linejoin="round"/></g>'
    return out


@dataclass(frozen=True)
class Curio:
    draw: Callable[[Theme, str], str]
    left: int  # room it needs on both sides of 0
    right: int
    place: int  # from left to right on the board
    words: str  # for the alt text


# The first ones stay longest.
WORKSHOP = (
    Curio(still, 108, 100, 0, "a still that drips into a bottle"),
    Curio(owl, 54, 54, 2, "an owl on a pile of books"),
    Curio(hourglass, 30, 30, 1, "an hourglass"),
)
MUSIC = (
    Curio(gramophone, 62, 80, 1, "a gramophone"),
    Curio(mouse, 40, 38, 0, "a mouse with a baton"),
    Curio(sprout, 56, 56, 2, "a small tree in a pot"),
)


def on_board(solo: bool, width: float) -> list[Curio]:
    """The curios that fit in this width, from left to right."""
    kept, room = [], width - 44
    for curio in MUSIC if solo else WORKSHOP:
        if curio.left + curio.right <= room:
            kept.append(curio)
            room -= curio.left + curio.right
    return sorted(kept, key=lambda curio: curio.place)


def words(solo: bool, width: float) -> str:
    names = [curio.words for curio in on_board(solo, width)]
    if not names:
        return ""
    listed = f"{', '.join(names[:-1])} and {names[-1]}" if len(names) > 1 else names[0]
    return f"Beside the books: {listed}."


def scene(solo: bool, left: float, width: float, base: float, theme: Theme, glow: str) -> str:
    """The empty end of a board, from left on. Nothing at all when it is too narrow for a curio."""
    kept = on_board(solo, width)
    if not kept:
        return ""
    gap = (width - 24 - sum(curio.left + curio.right for curio in kept)) / (len(kept) + 1)
    x, drawing = left + gap, ""
    for curio in kept:
        drawing += f'<g transform="translate({x + curio.left:.1f} {base})">{curio.draw(theme, glow)}</g>'
        x += curio.left + curio.right + gap
    if solo:
        drawing += f'<g transform="translate({left:.1f} {base})">{lights(theme, glow, width)}</g>'
    elif width > 355:
        drawing += f'<g transform="translate({left + width * 0.62:.1f} {base})">{herbs(theme, glow)}</g>'
    return drawing
