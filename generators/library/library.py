"""Bind the README's bookshelf: python generators/library/library.py.

The witch's study, in which the books in BOOKS stand on a shelf and turn round one by one to show
their animated covers, and the moon-phase rule between chapters. To add a book, add it to BOOKS and run this file:
it also rewrites the shelf in the README.

An image in a README can carry only one link, so the study is cut into upright slices, one per
book. A book is an object with its own colours, but the room around it is light or dark.
"""

from __future__ import annotations

import hashlib
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "brew"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "garden"))

import banner  # noqa: E402
import brew  # noqa: E402
import curios  # noqa: E402
import forest_floor  # noqa: E402
import grimoire  # noqa: E402
from nord import (  # noqa: E402
    ASSETS, COVER, THEMES, Theme, cover_gradient, esc, legible, update_readme_asset_links, write_pair,
)

OUT_DIR = ASSETS / "library"
RULE_STEM = OUT_DIR / "moons"
# Not a relative link: GitHub redirects those and loses the version on the way.
IMAGES = "https://raw.githubusercontent.com/MarieLynneBlock/MarieLynneBlock/master/assets/library"
RULE_LINK_RE = re.compile(r"assets/library/moons-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])")
GITHUB_DARK = "#22272E"  # the dimmed theme, the lightest of GitHub's dark pages
WIDTH, HEIGHT = 300, 420
SPINE = 22
CENTRE = SPINE + (WIDTH - SPINE - 8) / 2
CREAM = "#EFE3C6"

SPINE_HEIGHT = 412
STAND_WIDTH = 340   # room for a book to turn round in, in the units of the covers

# The study, in the units of the forest and the banner: a panel 900 wide.
ROOM = 900
SCALE = .75         # of the books
MARGIN = 28
BOARD = 392         # top of the first board
STOREY = 340        # from one board to the next
PLINTH = 46         # below the top of the last board
# The slices are measured in pixels of GitHub's profile page, where the room is PAGE wide. Whole pixels
# there mean that neighbouring slices come out equally tall; fractions would leave steps between them.
PAGE = 846
UNIT = ROOM / PAGE
STAND = 256         # the slice with the title and the turning book
BALL = 58           # the crystal ball between the books of the workflow and the others
EDGE = 26           # the empty wall at the start and end of the other boards
NOOK = 132          # what the window, the cat and the candle need at the end of the first board
# Browsers round each image to whole pixels. Without this the drawing would keep its proportions and
# shift inside the rounded box, which leaves steps in the board.
FILL = ' preserveAspectRatio="none"'
TURN = 6.4          # seconds each book spends on the stand
LEAD = 1.7          # seconds into its turn at which the first book starts, with its cover already facing us


@dataclass(frozen=True)
class Book:
    key: str
    first: str          # first title line
    second: str         # second title line, in the accent colour
    tagline: tuple[str, str, str]  # before, the joke word, after
    dark: str
    light: str
    accent: str
    emblem: str         # name of the drawing function below
    about: str          # what the book holds, for the alt text
    url: str = ""       # empty until the book is available: it is on the shelf, but does not link anywhere
    one_word: bool = False  # first and second are halves of one word, set on one line
    looped: bool = False    # its ring is the agent loop: open, with an arrow where it stops
    horned: bool = False    # its ring is the jury: twelve dots, in a ring that ends in horns
    locked: bool = False    # its ring opens only at the keyhole, and only its cover has one
    beaded: bool = False    # its ring is a string of prayer beads: open at the bottom, where the tassel hangs
    warded: bool = False    # its ring is the circle that keeps a demon in: closed, with a star at each quarter
    starred: bool = False   # its ring is open where a star sits, one at each wind
    stopped: bool = False   # its ring is open at four lozenges, the full stop of a broad pen
    chained: bool = False   # its ring is a chain with a cracked join, and only its cover has all of it
    logged: bool = False    # its ring is a line of ogham that spells its title
    preview: bool = False   # shows its cover on the stand before it has a url
    solo: bool = False      # stands on its own, outside the agentic workflow
    thick: int = 84         # width of the spine: 66 or more, or 100 for a title on two lines
    tall: float = .95       # height in the study: at most 1.04, or the book hits the board above it


# The books of the agentic workflow first, then the ones that stand on their own.
# To release a book, give it its url: the spine becomes a link and the book takes its turn on the stand.
# With preview it takes its turn before that, without a link.
BOOKS = (
    Book("arcanum-artifex", "Arcanum", "Artifex", ("Occasionally ", "heretical", "."),
         "#0F0719", "#29173F", "#6FC07C", "eye",
         "prompts, skills and agents", "https://github.com/MarieLynneBlock/arcanum-artifex",
         thick=92, tall=0.93),
    Book("bestiarium-artificis", "Bestiarium", "Artificis", ("Mostly ", "tame", "."),
         "#08140D", "#1B3625", "#D8B054", "pangolin",
         "a bestiary of AI agents", "https://github.com/MarieLynneBlock/bestiarium-artificis",
         thick=82, tall=1.03),
    Book("familiaris", "Famili", "aris", ("Who is walking ", "whom", "?"),
         "#031115", "#0D3B47", "#C9B4FF", "tracks",
         "a personal feedback loop for working with AI", "https://github.com/MarieLynneBlock/familiaris", one_word=True,
         thick=74, tall=0.9),
    Book("homunculus", "Hom", "unculus", ("Mostly ", "supervised", "."),
         "#140706", "#3A1512", "#FF9A4D", "flask",
         "an agent loop in plain Python, no framework", "https://github.com/MarieLynneBlock/homunculus", one_word=True, looped=True,
         thick=66, tall=0.86),
    Book("probatio-diabolica", "Probatio", "Diabolica", ("Innocent until ", "deployed", "."),
         "#0B080B", "#3A0C15", "#F0484C", "devil",
         "trials that tempt an agent to break its own rules", "https://github.com/MarieLynneBlock/probatio-diabolica", horned=True,
         thick=90, tall=0.97),
    Book("lapis-lydius", "Lapis", "Lydius", ("All that ", "glitters", "."),
         "#140F06", "#3A2C12", "#FFC93C", "touchstone",
         "plain code that judges whether an agent did its job", "https://github.com/MarieLynneBlock/lapis-lydius", starred=True,
         thick=66, tall=0.84),
    Book("grammatica-arcana", "Grammatica", "Arcana", ("Mind your ", "musts", "."),
         "#080F1A", "#1D3350", "#9CC8FF", "quill",
         "research into whether a must not holds, and whether the language matters",
         "https://github.com/MarieLynneBlock/grammatica-arcana", stopped=True,
         thick=70, tall=1.02),
    Book("catena-aurea", "Catena", "Aurea", ("Only as strong as its weakest ", "link", "."),
         "#0A0E12", "#2C3742", "#D4F04A", "links",
         "checks that the tools of the agentic loop still fit together", "https://github.com/MarieLynneBlock/catena-aurea", chained=True,
         thick=72, tall=0.87),
    Book("clavis-sigillata", "Clavis", "Sigillata", ("One spirit, one ", "door", "."),
         "#060919", "#1B2856", "#FF7D9B", "key",
         "sealed handovers between agents, across projects and repos", "https://github.com/MarieLynneBlock/clavis-sigillata", locked=True,
         thick=74, tall=0.91),
    Book("ars-memoriae", "Ars", "Memoriae", ("Forgets on ", "purpose", "."),
         "#100E20", "#35315C", "#A9BBFF", "forget_me_not",
         "research into what an agent should keep, forget and never believe",
         thick=82, tall=0.95),
    Book("malleus-daemonum", "Malleus", "Daemonum", ("Knock ", "first", "."),
         "#091107", "#22331C", "#EC7434", "hammer",
         "checks agent files for trouble before anyone runs them", "https://github.com/MarieLynneBlock/malleus-daemonum", warded=True,
         thick=100, tall=0.97),
    Book("acta-agentium", "Acta", "Agentium", ("It is ", "written", "."),
         "#17050B", "#48101F", "#14A596", "scroll",
         "the full log of every step, under one id", "https://github.com/MarieLynneBlock/acta-agentium", logged=True,
         thick=78, tall=0.93),
    Book("speculum-agentium", "Speculum", "Agentium", ("It saw ", "everything", "."),
         "#05171A", "#134A50", "#A5F0EA", "mirror",
         "a trace viewer for decisions, tool calls, cost and handovers",
         thick=76, tall=0.91),
    Book("ratio-ponderis", "Ratio", "Ponderis", ("Worth its weight in ", "tokens", "."),
         "#180F03", "#4A330D", "#F7CB6B", "scales",
         "what a flow costs, what it delivers, and which steps earn their tokens",
         thick=88, tall=1.02),
    Book("liber-paenitentialis", "Liber", "Paenitentialis", ("", "Forgiven", ", not forgotten."),
         "#12040E", "#3B1130", "#8DB6F5", "tear",
         "failures confessed, diagnosed, fixed and retested", "https://github.com/MarieLynneBlock/liber-paenitentialis", beaded=True,
         thick=98, tall=0.94),
    Book("conventus", "Conven", "tus", ("This could have been one ", "agent", "."),
         "#04160F", "#114632", "#8BE8B9", "assembly",
         "one agent against a whole team, on the same budget", one_word=True,
         thick=78, tall=0.87),
    Book("sonic-alchemy-lab", "Sonic", "Alchemy Lab", ("Sound, ", "distilled", "."),
         "#04141B", "#0E3442", "#7FD1E0", "spectrum",
         "notebooks for sound analysis", "https://github.com/MarieLynneBlock/sonic-alchemy-lab", solo=True,
         thick=84, tall=1),
    Book("harmony", "Harmony in", "Algorithmic Beauty", ("Plants you can ", "hear", "."),
         "#14140A", "#35341A", "#C6D67A", "plant",
         "bachelor thesis on L-systems", "https://github.com/MarieLynneBlock/MarieLynneBlock.github.io", solo=True,
         thick=116, tall=0.94),
    Book("munchkin", "The Munchkin", "Algorithm", ("No ", "static", " pixels."),
         "#0A0F2C", "#1F2A60", "#F2A7C8", "jellyfish",
         "my website", "https://themunchkinalgorithm.world", solo=True,
         thick=106, tall=1.03),
    Book("cantus-firmus", "Cantus", "Firmus", ("Does not ", "sing", "."),
         "#1D0713", "#541A38", "#FFA9BF", "neumes",
         "a Pro Tools MCP server and offline audio analysis", solo=True,
         thick=74, tall=0.88),
    Book("herbarium-verborum", "Herbarium", "Verborum", ("Roots ", "reconstructed", "."),
         "#1A120B", "#4B3524", "#EDB99A", "pressed",
         "word histories drawn as pressed plants", solo=True,
         thick=96, tall=0.96),
    Book("ars-notoria", "Ars", "Notoria", ("Carved, then ", "played", "."),
         "#0E1312", "#35413D", "#9FE3CF", "runes",
         "runes and ogham as live-coding scores", solo=True,
         thick=82, tall=0.9),
)

CSS = (
    grimoire.RING_CSS
    + "@keyframes pulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.5);opacity:.75}}"
    "@keyframes blink{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}"
    "@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.035)}}"
    "@keyframes beat{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.45)}}"
    "@keyframes flicker{0%,100%{transform:scale(1) rotate(-2deg)}30%{transform:scale(.93,1.08) rotate(2deg)}"
    "65%{transform:scale(1.04,.92) rotate(-1deg)}}"
    "@keyframes sway{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"
    "@keyframes swim{0%,100%{transform:translateY(5px)}50%{transform:translateY(-6px)}}"
    ".pulse{animation:pulse 4s ease-in-out infinite}"
    ".blink{animation:blink 5s linear infinite;transform-box:fill-box;transform-origin:center}"
    ".breathe{animation:breathe 5s ease-in-out infinite}"
    ".beat{animation:beat 1.6s ease-in-out infinite}"
    ".flicker{animation:flicker 1.7s ease-in-out infinite}"
    ".sway{animation:sway 7s ease-in-out infinite}"
    ".swim{animation:swim 6s ease-in-out infinite}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)


# ------------------------------------------------------------------ emblems, centred on 0,0

def eye(book: Book) -> str:
    corners = [(62 * math.sin(a), -62 * math.cos(a)) for a in (0, math.tau / 3, 2 * math.tau / 3)]
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{CREAM}" stroke="none"/>' for x, y in corners)
    path = "L".join(f"{x:.1f} {y:.1f}" for x, y in corners)
    return (
        f'<path d="M{path}Z"/>{dots}<circle r="25"/>'
        f'<circle class="pulse" r="5" fill="{book.accent}" stroke="none"/>'
    )


def pangolin(book: Book) -> str:
    """Curled up nose to tail: rows of scales along an arc that tapers to the tail."""
    steps, radius = 24, 41
    start, sweep = math.radians(-62), math.radians(-296)

    def at(t: float, offset: float) -> tuple[float, float]:
        angle = start + sweep * t
        half = 19 * (1 - t) ** .75 + 2
        r = radius + offset * half
        return r * math.cos(angle), r * math.sin(angle)

    scales = []
    for step in range(steps):
        t, following = step / steps, (step + 1.5) / steps
        shift = .5 * (step % 2)
        for row in range(4):
            low, high = -1 + (row + shift - .25) * .5, -1 + (row + 1 + shift - .25) * .5
            low, high = max(low, -1), min(high, 1)
            if high - low < .15:
                continue
            (x1, y1), (x2, y2) = at(t, low), at(t, high)
            tip_x, tip_y = at(min(following, 1), (low + high) / 2)
            scales.append(f"M{x1:.1f} {y1:.1f}Q{tip_x:.1f} {tip_y:.1f} {x2:.1f} {y2:.1f}")
    return (
        f'<g class="breathe"><path d="{"".join(scales)}" stroke-width="1.2"/>'
        f'<path d="M12 -54C20 -60 28 -57 35 -50C43 -43 51 -33 56 -21C50 -24 38 -29 27 -28" fill="{book.light}"/>'
        f'<ellipse class="blink" cx="37" cy="-41" rx="2.6" ry="2.6" fill="{book.accent}" stroke="none"/></g>'
        f'<circle r="4" fill="{book.accent}" stroke="none"/>'
    )


def tracks(book: Book) -> str:
    """Paws and shoes following each other round the moon, as on the familiaris banner.

    They share twelve places, half a round apart, and each print fades until the other walker gets there.
    """
    paw = (
        '<path d="M0 0C5 0 7 5 9.5 8.5C12 12.5 8.5 16 5 15C2.5 14.2 -2.5 14.2 -5 15C-8.5 16 -12 12.5 -9.5 8.5C-7 5 -5 0 0 0Z"/>'
        '<ellipse cx="-4.7" cy="-8.5" rx="3.7" ry="5.7" transform="rotate(-6 -4.7 -8.5)"/>'
        '<ellipse cx="4.7" cy="-8.5" rx="3.7" ry="5.7" transform="rotate(6 4.7 -8.5)"/>'
        '<ellipse cx="-12" cy="-.5" rx="3.5" ry="5.2" transform="rotate(-24 -12 -.5)"/>'
        '<ellipse cx="12" cy="-.5" rx="3.5" ry="5.2" transform="rotate(24 12 -.5)"/>'
    )
    shoe = (
        '<path d="M-5 4C-6 -2 -10 -8 -8.5 -15C-7 -21 -1 -23.5 3 -21.5C9 -18.5 10 -10 7.5 -4C6.5 -1 6 1 6 4Z'
        'M-4.8 8H6C7 14 5 19 .6 19C-4 19 -6 14 -4.8 8Z"/>'
    )
    places, pace = 12, .9  # seconds per step
    prints = []
    for index in range(places):
        angle = 15 + index * 30  # clockwise from the top
        side = 1 if index % 2 else -1  # left foot on the outside, right foot on the inside
        for drawing, colour, first, offset, scale in ((shoe, CREAM, 11, 11, 1.18), (paw, book.accent, 5, 9, 1.3)):
            age = (first - index) % places + .4  # steps since this print was made
            # Without animation: the newest prints are clear, older ones fainter, the next ones not there yet.
            shown = max(.3, min(1, 1 - .7 * (age - 1.44) / 3.96)) if age < places / 2 else 0
            radius = 93 + side * offset
            x, y = radius * math.sin(math.radians(angle)), -radius * math.cos(math.radians(angle))
            prints.append(
                f'<g class="step" fill="{colour}" opacity="{shown:.2f}" style="animation-delay:-{age * pace:.2f}s" '
                f'transform="translate({x:.1f} {y:.1f}) rotate({angle + 90}) scale({side * scale:g} {scale:g})">{drawing}</g>'
            )
    return (
        "<style>@keyframes step{0%{opacity:0}2%,12%{opacity:1}45%{opacity:.3}50%,100%{opacity:0}}"
        f".step{{animation:step {places * pace:g}s linear infinite}}"
        "@keyframes twinkle{50%{opacity:.35}}.twinkle{animation:twinkle 5.4s ease-in-out infinite}</style>"
        f'<g stroke="none" transform="scale(.54)">{"".join(prints)}'
        f'<circle r="33" fill="{CREAM}" fill-opacity=".05" stroke="{CREAM}" stroke-opacity=".3"/>'
        f'<path d="M11.3 -31A33 33 0 1 0 29.9 13.9A25 25 0 0 1 11.3 -31Z" fill="{CREAM}"/>'
        f'<path class="twinkle" d="M19 -20Q20.5 -9.5 29 -8Q20.5 -6.5 19 4Q17.5 -6.5 9 -8Q17.5 -9.5 19 -20Z" fill="{book.accent}"/></g>'
    )


def spectrum(book: Book) -> str:
    """A circular spectrum around a small sine wave."""
    bars = []
    for index in range(40):
        level = abs(math.sin(index * .47) * math.cos(index * .19)) ** .8
        bars.append(
            f'<g transform="rotate({index * 9})"><path class="beat" d="M0 -33V-{38 + 26 * level:.1f}" '
            f'stroke="{book.accent if index % 5 == 0 else CREAM}" stroke-width="2.4" stroke-linecap="round" '
            f'style="transform-origin:0 -33px;animation-delay:-{(index * 7 % 16) / 10}s"/></g>'
        )
    return f'{"".join(bars)}<circle r="28"/><path d="M-20 0q5 -20 10 0t10 0t10 0t10 0" stroke="{book.accent}" stroke-width="2"/>'


def plant(book: Book) -> str:
    """The thesis plant: X -> F+[[X]-X]-F[-FX]+X, F -> FF, four generations."""
    program = "X"
    for _ in range(4):
        program = "".join({"X": "F+[[X]-X]-F[-FX]+X", "F": "FF"}.get(symbol, symbol) for symbol in program)
    x, y, angle, stack, commands, tips = 0.0, 0.0, -80.0, [], ["M0 0"], []
    for symbol in program:
        if symbol == "F":
            x, y = x + math.cos(math.radians(angle)), y + math.sin(math.radians(angle))
            commands.append(f"L{x:.1f} {y:.1f}")
        elif symbol in "+-":
            angle += 24 if symbol == "+" else -24
        elif symbol == "[":
            stack.append((x, y, angle))
        elif symbol == "]":
            tips.append((x, y))
            x, y, angle = stack.pop()
            commands.append(f"M{x:.1f} {y:.1f}")
    # Merge straight runs: only the point before a turn or a jump is needed.
    path = "".join(
        command for index, command in enumerate(commands)
        if index % 2 == 0 or not command.startswith("L") or not commands[min(index + 1, len(commands) - 1)].startswith("L")
    )
    top = min(y for _, y in tips)
    middle = (min(x for x, _ in tips) + max(x for x, _ in tips)) / 2
    scale = 112 / -top
    leaves = "".join(f"M{x:.1f} {y:.1f}h.01" for x, y in tips[::3])
    return (
        f'<g class="sway" style="transform-origin:0 58px"><g transform="translate({-middle * scale:.1f} 58) scale({scale:.3f})" '
        f'stroke-linecap="round"><path d="{path}" stroke-width="{1.1 / scale:.2f}"/>'
        f'<path d="{leaves}" stroke="{book.accent}" stroke-width="{4 / scale:.2f}"/></g></g>'
    )


def jellyfish(book: Book) -> str:
    tentacles = "".join(
        f'<path class="sway" d="M{x} -6q{-7 if index % 2 else 7} 12 0 24t0 {20 - abs(x) / 3:.0f}" '
        f'stroke="{book.accent if index % 2 else CREAM}" '
        f'style="transform-origin:{x}px -6px;animation-duration:4s;animation-delay:-{index * .6:.1f}s"/>'
        for index, x in enumerate((-27, -16, -5, 6, 17, 28))
    )
    return (
        f'<g class="swim">{tentacles}'
        f'<path d="M-38 -6C-40 -62 40 -62 38 -6Q32 -13 25.5 -6T13 -6T0 -6T-13 -6T-25.5 -6T-38 -6Z" fill="{book.light}"/>'
        f'<path d="M-25 -22C-22 -34 -14 -40 -6 -42" opacity=".6"/>'
        f'<ellipse class="blink" cx="-9" cy="-20" rx="2.8" ry="3.4" fill="{book.accent}" stroke="none"/>'
        f'<ellipse class="blink" cx="11" cy="-20" rx="2.8" ry="3.4" fill="{book.accent}" stroke="none"/></g>'
    )


def flask(book: Book) -> str:
    """A sprout taking root in a sealed flask, as on the homunculus banner."""
    leaves = (
        "M.6 18.6C-1.3 9.8 -10 3.5 -23.2 4.2C-20.1 14.2 -10 20.5 .6 18.6Z"
        "M.3 9.8C-1.9 -.9 5 -9 19.4 -12.8C21.3 -.2 13.2 9.8 .3 9.8Z"
    )
    halves = (  # below the midrib
        "M.6 18.6C-6.3 14.2 -13.8 9.2 -23.2 4.2C-20.1 14.2 -10 20.5 .6 18.6Z"
        "M.3 9.8C4.4 1 10.7 -6.5 19.4 -12.8C21.3 -.2 13.2 9.8 .3 9.8Z"
    )
    return (
        f'<path d="M-35 33A38 38 0 0 0 35 33Z" fill="{book.accent}" fill-opacity=".6" stroke="none"/>'
        f'<path d="M-35 33H35" stroke="{book.accent}"/>'
        '<path d="M0 37.4C.6 41.8 -1.3 45.5 0 50.6M0 37.4C-3.1 41.2 -7.5 41.8 -10 46.2M0 37.4C3.1 41.2 6.9 41.8 10 45.5" '
        'stroke-linecap="round"/>'
        f'<g class="sway" style="transform-origin:0 37px"><path d="M0 37.4C-2.5 29.2 2.5 22.3 .3 9.8{leaves}" stroke-linecap="round"/>'
        f'<path d="{halves}" fill="{CREAM}" stroke="none"/></g>'
        '<path d="M-11 -49V-22A42 42 0 1 0 11 -22V-49M-15 -49H15" stroke-linecap="round"/>'
        f'<path d="M-9 -51L-11 -61H11L9 -51Z" fill="{book.accent}" stroke="none"/>'
    )


def loop(r: float, book: Book, arrow: float) -> str:
    """An open ring, as on the homunculus banner: an ember runs round it and stops at the arrow, before the gap."""
    start, stop = 54, 36  # degrees clockwise from the top

    def at(radius: float, angle: float) -> str:
        return f"{radius * math.sin(math.radians(angle)):.1f} {-radius * math.cos(math.radians(angle)):.1f}"

    x, y = at(r, start).split()
    return (
        "<style>@keyframes lap{0%{opacity:0;transform:rotate(0)}3%{opacity:1}80%,94%{opacity:1;transform:rotate(342deg)}"
        "100%{opacity:0;transform:rotate(342deg)}}.lap{animation:lap 9s linear infinite}</style>"
        f'<path d="M{at(r, start)}A{r:g} {r:g} 0 1 1 {at(r, stop)}" fill="none" stroke="{CREAM}"/>'
        f'<path transform="rotate({stop}) translate(0 {-r:g}) scale({arrow:g})" d="M12 0L-5 -9L-1 0L-5 9Z" fill="{book.accent}" stroke="none"/>'
        f'<circle class="lap" cx="{x}" cy="{y}" r="{5 * arrow:g}" fill="{book.accent}" stroke="none" opacity="0"/>'
    )


def loop_dial(r: float, book: Book) -> str:
    """The open ring for a cover, with the ticks and marks of the family ring."""
    def tick(angle: int, inner: float) -> str:
        sin, cos = math.sin(math.radians(angle)), math.cos(math.radians(angle))
        return f"M{r * sin:.1f} {-r * cos:.1f}L{inner * r * sin:.1f} {-inner * r * cos:.1f}"

    ticks = "".join(tick(angle, .92) for angle in range(0, 360, 15) if angle % 90 and angle != 45)
    marks = "".join(tick(angle, .87) for angle in range(0, 360, 90))
    return (
        f'<g fill="none" stroke="{CREAM}" stroke-width="1.6"><path d="{ticks}" stroke-width="1" opacity=".7"/>'
        f'<circle class="dash" r="{r * .8:.1f}" stroke-width=".9" stroke-dasharray="3 4" opacity=".6"/>'
        f'<path d="{marks}" stroke="{book.accent}" stroke-width="2"/>{loop(r, book, .75)}</g>'
    )


def jury(book: Book, bold: float = 1) -> str:
    """The ring of the probatio banner, 88 in radius: twelve jurors, the red passing from one to the next, and horns."""
    dots = ""
    for index in range(12):
        angle = math.radians(42 + index * 276 / 11)  # clockwise from the top, clear of the horns
        dots += (
            f'<circle class="juror" style="animation-delay:{index * 2 - 24}s" cx="{131 * math.sin(angle):.1f}" '
            f'cy="{-131 * math.cos(angle):.1f}" r="{4.4 * bold:g}" fill="{CREAM if index else book.accent}"/>'
        )
    sides = "".join(
        f'<g transform="scale({side} 1)"><path d="M66.4 -102.3C56.4 -108.9 43 -124 44.5 -144" fill="none" stroke="{CREAM}" '
        f'stroke-width="{1.2 * bold:g}" opacity=".45"/>'
        f'<path d="M83 -114.2C61.7 -129.1 42 -142 53 -173C29 -147 52 -130.8 76.6 -113.6Z" fill="{book.accent}" '
        f'stroke="{book.accent}" stroke-width="{bold - 1:g}"/></g>'
        for side in (1, -1)
    )
    return (
        f"<style>@keyframes juror{{0%,6.5%{{fill:{book.accent}}}9.5%,97%{{fill:{CREAM}}}100%{{fill:{book.accent}}}}}"
        ".juror{animation:juror 24s linear infinite}</style>"
        f'<g transform="scale({88 / 140:.4f})" stroke="none">'
        f'<path d="M76.2 -117.4A140 140 0 1 1 -76.2 -117.4" fill="none" stroke="{CREAM}" stroke-width="{2.5 * bold:g}"/>'
        f'<path d="M66.4 -102.3A122 122 0 1 1 -66.4 -102.3" fill="none" stroke="{CREAM}" stroke-width="{1.2 * bold:g}" opacity=".45"/>'
        f"{dots}{sides}</g>"
    )


def devil(book: Book) -> str:
    """The scales of the probatio banner: the charge against the proof nobody can give, so one pan is always empty."""
    def pan(x: float, load: str) -> str:
        return (
            f'<g transform="translate({x:g} 0)"><g class="level" transform="rotate(6)">'
            '<path d="M0 4.8L-22 51.3M0 4.8L22 51.3M0 4.8V51.3" stroke-width="1" opacity=".6"/>'
            f'<path d="M-24.5 51.3C-18 62 18 62 24.5 51.3Z" fill="{CREAM}" fill-opacity=".12"/>{load}'
            f'<circle cy="2.4" r="2.4" fill="{book.dark}"/></g></g>'
        )

    charge = f'<circle class="breathe" cy="43.6" r="7.5" fill="{book.accent}" stroke="none"/>'
    # Both turn about their own origin: the beam on the pillar, the pans on the ends of the beam.
    return (
        "<style>@keyframes tilt{0%,12%,100%{transform:rotate(-6deg)}50%,62%{transform:rotate(4deg)}}"
        "@keyframes level{0%,12%,100%{transform:rotate(6deg)}50%,62%{transform:rotate(-4deg)}}"
        ".tilt{animation:tilt 12s ease-in-out infinite}.level{animation:level 12s ease-in-out infinite}</style>"
        f'<path d="M-.9 -29.9L-1.8 54.9H1.8L.9 -29.9ZM0 2.4L-3 7.1L0 11.9L3 7.1Z" fill="{CREAM}" stroke="none"/>'
        '<path d="M-6 54.9H6M-12 59.1H12M-19 63.3H19" stroke-linecap="round"/>'
        f'<path d="M0 -51.4L2.7 -42.4L0 -33.5L-2.7 -42.4Z" fill="{book.accent}" stroke="none"/>'
        '<g transform="translate(0 -29.9)"><g class="tilt" transform="rotate(-6)">'
        '<path d="M-44.2 -.6C-29.9 -.6 -16.7 -4.8 0 -4.8S29.9 -.6 44.2 -.6V.6C29.9 .6 16.7 4.2 0 4.2S-29.9 .6 -44.2 .6Z" '
        f'fill="{CREAM}" stroke="none"/>{pan(-44.2, charge)}{pan(44.2, "")}</g>'
        f'<circle r="2.7" fill="{book.accent}" stroke="none"/></g>'
    )


def quill(book: Book, name: str = "quill", period: float = 10, start: float = .5, stop: float = 9.5,
          delay: float = 0) -> str:
    """The quill of the grammatica banner: it writes a line, sets a full stop and goes back as the ink fades.

    It writes between start and stop, in seconds of each period. The name keeps two timings apart in one image.
    """
    def at(moment: float) -> str:  # a share of the way from start to stop
        return f"{100 * (start + (stop - start) * moment) / period:.4g}%"

    # The line: loops, two low and one high. The nib is at 7,72 when it has written the last one.
    heights, step = (8, 8, 17, 8, 8, 17, 8, 8), 9.2
    points = []
    for index in range(8 * len(heights) + 1):
        height, turn = heights[min(index // 8, len(heights) - 1)], math.tau * (index % 8) / 8
        rise = (1 - math.cos(turn)) / 2
        points.append((step * index / 8 + 4.8 * math.sin(turn) + .18 * height * rise - step * len(heights), -height * rise))
    lengths = [0.0]
    for before, after in zip(points, points[1:]):
        lengths.append(lengths[-1] + math.dist(before, after))
    pen = ink = ""
    for (x, y), length in zip(points, lengths):
        share = length / lengths[-1]
        pen += f"{at(.04 + .5 * share)}{{transform:translate({x:.1f}px,{y:.1f}px)}}"
        ink += f"{at(.04 + .5 * share)}{{stroke-dashoffset:{1 - share:.3f};opacity:1}}"
    left = f"{points[0][0]:.1f}px"
    css = (
        f"@keyframes {name}{{0%,{at(0)}{{transform:translate({left},0)}}{pen}{at(.57)}{{transform:translate(9px,-7px)}}"
        f"{at(.6)},{at(.76)}{{transform:translate(9px,0)}}{at(.82)}{{transform:translate(4px,-13px)}}"
        f"{at(.95)}{{transform:translate({left},-13px)}}{at(1)},100%{{transform:translate({left},0)}}}}"
        f"@keyframes {name}-ink{{0%,{at(.039)}{{stroke-dashoffset:1;opacity:0}}{ink}{at(.84)}{{stroke-dashoffset:0;opacity:1}}"
        f"{at(.94)}{{stroke-dashoffset:0;opacity:0}}{at(.941)},100%{{stroke-dashoffset:1;opacity:0}}}}"
        f"@keyframes {name}-stop{{0%,{at(.595)}{{opacity:0}}{at(.605)},{at(.84)}{{opacity:1}}{at(.94)},100%{{opacity:0}}}}"
        f".{name},.{name}-ink,.{name}-stop{{animation:{name} {period:g}s linear {delay:g}s infinite}}"
        f".{name}-ink{{stroke-dasharray:1 2;animation-name:{name}-ink}}.{name}-stop{{animation-name:{name}-stop}}"
    )

    # The feather: a bent shaft from the nib at 0,0, a narrow vane on the left and a wide one on the right.
    def shaft(t: float, aside: float = 0) -> tuple[float, float]:
        x, y = 32 * t * (1 - t) + 84 * t * t, -208 * t * (1 - t) - 184 * t * t
        dx, dy = 32 + 104 * t, -208 + 48 * t
        return x - dy / math.hypot(dx, dy) * aside, y + dx / math.hypot(dx, dy) * aside

    def vane(u: float, side: int, share: float = 1) -> tuple[float, float]:
        """A point between the shaft and the edge. The barbs lean towards the tip."""
        width = (18 if side > 0 else -10.5) * math.sin(math.pi * u ** .72) ** .62 if 0 < u < 1 else 0
        return shaft(.25 + .75 * min(1, u + .12 * (1 - u) * share), width * share)

    def path(line: list[tuple[float, float]]) -> str:
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in line)

    back = [shaft(1 - .075 * index) for index in range(11)]
    edge = [vane(index / 24, 1) for index in range(1, 25)]
    split = [vane(.455, 1), vane(.448, 1, .45), vane(.482, 1, .97)]  # where two barbs came apart
    wide = path([shaft(.25), *edge[:10], *split, *edge[11:], *back]) + "Z"
    narrow = path([shaft(.25), *(vane(index / 24, -1) for index in range(1, 25)), *back]) + "Z"
    barbs = "".join(path([vane(u, 1, 0), vane(u, 1, .66)]) for u in (.2, .34, .58, .71))
    widths = [(t, 2.7 * (1 - t) ** .55 + .5) for t in (.085 + .0905 * index for index in range(11))]
    stem = path([(0, 0), *(shaft(t, -w) for t, w in widths), *(shaft(t, w) for t, w in reversed(widths))]) + "Z"
    return (
        f'<style>{css}</style><g transform="scale({88 / 140:.4f}) translate(7 72)" stroke-linecap="round">'
        f'<path class="{name}-ink" pathLength="1" d="{path(points)}" stroke="{book.accent}" stroke-width="3"/>'
        f'<path class="{name}-stop" d="M9 -6L13 -1.5L9 3L5 -1.5Z" fill="{book.accent}" stroke="none"/>'
        f'<g class="{name}"><g transform="scale(1.1)"><path d="{wide}{narrow}" stroke="{book.dark}" stroke-width="6"/>'
        f'<path d="{wide}" fill="{book.light}" stroke-width="2.4"/><path d="{barbs}" stroke-width="1.8" opacity=".9"/>'
        f'<path d="{narrow}" fill="{CREAM}" stroke-width="1.4"/><path d="{stem}" fill="{CREAM}" stroke="none"/>'
        f'<path d="M0 0L1.2 -9" stroke="{book.accent}" stroke-width="2.6"/></g></g></g>'
    )


def open_ring(book: Book, marks: str, gap: float) -> str:
    """The family ring of the banners, 88 in radius, with its degrees: open at each wind, where a mark sits."""
    def at(radius: float, angle: float) -> str:  # degrees clockwise from the top
        return f"{radius * math.sin(math.radians(angle)):.1f} {-radius * math.cos(math.radians(angle)):.1f}"

    def arcs(radius: float) -> str:
        return "".join(
            f"M{at(radius, wind + gap)}A{radius} {radius} 0 0 1 {at(radius, wind + 90 - gap)}" for wind in range(0, 360, 90)
        )

    ticks = "".join(f"M{at(127, angle)}L{at(122, angle)}" for angle in range(0, 360, 10) if angle % 90)
    return (
        f'<g transform="scale({88 / 140:.4f})" fill="none" stroke="{CREAM}" stroke-linecap="round">'
        f'<path d="{arcs(139)}" stroke-width="2.5" opacity=".9"/><path d="{arcs(127)}" stroke-width="1.2" opacity=".4"/>'
        f'<path d="{ticks}" stroke-width="1.2" opacity=".5"/><path d="{marks}" fill="{book.accent}" stroke="none"/></g>'
    )


def lozenges(book: Book) -> str:
    """The ring of the grammatica banner: the full stop of a broad pen at each wind."""
    marks = "M0 -149L6.5 -139L0 -129L-6.5 -139ZM149 0L139 6.5L129 0L139 -6.5ZM0 149L6.5 139L0 129L-6.5 139ZM-149 0L-139 6.5L-129 0L-139 -6.5Z"
    return open_ring(book, marks, 5.2)


def stars(book: Book) -> str:
    """The ring of the lapis banner: four stars, no two alike. The north one has eight rays and the south one is tall."""
    def star(x: float, y: float, high: float, wide: float, turn: float = 0) -> str:
        rays = []
        for index in range(8):
            radius = min(high, wide) * .34 if index % 2 else high if index % 4 == 0 else wide
            angle = math.radians(45 * index + turn)
            rays.append(f"{x + radius * math.sin(angle):.1f} {y - radius * math.cos(angle):.1f}")
        return f"M{'L'.join(rays)}Z"

    marks = star(0, -140, 15, 15) + star(0, -140, 8, 8, 45) + star(140, 0, 12, 12) + star(0, 140, 15, 8) + star(-140, 0, 10, 10)
    return open_ring(book, marks, 9.4)


def touchstone(book: Book, name: str = "touchstone", period: float = 12, start: float = .7, stop: float = 11.3,
               delay: float = 0) -> str:
    """The stone of the lapis banner: three streaks are rubbed on it. Two glitter, the third is gold.

    They are wiped off and rubbed on again between start and stop, in seconds of each period. The name keeps two
    timings apart in one image.
    """
    def at(moment: float) -> str:  # a share of the way from start to stop
        return f"{100 * (start + (stop - start) * moment) / period:.4g}%"

    css = drawing = ""
    for index, (path, colour, width, shown, begin) in enumerate((
        ("M-18.5 -17L16 -25", CREAM, 4.6, .75, .14), ("M-16 25.5L18.5 17.5", CREAM, 4.6, .5, .32), ("M-32 8L32 -8", book.accent, 8, 1, .5),
    )):
        css += (
            f"@keyframes {name}-{index}{{0%,{at(0)}{{stroke-dashoffset:0;opacity:{shown}}}{at(.06)}{{stroke-dashoffset:0;opacity:0}}"
            f"{at(.061)},{at(begin)}{{stroke-dashoffset:1.1;opacity:0}}{at(begin + .01)}{{stroke-dashoffset:.92;opacity:{shown}}}"
            f"{at(begin + .12)},100%{{stroke-dashoffset:0;opacity:{shown}}}}}"
            f".{name}-{index}{{stroke-dasharray:1 2;animation:{name}-{index} {period:g}s ease-in-out {delay:g}s infinite}}"
        )
        drawing += f'<path class="{name}-{index}" pathLength="1" d="{path}" stroke="{colour}" stroke-width="{width}" opacity="{shown}"/>'
    css += (  # the light behind the stone answers only to the gold
        f"@keyframes {name}{{0%,{at(0)}{{opacity:.6}}{at(.08)},{at(.5)}{{opacity:.1}}{at(.66)}{{opacity:1}}{at(.95)},100%{{opacity:.6}}}}"
        f".{name}{{animation:{name} {period:g}s ease-in-out {delay:g}s infinite}}"
    )
    return (
        f'<style>{css}</style><defs><radialGradient id="{name}-glow"><stop stop-color="{book.accent}" stop-opacity=".5"/>'
        f'<stop offset="1" stop-color="{book.accent}" stop-opacity="0"/></radialGradient></defs>'
        f'<g transform="scale({88 / 140:.4f})"><circle class="{name}" r="112" fill="url(#{name}-glow)" stroke="none" opacity=".6"/>'
        f'<circle r="104" stroke-width="1.6" opacity=".55"/><path d="M0 -104L104 0L0 104L-104 0Z" fill="{book.dark}" stroke-width="3"/>'
        '<path d="M-52 -52H52V52H-52ZM0 -104V-52M104 0H52M0 104V52M-104 0H-52" stroke-width="1.6" opacity=".45"/>'
        f'<circle r="52" fill="#0B0906" stroke-width="3"/><circle cy="-104" r="7" fill="{book.accent}" stroke="none"/>'
        f'<g fill="{CREAM}" stroke="none"><circle cx="104" r="6"/><circle cy="104" r="6"/><circle cx="-104" r="6"/></g>'
        f'<g stroke-linecap="round">{drawing}</g></g>'
    )


def cracked(book: Book, name: str) -> str:
    """The weakest link of the catena banner, on its side round 0,0: a join, not a book."""
    half = "M-25.5 -6.5H1L-3.5 -1.5L2.5 1L-2 6.5H-25.5A6.5 6.5 0 0 1 -25.5 -6.5Z"
    other = "M25.5 -6.5H1L-3.5 -1.5L2.5 1L-2 6.5H25.5A6.5 6.5 0 0 0 25.5 -6.5Z"
    return (
        f'<g fill="{book.accent}" stroke="{book.dark}" stroke-width="2" paint-order="stroke">'
        f'<path class="{name}-left" transform="translate(-4)" d="{half}"/><path class="{name}-right" transform="translate(4)" d="{other}"/></g>'
    )


def cracking(name: str, period: float, delay: float, snap: str, held: str, begin: str, end: str) -> str:
    """CSS for the weakest link: it strains until begin, snaps shut, holds, and opens again at the end."""
    return "".join(
        f"@keyframes {name}-{side}{{0%,{begin}{{transform:translate({4 * way}px)}}{snap}{{transform:translate({7 * way}px)}}"
        f"{held}{{transform:none}}{end},100%{{transform:translate({4 * way}px)}}}}"
        f".{name}-{side}{{animation:{name}-{side} {period:g}s ease-in-out {delay:g}s infinite}}"
        for side, way in (("left", -1), ("right", 1))
    )


def links(book: Book) -> str:
    """A piece of the chain, for the spine: two links, and the cracked join between them."""
    link = '<rect x="-36" y="-17" width="72" height="34" rx="17" transform="translate(0 {0}) rotate(90)" stroke="{1}" stroke-width="{2}"/>'
    return (
        f'<style>{cracking("links", 14, 0, "60%", "63%,86%", "50%", "94%")}</style><g transform="scale(.7)">'
        + "".join(link.format(y, CREAM, 10) + link.format(y, book.dark, 4.6) for y in (-46, 46))
        + f'<g transform="rotate(90)">{cracked(book, "links")}</g></g>'
    )


def chain(book: Book, name: str, period: float, start: float, stop: float, delay: float) -> str:
    """The catena banner, 88 in radius: a ring of seven links and the joins between them, round the sun of the alchemists.

    The chain turns from lead to gold, link by link, until the weakest join snaps shut. That happens between start and
    stop, in seconds of each period.
    """
    def at(moment: float) -> str:  # a share of the way from start to stop
        return f"{100 * (start + (stop - start) * moment) / period:.4g}%"

    def mixed(share: float) -> str:  # from lead to gold
        pairs = zip(bytes.fromhex("66757F"), bytes.fromhex(book.accent[1:]))
        return "#" + "".join(f"{round(lead + (gold - lead) * share):02X}" for lead, gold in pairs)

    step = 360 / 14
    css = cracking(name, period, delay, at(.66), f"{at(.69)},{at(.9)}", at(.56), at(1)) + (
        f"@keyframes {name}-gold{{0%,{at(.68)}{{opacity:0}}{at(.71)},{at(.9)}{{opacity:1}}{at(1)},100%{{opacity:0}}}}"
        f"@keyframes {name}-sun{{0%,{at(.68)}{{opacity:.4}}{at(.74)},{at(.9)}{{opacity:1}}{at(1)},100%{{opacity:.4}}}}"
        f".{name}-gold,.{name}-sun{{animation:{name}-gold {period:g}s ease-in-out {delay:g}s infinite}}.{name}-sun{{animation-name:{name}-sun}}"
    )
    faces = joins = ""
    for index in range(13):  # clockwise, beginning after the weakest join
        begin, colour = .02 + index * .04, mixed((index / 12) ** 1.25)
        css += (
            f"@keyframes {name}-{index}{{0%,{at(begin)}{{opacity:0}}{at(begin + .03)},{at(.68)}{{opacity:1}}{at(.72)},100%{{opacity:0}}}}"
            f".{name}-{index}{{animation:{name}-{index} {period:g}s linear {delay:g}s infinite}}"
        )
        place = f'<g transform="rotate({(6 + index) * step:.2f}) translate(0 -121)">'
        if index % 2:
            bar = '<rect x="-30" y="-4.5" width="60" height="9" rx="4.5"'
            joins += (
                f'{place}<rect x="-34" y="-8.5" width="68" height="17" rx="8.5" fill="{book.dark}"/>'
                f'<rect x="-32" y="-6.5" width="64" height="13" rx="6.5" fill="{CREAM}"/>{bar} fill="{book.dark}"/>'
                f'{bar} class="{name}-{index}" fill="{colour}" opacity="0"/>{bar} class="{name}-gold" fill="{book.accent}" opacity="0"/></g>'
            )
        else:
            link = '<rect x="-36" y="-17" width="72" height="34" rx="17"'
            faces += (
                f'{place}{link} stroke="{CREAM}" stroke-width="9.5"/>{link} stroke="{book.dark}" stroke-width="5.5"/>'
                f'{link} class="{name}-{index}" stroke="{colour}" stroke-width="5.5" opacity="0"/>'
                f'{link} class="{name}-gold" stroke="{book.accent}" stroke-width="5.5" opacity="0"/></g>'
            )

    def at_ray(radius: float, angle: float) -> str:
        return f"{radius * math.sin(math.radians(angle)):.1f} {-radius * math.cos(math.radians(angle)):.1f}"

    straight = "".join(f"M{at_ray(36, a - 9)}L{at_ray(70, a)}L{at_ray(36, a + 9)}" for a in range(0, 360, 45))
    wavy = "".join(f"M{at_ray(38, a)}C{at_ray(45, a + 9)} {at_ray(50, a - 9)} {at_ray(62, a)}" for a in (22.5 + 45 * n for n in range(8)))
    return (
        f'<style>{css}</style><defs><radialGradient id="{name}-glow"><stop stop-color="{book.accent}" stop-opacity=".5"/>'
        f'<stop offset="1" stop-color="{book.accent}" stop-opacity="0"/></radialGradient></defs>'
        f'<g transform="scale({88 / 140:.4f})" fill="none"><circle class="{name}-sun" r="100" fill="url(#{name}-glow)" opacity=".4"/>'
        f'<g stroke="{CREAM}" stroke-linecap="round" stroke-linejoin="round"><circle r="88" stroke-width="1.2" opacity=".4"/>'
        f'<path d="{straight}" stroke-width="2.2"/><path d="{wavy}" stroke="{book.accent}" stroke-width="2.8"/>'
        f'<circle r="28" fill="{book.dark}" stroke-width="3"/></g><circle r="7" fill="{book.accent}"/>'
        f'{faces}<g stroke="none">{joins}</g><g transform="rotate({5 * step:.2f}) translate(0 -121)">{cracked(book, name)}</g></g>'
    )


def key(book: Book, name: str = "key", period: float = 10, start: float = .8, stop: float = 9.2,
        delay: float = 0) -> str:
    """The key of the clavis banner: it enters the keyhole, turns, lights it up and leaves again.

    It moves between start and stop, in seconds of each period. The name keeps two timings apart in one image.
    """
    def at(*moments: float) -> str:  # each a share of the way from start to stop
        return ",".join(f"{100 * (start + (stop - start) * moment) / period:.4g}%" for moment in moments)

    def petals(shape: str, turn: int, width: float) -> str:
        return "".join(
            f'<path transform="rotate({turn + index * 72})" d="{shape}" stroke="{book.light}" stroke-width="{width:g}"/>'
            for index in range(5)
        )

    rose = (
        f'<g transform="translate(0 -69) scale(.9)" fill="{book.accent}">'
        f'<circle r="42" fill="none" stroke="{book.light}" stroke-width="1.8" opacity=".6"/>'
        + "".join(f'<path transform="rotate({36 + index * 72})" d="M0 -22L-4 -31L0 -38L4 -31Z" fill="{book.light}"/>' for index in range(5))
        + petals("M0 -7C-9 -12 -21 -20 -17 -29C-13 -37 -4 -36 0 -31C4 -36 13 -37 17 -29C21 -20 9 -12 0 -7Z", 0, 2.6)
        + petals("M0 -4C-5 -7 -10 -11 -8 -16C-6 -20 -2 -19 0 -17C2 -19 6 -20 8 -16C10 -11 5 -7 0 -4Z", 36, 2.2)
        + f'<circle r="5" fill="{book.light}"/></g>'
    )
    # The key turns about its own shaft, which is x = 0.
    return (
        f"<style>@keyframes {name}{{0%,{at(0, 1)},100%{{transform:none}}{at(.21, .26, .79, .83)}{{transform:translateY(32px)}}"
        f"{at(.4, .64)}{{transform:translateY(32px) scaleX(-1)}}}}"
        f"@keyframes {name}-light{{0%,{at(.26, .81)},100%{{opacity:.35}}{at(.4, .64)}{{opacity:1}}}}"
        f".{name}{{animation:{name} {period:g}s ease-in-out {delay:g}s infinite}}"
        f".{name}-light{{animation:{name}-light {period:g}s ease-in-out {delay:g}s infinite}}</style>"
        f'<defs><radialGradient id="{name}-glow"><stop stop-color="{book.accent}" stop-opacity=".5"/>'
        f'<stop offset="1" stop-color="{book.accent}" stop-opacity="0"/></radialGradient></defs>'
        f'<g transform="scale({88 / 140:.4f})" stroke="none">'
        f'<circle class="{name}-light" cy="132" r="44" fill="url(#{name}-glow)" opacity=".6"/>'
        f'<path d="M0 112A13 13 0 0 1 7.5 135.6L13 158H-13L-7.5 135.6A13 13 0 0 1 0 112Z" fill="{book.dark}" '
        f'stroke="{book.accent}" stroke-width="2.8"/>'
        f'<g class="{name}"><g fill="{CREAM}"><path d="M-5 -28H5V88A5 5 0 0 1 -5 88ZM-10 -28H10L6 -16H-6Z"/>'
        '<rect x="-14" y="-17" width="28" height="7" rx="3.5"/><rect x="-10" y="-7" width="20" height="5" rx="2.5"/>'
        '<rect x="-10" y="30" width="20" height="5" rx="2.5"/><path d="M4 43H35V58H25V53H17V71H25V66H35V81H4Z"/></g>'
        f'<circle cy="-69" r="43" fill="{book.accent}" stroke="{CREAM}" stroke-width="5"/>{rose}</g></g>'
    )


def door(book: Book) -> str:
    """The ring of the clavis banner, 88 in radius: closed everywhere but at the keyhole."""
    return (
        f'<g transform="scale({88 / 140:.4f})" fill="none" stroke="{CREAM}">'
        '<path d="M-33.9 135.8A140 140 0 1 1 33.9 135.8" stroke-width="2.5" opacity=".9"/>'
        '<path d="M-34.2 123.3A128 128 0 1 1 34.2 123.3" stroke-width="1.2" opacity=".45"/></g>'
    )


def forget_me_not(book: Book) -> str:
    """Five petals, one of which is letting go."""
    petal = "M0 -10C-20 -22 -17 -50 0 -50C17 -50 20 -22 0 -10Z"
    return (
        "".join(f'<path d="{petal}" transform="rotate({index * 72})"/>' for index in (0, 1, 3, 4))
        + f'<g class="swim"><path d="{petal}" transform="translate(9 13) rotate(152)" stroke="{book.accent}" stroke-dasharray="5 5"/></g>'
        f'<circle r="8" fill="{book.accent}" stroke="none"/>'
    )


def hammer(book: Book, name: str = "hammer", period: float = 12, start: float = .7, stop: float = 11.3,
           delay: float = 0) -> str:
    """The hammer of the malleus banner: three knocks, and the sigil of the agent below it shows its horns.

    It knocks between start and stop, in seconds of each period. The name keeps two timings apart in one image.
    """
    def at(moment: float) -> str:  # a share of the way from start to stop
        return f"{100 * (start + (stop - start) * moment) / period:.4g}%"

    knocks = (.05, .2, .35)
    lifts = "".join(
        f"{at(knock - .015)}{{transform:translateY(-16px);animation-timing-function:ease-in}}"
        f"{at(knock)}{{transform:none;animation-timing-function:ease-out}}"
        for knock in knocks
    )
    css = (
        f"@keyframes {name}{{0%,{at(0)}{{transform:translateY(-12px)}}{lifts}{at(.48)},100%{{transform:translateY(-12px)}}}}"
        f"@keyframes {name}-glow{{0%,{at(.04)}{{opacity:0}}"
        + "".join(f"{at(knock)}{{opacity:1}}{at(knock + .12)}{{opacity:.4}}" for knock in knocks)
        + f"{at(.9)}{{opacity:.6}}{at(1)},100%{{opacity:0}}}}"
        f".{name}{{animation:{name} {period:g}s linear {delay:g}s infinite}}"
        f".{name}-glow{{animation:{name}-glow {period:g}s linear {delay:g}s infinite}}"
    )
    strokes = (  # what each knock brings out: the loop of an agent, the mind inside it, the horns
        ("M20 21A29 29 0 1 1 -20 21", "M-30 21L-19 20L-18 31"),
        ("M0 27L15 53H-15Z", "M0 42V45", "M0 71V83", "M-9 78H9"),
        ("M0 27V12", "M-18 2C-16 16 16 16 18 2"),
    )
    sigil = ""
    for index, (knock, paths) in enumerate(zip(knocks, strokes), 1):
        css += (
            f"@keyframes {name}-{index}{{0%,{at(knock)}{{stroke-dashoffset:1.1;opacity:0}}{at(knock + .002)}{{stroke-dashoffset:1;opacity:1}}"
            f"{at(knock + .12)},{at(.9)}{{stroke-dashoffset:0;opacity:1}}{at(1)},100%{{stroke-dashoffset:0;opacity:0}}}}"
            f".{name}-{index}{{stroke-dasharray:1 1.2;animation:{name}-{index} {period:g}s linear {delay:g}s infinite}}"
        )
        sigil += "".join(f'<path class="{name}-{index}" pathLength="1" d="{path}"/>' for path in paths)
    wrap = "".join(f"M-5.5 {y}L5.5 {y + 8}M5.5 {y}L-5.5 {y + 8}" for y in range(-42, -11, 10))
    knot = "".join(
        f'<path transform="rotate({turn} 0 20.5)" d="M0 9.5C-10 15 -10 26 0 31.5C10 26 10 15 0 9.5Z"/>' for turn in (0, 60, 120)
    )
    return (
        f"<style>{css}</style>"
        f'<defs><radialGradient id="{name}-ember"><stop stop-color="{book.accent}" stop-opacity=".6"/>'
        f'<stop offset="1" stop-color="{book.accent}" stop-opacity="0"/></radialGradient></defs>'
        f'<g transform="scale({1.1 * 88 / 140:.4f}) translate(0 -1)">'
        f'<path d="M-57 -80A17 17 0 1 0 -57 -48A20 20 0 0 1 -57 -80ZM57 -80A17 17 0 1 1 57 -48A20 20 0 0 0 57 -80Z" '
        f'fill="{CREAM}" stroke="none" opacity=".8"/>'
        f'<circle class="{name}-glow" cy="40" r="72" fill="url(#{name}-ember)" stroke="none" opacity=".6"/>'
        f'<g transform="translate(0 24)" stroke="{book.accent}" stroke-width="2.7" stroke-linecap="round">{sigil}</g>'
        f'<g transform="translate(0 -42)"><g class="{name}"><g transform="translate(0 12)">'
        f'<path d="M-5.5 -46H5.5V0H-5.5Z" fill="{book.dark}" stroke-width="2"/><path d="{wrap}" stroke-width="1.1" opacity=".75"/>'
        f'<path d="M-10 -46H10" stroke-width="3" stroke-linecap="round"/><circle cy="-54" r="6.5" fill="{book.dark}" stroke-width="2"/>'
        f'<circle cy="-54" r="2.4" fill="{book.accent}" stroke="none"/>'
        f'<path d="M-10 0H10L17 9L46 5Q52 20 46 35L16 38L0 52L-16 38L-46 35Q-52 20 -46 5L-17 9Z" fill="{book.dark}" stroke-width="2.6"/>'
        '<path d="M-17 23C-22 15 -34 14 -34 21C-34 27 -26 27 -26 22M17 23C22 15 34 14 34 21C34 27 26 27 26 22" '
        'stroke-width="1.5" stroke-linecap="round"/>'
        f'<g stroke="{book.accent}" stroke-width="1.7">{knot}</g></g></g></g></g>'
    )


def ward(book: Book) -> str:
    """The ring of the malleus banner, 88 in radius: closed, with a star at each quarter."""
    ticks = "".join(
        f"M{131 * math.sin(a):.1f} {-131 * math.cos(a):.1f}L{135 * math.sin(a):.1f} {-135 * math.cos(a):.1f}"
        for a in (math.radians(angle) for angle in range(0, 360, 10)) if abs(math.sin(2 * a)) > .01
    )
    stars = "".join(
        f'<path transform="rotate({turn}) translate(0 -138)" d="M0 -13Q0 0 13 0Q0 0 0 13Q0 0 -13 0Q0 0 0 -13Z"/>'
        for turn in range(0, 360, 90)
    )
    return (
        f'<g transform="scale({88 / 140:.4f})" fill="none" stroke="{CREAM}"><circle r="138" stroke-width="2.5" opacity=".9"/>'
        f'<circle r="127" stroke-width="1.2" opacity=".45"/><path d="{ticks}" stroke-width="1.2" opacity=".5"/>'
        f'<g fill="{book.accent}" stroke="{book.light}" stroke-width="1.5">{stars}</g></g>'
    )


def mirror(book: Book) -> str:
    """A hand mirror that shows a trace."""
    return (
        '<ellipse cy="-20" rx="33" ry="39"/><ellipse cy="-20" rx="25" ry="31"/><path d="M-5 19L-7 56Q0 63 7 56L5 19"/>'
        f'<path d="M-15 -34H3V-20H-7V-6H13" stroke="{book.accent}"/>'
        f'<g fill="{book.accent}" stroke="none"><circle cx="-15" cy="-34" r="4"/><circle class="blink" cx="13" cy="-6" r="4"/></g>'
    )


def scales(book: Book) -> str:
    pan = "M{0} -30L{1} 14H{2}Z M{1} 14Q{0} 34 {2} 14"
    return (
        '<path d="M0 -46V50M-22 52H22"/><circle cy="-51" r="5"/>'
        '<g class="sway" style="transform-origin:0 -34px"><path d="M-40 -30Q-20 -40 0 -34Q20 -40 40 -30"/>'
        f'<path d="{pan.format(-40, -56, -24)}{pan.format(40, 24, 56)}"/>'
        f'<circle cx="-40" cy="7" r="6" fill="{book.accent}" stroke="none"/></g>'
    )


def tear(book: Book, name: str = "tear", period: float = 16, start: float = .6, stop: float = 15.4,
         delay: float = 0) -> str:
    """The tear of the liber banner: it fills, falls into rings on the water, and drains, but never quite.

    It fills and drains between start and stop, in seconds of each period. The name keeps two timings apart in one image.
    """
    def at(moment: float) -> str:  # a share of the way from start to stop
        return f"{100 * (start + (stop - start) * moment) / period:.4g}%"

    drop = "M0 -78C12 -44 36 -24 36 6A36 36 0 0 1 -36 6C-36 -24 -12 -44 0 -78Z"
    wave = "M-72 0" + "q9 -3.2 18 0q9 3.2 18 0" * 4
    css = (
        f"@keyframes {name}{{0%,{at(0)},{at(1)},100%{{transform:translateY(30px)}}{at(.4)},{at(.6)}{{transform:translateY(-14px)}}}}"
        f"@keyframes {name}-slosh{{to{{transform:translateX(36px)}}}}"
        f".{name}{{animation:{name} {period:g}s ease-in-out {delay:g}s infinite}}.{name}-slosh{{animation:{name}-slosh 4s linear infinite}}"
    )
    ripples = ""
    for index, (rx, ry, width, shown) in enumerate(((26, 5, 2.4, .8), (48, 10, 1.8, .5), (70, 15, 1.5, .3))):
        begin = .4 + index * .06
        css += (
            f"@keyframes {name}-{index}{{0%,{at(begin)},{at(begin + .24)},100%{{transform:none;opacity:{shown}}}"
            f"{at(begin + .06)}{{transform:scale(1.07);opacity:1}}}}"
            f".{name}-{index}{{animation:{name}-{index} {period:g}s ease-in-out {delay:g}s infinite}}"
        )
        ripples += f'<ellipse class="{name}-{index}" rx="{rx}" ry="{ry}" stroke-width="{width}" opacity="{shown}"/>'
    return (
        f'<style>{css}</style><defs><clipPath id="{name}-drop"><path d="{drop}"/></clipPath>'
        f'<radialGradient id="{name}-glow"><stop stop-color="{book.accent}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{book.accent}" stop-opacity="0"/></radialGradient></defs>'
        f'<g transform="scale({88 / 140:.4f})"><circle r="86" fill="url(#{name}-glow)" stroke="none"/>'
        f'<path d="M-74 -50H74L0 78Z" stroke-width="1.8" opacity=".55"/><g transform="translate(0 62)">{ripples}</g>'
        f'<path d="M-74 -50h.01M74 -50h.01" stroke-width="6" stroke-linecap="round"/>'
        f'<path d="{drop}" fill="{book.light}" stroke="none"/>'
        f'<g clip-path="url(#{name}-drop)"><g class="{name}"><g class="{name}-slosh" stroke="{book.accent}" stroke-width="2">'
        f'<path d="{wave}V90H-72Z" fill="{book.accent}" fill-opacity=".6" stroke="none"/><path d="{wave}"/></g>'
        f'<g fill="{book.accent}" stroke="none"><circle cx="-10" cy="16" r="2.8"/><circle cx="10" cy="24" r="3.5"/></g></g></g>'
        f'<path d="{drop}" stroke-width="3"/><path d="M-25 -10A44 44 0 0 1 -13 -32" stroke-width="3" stroke-linecap="round" opacity=".6"/></g>'
    )


def rosary(book: Book) -> str:
    """The ring of the liber banner, 88 in radius: five tens of beads with a large one to count each, and a tassel."""
    def at(radius: float, angle: float) -> str:  # degrees clockwise from the bottom
        return f"{-radius * math.sin(math.radians(angle)):.1f} {radius * math.cos(math.radians(angle)):.1f}"

    small = "".join(
        f"M{at(108, ten * 72 + 11 + index * 50 / 9)}h.01" for ten in range(5) for index in range(10)
    )
    large = "".join(f"M{at(108, ten * 72)}h.01" for ten in range(5))
    drops = "".join(
        f'<path transform="rotate({turn})" d="M0 -149C2.5 -142 8 -138 8 -131A8 8 0 0 1 -8 -131C-8 -138 -2.5 -142 0 -149Z"/>'
        for turn in (0, 90, 270)
    )
    return (
        f'<g transform="scale({88 / 140:.4f})" fill="none" stroke="{CREAM}" stroke-linecap="round">'
        f'<path d="M{at(134, 11)}A134 134 0 1 1 {at(134, -11)}" stroke-width="2.5" opacity=".9"/>'
        f'<path d="M{at(126, 11)}A126 126 0 1 1 {at(126, -11)}" stroke-width="1.2" opacity=".35"/>'
        f'<circle r="108" stroke-width="1.2" opacity=".35"/><path d="{small}" stroke-width="6" opacity=".85"/>'
        f'<path d="{large}" stroke="{book.accent}" stroke-width="11"/>'
        f'<g fill="{book.accent}" stroke="{book.light}" stroke-width="2.5">{drops}</g>'
        '<g class="sway" style="transform-origin:0 108px"><path d="M0 113V124M-3 133L-9 157M-1 133L-2.7 159M1 133L2.7 159M3 133L9 157" '
        f'stroke-width="1.8"/><path d="M-4.5 124H4.5L3 132H-3Z" fill="{book.accent}" stroke="none"/></g></g>'
    )


def assembly(book: Book) -> str:
    """Hooded figures round a table, and the one who could have done it alone."""
    hood = "M-12 14V0C-12 -12 -5 -17 0 -21C5 -17 12 -12 12 0V14Z"
    ring = "".join(
        f'<path d="{hood}" transform="translate({44 * math.sin(a):.1f} {-44 * math.cos(a):.1f}) scale(.82)"/>'
        for a in (index * math.tau / 7 for index in range(7))
    )
    return f'{ring}<path class="breathe" d="{hood}" fill="{book.accent}" stroke="none"/>'


def neumes(book: Book) -> str:
    """Square notes on a stave of four lines. One of them holds."""
    notes = "".join(f"M{x} {y - 6}h11v12h-11Z" for x, y in ((-46, 15), (-28, 0), (-10, -15), (26, 0)))
    return (
        '<path d="M-56 -30H56M-56 -10H56M-56 10H56M-56 30H56" stroke-width="1.6" opacity=".7"/>'
        f'<path d="{notes}" fill="{CREAM}" stroke="none"/>'
        f'<path class="pulse" d="M8 -21h11v12h-11Z" fill="{book.accent}" stroke="none" style="transform-origin:13px -15px"/>'
        '<path d="M37 0V26" stroke-width="2"/>'
    )


def pressed(book: Book) -> str:
    """A leaf taped to its sheet, roots and all."""
    return (
        '<path d="M0 22C-34 4 -28 -36 0 -60C28 -36 34 4 0 22Z"/>'
        '<path d="M0 -46V30M0 8L-18 -8M0 8L18 -8M0 -12L-17 -26M0 -12L17 -26"/>'
        f'<path d="M0 28Q-4 42 -24 48M0 28Q-2 46 -8 60M0 28Q3 46 11 60M0 28Q6 40 26 46" stroke="{book.accent}" stroke-linecap="round"/>'
        f'<path d="M-13 27L13 19" stroke="{book.accent}" stroke-width="7" opacity=".6"/>'
    )


def runes(book: Book) -> str:
    """A standing stone with three runes: ansuz, raido, sowilo."""
    return (
        '<path d="M-40 56L-44 -18C-42 -46 -20 -60 2 -58C28 -56 42 -38 42 -14L38 56Z"/>'
        f'<path d="M-26 28V-26L-14 -14M-26 -8L-14 4M-5 28V-26L8 -14L-5 -2L9 28M20 -26V-4L30 6V28" stroke="{book.accent}" '
        'stroke-width="3.4" stroke-linecap="round"/><path d="M-54 56H54"/>'
    )


OGHAM = {  # the letters in the title of acta: on which side of the line their notches are, and how many
    "a": ("across", 1), "c": ("above", 4), "t": ("above", 3), "g": ("slanted", 2), "e": ("across", 4), "n": ("below", 5),
    "i": ("across", 5), "u": ("across", 3), "m": ("slanted", 1),
}


def ogham_ring(book: Book) -> str:
    """The ring of the acta banner: its title in ogham, clockwise from the feather mark that opens a text."""
    notches, place = [], 0.
    for word in (book.first, book.second):
        for letter in word.lower():
            side, count = OGHAM[letter]
            notches += [(place + index, side) for index in range(count)]
            place += count - 1 + 2.3
        place += .3
    last = notches[-1][0]

    def at(radius: float, angle: float) -> str:
        return f"{radius * math.sin(angle):.1f} {-radius * math.cos(angle):.1f}"

    marks = ""
    for place, side in notches:
        angle = math.radians(17 + 326 * place / last)
        inner, outer, slant = {"below": (-10, 0, 0), "above": (0, 10, 0), "slanted": (-10, 10, .028), "across": (-6, 6, 0)}[side]
        marks += f"M{at(138 + inner, angle - slant)}L{at(138 + outer, angle + slant)}"
    gap = math.radians(7)
    return (
        f'<g transform="scale({88 / 140:.4f})" fill="none" stroke="{CREAM}" stroke-linecap="round">'
        f'<path d="M{at(138, gap)}A138 138 0 1 1 {at(138, -gap)}" stroke="{book.accent}" stroke-width="2.8"/>'
        f'<path d="{marks}" stroke-width="2.8"/>'
        f'<path d="M-5 -148L5 -138L-5 -128" stroke="{book.accent}" stroke-width="5" stroke-linejoin="round"/></g>'
    )


def scroll(book: Book, name: str = "scroll", period: float = 12, start: float = .7, stop: float = 11.3,
           delay: float = 0) -> str:
    """The scroll of the acta banner: a line for each step, with the same mark in front, and a bar over what was read.

    The lines are cleared and written again between start and stop, in seconds of each period. The name keeps two
    timings apart in one image.
    """
    def at(moment: float) -> str:  # a share of the way from start to stop
        return f"{100 * (start + (stop - start) * moment) / period:.4g}%"

    css = f".{name}{{animation:{period:g}s linear {delay:g}s infinite}}.{name}-bar{{transform-box:fill-box;transform-origin:0 50%}}"
    lines = ""
    for index, (kept, hidden) in enumerate(((14, 40), (24, 26), (10, 44), (30, 16), (22, 30))):
        y, begin = -52 + 26 * index, .1 + .15 * index
        css += (
            f"@keyframes {name}-{index}{{0%,{at(0)}{{opacity:1}}{at(.06)},{at(begin)}{{opacity:0}}{at(begin + .04)},100%{{opacity:1}}}}"
            f"@keyframes {name}-bar-{index}{{0%,{at(.06)}{{transform:none}}{at(.061)},{at(begin + .07)}{{transform:scaleX(0)}}"
            f"{at(begin + .14)},100%{{transform:none}}}}"
        )
        lines += (
            f'<g class="{name}" style="animation-name:{name}-{index}"><path d="M-44 {y - 6}l6 6l-6 6" stroke="{book.accent}" stroke-width="4"/>'
            f'<path d="M-32 {y}h{kept + hidden}" stroke-width="3"/><rect class="{name} {name}-bar" style="animation-name:{name}-bar-{index}" '
            f'x="{kept - 28}" y="{y - 8}" width="{hidden}" height="16" rx="2" fill="{CREAM}" stroke="none"/></g>'
        )
    rollers = "".join(
        f'<rect x="-64" y="{y}" width="128" height="17" rx="6" fill="{book.dark}" stroke-width="3"/>'
        f'<path d="M-72 {y + 8.5}h.01M72 {y + 8.5}h.01" stroke="{book.accent}" stroke-width="10"/>' for y in (-92, 75)
    )
    return (
        f'<style>{css}</style><g transform="scale(.66)" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M-55 -76H55V76H-55Z" fill="{book.dark}" stroke-width="3"/>{lines}{rollers}</g>'
    )


EMBLEMS = {f.__name__: f for f in (
    eye, pangolin, tracks, spectrum, plant, jellyfish, flask, devil, quill, key, forget_me_not, hammer, mirror, scales,
    tear, assembly, neumes, pressed, runes, touchstone, links, scroll,
)}


# ------------------------------------------------------------------ bands: the raised cords across a spine

# One repeat of the gilt pattern on each book's bands, echoing its emblem: the drawing (the width of
# a repeat is 2h) and how wide a repeat would like to be. Lines are stroked, "fill" shapes are solid.
# Few, wide repeats of one simple shape: on a shelf full of books, anything denser turns into noise.
MOTIFS = {
    "eye": (26, lambda h: (f"M{-h:.2f} 3.5L0 -3.5L{h:.2f} 3.5", "")),
    "pangolin": (20, lambda h: (f"M{-h:.2f} -3Q{-h:.2f} 3.5 0 3.5Q{h:.2f} 3.5 {h:.2f} -3", "")),
    "tracks": (26, lambda h: ("", "M1.6 -4A4 4 0 1 0 4 1.4A3.4 3.4 0 0 1 1.6 -4Z")),
    "spectrum": (27, lambda h: (f"M{-h:.2f} 0Q{-h / 2:.2f} -7 0 0T{h:.2f} 0", "")),
    "plant": (34, lambda h: (
        f"M{-h:.2f} 0Q{-h / 2:.2f} -4 0 0T{h:.2f} 0",
        f"M{-h / 2:.2f} -2q.4 5 5 6.6q.6 -5 -5 -6.6ZM{h / 2:.2f} 2q.4 -5 5 -6.6q.6 5 -5 6.6Z")),
    "jellyfish": (21, lambda h: (f"M{-h:.2f} 3.5Q{-h:.2f} -3.5 0 -3.5T{h:.2f} 3.5", "")),
    "flask": (20, lambda h: ("M3 0A3 3 0 1 0 -3 0A3 3 0 1 0 3 0", "")),
    "devil": (22, lambda h: ("M-5 -3.5Q-5 3 0 3Q5 3 5 -3.5", "")),
    "quill": (16, lambda h: ("M-3 3.5L3 -3.5", "")),
    "key": (22, lambda h: ("", "M0 -4L4 0L0 4L-4 0Z")),
    "forget_me_not": (27, lambda h: (f"M{-h:.2f} 0Q{-h / 2:.2f} -7 0 0T{h:.2f} 0M{-h:.2f} 0Q{-h / 2:.2f} 7 0 0T{h:.2f} 0", "")),
    "hammer": (24, lambda h: (f"M{-h:.2f} 3H{-h / 2:.2f}V-3H{h / 2:.2f}V3H{h:.2f}", "")),
    "mirror": (24, lambda h: ("M7 0A7 3.5 0 1 0 -7 0A7 3.5 0 1 0 7 0", "")),
    "scales": (22, lambda h: ("M-5 -3H5L0 3.5Z", "")),
    "tear": (18, lambda h: (f"M{-h:.2f} 0H{h:.2f}", "M3 0A3 3 0 1 0 -3 0A3 3 0 1 0 3 0Z")),
    "assembly": (18, lambda h: ("M-4 4V0Q-4 -4 0 -4Q4 -4 4 0V4", "")),
    "neumes": (24, lambda h: (f"M{-h:.2f} 0H{h:.2f}", "M-2.5 -5h5v5h-5Z")),
    "pressed": (24, lambda h: ("", "M-7 0Q0 -6 7 0Q0 6 -7 0Z")),
    "runes": (18, lambda h: ("M-2 4V-4L3 0", "")),
    "touchstone": (22, lambda h: ("", "M0 -5L1.4 -1.4L5 0L1.4 1.4L0 5L-1.4 1.4L-5 0L-1.4 -1.4Z")),
    "links": (24, lambda h: (f"M{-h:.2f} 0H{-h + 5:.2f}M{h - 5:.2f} 0H{h:.2f}M-3.5 -3.5H3.5A3.5 3.5 0 0 1 3.5 3.5H-3.5A3.5 3.5 0 0 1 -3.5 -3.5Z", "")),
    "scroll": (26, lambda h: ("M-8 -3.5L-4.5 0L-8 3.5", "M-1 -3H8V3H-1Z")),
}
BAND = 21  # height of a band


def bands(book: Book, width: float, tops: tuple[float, ...]) -> str:
    """Raised bands: rounded like the spine, lit from above, with a faded gilt pattern between two lines."""
    wish, motif = MOTIFS[book.emblem]
    count = max(1, round(width / wish))
    half = width / count / 2
    lines, solids = motif(half)
    repeats = "".join(
        f'<g transform="translate({half * (2 * index + 1):.2f} {BAND / 2})">'
        + (f'<path d="{lines}"/>' if lines else "")
        + (f'<path d="{solids}" fill="{book.accent}" stroke="none"/>' if solids else "") + "</g>"
        for index in range(count)
    )
    name = f"band-{book.key}-{width:g}"
    across = f'<rect width="{width:g}" height="{BAND}"'
    return (
        f'<defs><linearGradient id="{name}"><stop stop-color="{book.dark}"/><stop offset=".4" stop-color="{book.light}"/>'
        f'<stop offset="1" stop-color="{book.dark}"/></linearGradient>'
        f'<linearGradient id="{name}-lit" x2="0" y2="1"><stop stop-color="#FFF" stop-opacity=".2"/><stop offset=".45" stop-color="#FFF" stop-opacity=".05"/>'
        f'<stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient>'
        f'<clipPath id="{name}-edge">{across}/></clipPath></defs>'
    ) + "".join(
        f'<g transform="translate(0 {top:g})"><path d="M0 {BAND}h{width:g}v4h{-width:g}Z" fill="#000" opacity=".35"/>'
        f'{across} fill="url(#{name})"/>{across} fill="url(#{name}-lit)"/>'
        f'<g fill="none" stroke="{book.accent}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" opacity=".7" '
        f'clip-path="url(#{name}-edge)">{repeats}</g>'
        f'<path d="M0 .6H{width:g}M0 {BAND - .6}H{width:g}" stroke="{book.accent}" stroke-width="1.2" opacity=".7"/></g>'
        for top in tops
    )


# ------------------------------------------------------------------ covers

def lettering(book: Book) -> str:
    room = WIDTH - SPINE - 40
    if book.one_word:
        size = min(36, room / grimoire.width(title(book), 1, "display"))
        return grimoire.heading(CENTRE, 306, book.first, CREAM, size, anchor="middle",
                                second=book.second, second_fill=book.accent)
    size = min(30, room / max(grimoire.width(line, 1, "display") for line in (book.first, book.second)))
    return (
        grimoire.heading(CENTRE, 284, book.first, CREAM, size, anchor="middle")
        + grimoire.heading(CENTRE, 284 + size * 1.25, book.second, book.accent, size, anchor="middle")
    )


def title(book: Book) -> str:
    return f"{book.first}{'' if book.one_word else ' '}{book.second}"


def tagline(book: Book, x: float, y: float, size: float) -> str:
    before, word, after = book.tagline
    return (
        f'<text x="{x:g}" y="{y:g}" fill="{CREAM}" font-family="{grimoire.TEXT}" font-size="{size:g}" text-anchor="middle">'
        f'{esc(before)}<tspan fill="{book.accent}" font-style="italic">{esc(word)}</tspan>{esc(after)}</text>'
    )


def svg(width: float, height: float, label: str, css: str, body: str, *,
        left: float = 0, top: float = 0, fit: str = "", shown: tuple[int, int] | None = None) -> str:
    shown = shown or (width, height)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{shown[0]}" height="{shown[1]}" '
        f'viewBox="{left:.8g} {top:g} {width:.8g} {height:g}"{fit} role="img" aria-label="{esc(label)}">'
        f'<title>{esc(label)}</title><style>{css}</style>{body}</svg>'
    )


BOOK_CSS = grimoire.font_css("display", "text", "text-italic") + CSS


def cover(book: Book) -> str:
    corners = "".join(
        f'<path d="M0 22V0H22M5 16A11 11 0 0 0 16 5" transform="translate({x} {y}) scale({sx} {sy})"/>'
        for x, y, sx, sy in (
            (SPINE + 14, 16, 1, 1), (WIDTH - 20, 16, -1, 1),
            (SPINE + 14, HEIGHT - 24, 1, -1), (WIDTH - 20, HEIGHT - 24, -1, -1),
        )
    )
    dial = (
        loop_dial(88, book) if book.looped else jury(book) if book.horned else door(book) if book.locked
        else rosary(book) if book.beaded else ward(book) if book.warded else stars(book) if book.starred
        else lozenges(book) if book.stopped else ogham_ring(book) if book.logged else grimoire.ring(88, CREAM, book.accent)
    )
    # On the stand these have to finish while the cover faces us, so they keep time with the turning books.
    emblem = EMBLEMS[book.emblem](book)
    if book.emblem in ("key", "hammer", "tear", "quill", "touchstone", "scroll"):
        emblem = EMBLEMS[book.emblem](book, f"cover-{book.emblem}", TURN, 1.4, 5.2, -LEAD)
    if book.chained:  # the chain is the ring, and holds the sun
        dial, emblem = chain(book, "cover-chain", TURN, 1.4, 5.2, -LEAD), ""
    return (
        f'<defs><radialGradient id="cover-{book.key}" cx=".5" cy=".36" r=".75"><stop stop-color="{book.light}"/>'
        f'<stop offset="1" stop-color="{book.dark}"/></radialGradient></defs>'
        # page block peeking out behind the cover
        f'<rect x="8" y="6" width="{WIDTH - 9}" height="{HEIGHT - 7}" rx="6" fill="#D9CBA8"/>'
        f'<path d="M12 {HEIGHT - 5}H{WIDTH - 4}M{WIDTH - 4.5} 12V{HEIGHT - 6}" stroke="#A8976F" stroke-width="1" fill="none"/>'
        f'<rect width="{WIDTH - 6}" height="{HEIGHT - 8}" rx="7" fill="url(#cover-{book.key})"/>'
        f'<path d="M7 0H{SPINE}V{HEIGHT - 8}H7A7 7 0 0 1 0 {HEIGHT - 15}V7A7 7 0 0 1 7 0Z" fill="{book.dark}"/>'
        + bands(book, SPINE, (44, HEIGHT - 8 - 44 - BAND)) +
        f'<g fill="none" stroke="{book.accent}" stroke-width="1.3" opacity=".85">{corners}</g>'
        f'<g transform="translate({CENTRE:g} 138)">{dial}'
        f'<g fill="none" stroke="{CREAM}" stroke-width="1.6" stroke-linejoin="round">{emblem}</g></g>'
        + lettering(book) + tagline(book, CENTRE, 366, 18)
    )


def label(book: Book) -> str:
    return f"{title(book)}. {''.join(book.tagline)}{'' if book.url else ' Not available yet.'}"


# ------------------------------------------------------------------ spines and the turning book

def spine_lines(book: Book) -> tuple[bool, float]:
    """Whether the title fits on one line of the spine, and its type size."""
    def fit(largest: float, *lines: str) -> float:
        return min(largest, 250 / max(grimoire.width(line, 1, "display") for line in lines))

    single = fit(28, title(book))
    if book.one_word or single >= 21:
        return True, single
    return False, fit(25, book.first, book.second)


def spine(book: Book) -> str:
    """The back of a book, SPINE_HEIGHT tall: emblem at the head, title and tagline reading downwards."""
    width, middle = book.thick, 253
    single, size = spine_lines(book)
    if single:
        lines = grimoire.heading(
            middle, 0, book.first + ("" if book.one_word else " "), CREAM, size, anchor="middle",
            second=book.second, second_fill=book.accent,
        ) + tagline(book, middle, 25, 18.5)
    else:
        lines = (
            grimoire.heading(middle, -17, book.first, CREAM, size, anchor="middle")
            + grimoire.heading(middle, 12, book.second, book.accent, size, anchor="middle")
            + tagline(book, middle, 37, 18.5)
        )
    emblem = EMBLEMS[book.emblem](book)
    if book.looped:
        emblem = f'{loop(58, book, .9)}<g transform="scale(.75)" stroke-width="3">{emblem}</g>'
    elif book.horned:
        emblem = f'<g transform="scale(.64)" stroke-width="3.4">{jury(book, 1.9)}{emblem}</g>'
    elif book.locked:
        emblem = f'<g transform="translate(0 -10) scale(.72)">{emblem}</g>'
    elif book.beaded:
        emblem = f'<g transform="translate(0 -1) scale(1.22)">{emblem}</g>'
    elif book.warded:
        emblem = f'<g transform="translate(0 -1) scale(.84)">{emblem}</g>'
    elif book.starred:
        emblem = f'<g transform="scale(.88)">{emblem}</g>'
    elif book.stopped:
        emblem = f'<g transform="translate(-6 16) scale(.86)">{emblem}</g>'
    return (
        f'<defs><linearGradient id="spine-{book.key}"><stop stop-color="{book.dark}"/><stop offset=".4" stop-color="{book.light}"/>'
        f'<stop offset="1" stop-color="{book.dark}"/></linearGradient></defs>'
        f'<rect width="{width}" height="{SPINE_HEIGHT}" rx="5" fill="url(#spine-{book.key})"/>'
        + bands(book, width, (9, 100, SPINE_HEIGHT - 9 - BAND)) +
        f'<g transform="translate({width / 2:g} 66) scale(.5)" fill="none" stroke="{CREAM}" stroke-width="2.6" '
        f'stroke-linejoin="round">{emblem}</g>'
        f'<g transform="translate({width / 2 + max(0, 74 - width) / 2:g} 0) rotate(90)">{lines}</g>'  # centred when narrow
    )


def spine_size(book: Book) -> tuple[float, int]:
    """Scale of the book in the study, and the width of its slice in pixels."""
    scale = SCALE * book.tall
    return scale, math.ceil(book.thick * scale / UNIT + .5)


def turning(name: str, width: float, count: int) -> str:
    """Keyframes for a book with a spine of this width: turned from its back to its front, held, and turned back.

    Seen straight on, spine and cover are the two sides of a box: they share an edge, and one narrows
    with the cosine of the angle while the other widens with its sine.
    """
    def percent(seconds: float) -> str:
        return f"{100 * seconds / (TURN * count):.3f}%"

    steps = []
    for start, end, opening in ((.6, 1.6, True), (5, 5.8, False)):
        for index in range(9):
            t = index / 8
            eased = t * t * (3 - 2 * t)
            steps.append((start + (end - start) * t, math.pi / 2 * (eased if opening else 1 - eased)))
    back, front, dim_back, dim_front = [], [], [], []
    for seconds, angle in steps:
        cos, sin = math.cos(angle), math.sin(angle)
        left = (STAND_WIDTH - width * cos - WIDTH * sin) / 2
        at = percent(seconds)
        back.append(f"{at}{{transform:translateX({left:.2f}px) scaleX({cos:.4f})}}")
        front.append(f"{at}{{transform:translateX({left + width * cos:.2f}px) scaleX({sin:.4f})}}")
        dim_back.append(f"{at}{{opacity:{.6 * (1 - cos):.3f}}}")
        dim_front.append(f"{at}{{opacity:{.6 * (1 - sin):.3f}}}")

    def frames(kind: str, rules: list[str]) -> str:
        # Before the first step and after the last the book stands with its back to us.
        first, last = (rule[rule.index("{"):] for rule in (rules[0], rules[-1]))
        return f"@keyframes {kind}-{name}{{0%{first}{''.join(rules)}100%{last}}}"

    return (
        frames("back", back) + frames("front", front) + frames("dimback", dim_back) + frames("dimfront", dim_front)
        + "".join(
            f".{kind}-{name}{{animation-name:{kind}-{name}}}" for kind in ("back", "front", "dimback", "dimfront")
        )
    )


def turning_books(books: tuple[Book, ...]) -> tuple[str, str]:
    """CSS and drawing of the books that come off the shelf, one after the other, and show their covers.

    They stand on y = 0, in a space STAND_WIDTH wide.
    """
    count = len(books)
    height = HEIGHT - 1  # of a closed cover with its pages
    grow = height / SPINE_HEIGHT

    def percent(seconds: float) -> str:
        return f"{100 * seconds / (TURN * count):.3f}%"

    widths = sorted({book.thick for book in books})
    css = (
        f".visit,.visit .t{{animation-duration:{TURN * count:g}s;animation-iteration-count:infinite;animation-timing-function:linear}}"
        ".visit{visibility:hidden;animation-name:visit}.visit:first-child{visibility:visible}"
        f"@keyframes visit{{0%{{visibility:visible;opacity:0;transform:translateX(90px)}}"
        f"{percent(.5)}{{opacity:1;transform:none}}{percent(5.9)}{{opacity:1;transform:none}}"
        f"{percent(6.35)}{{visibility:visible;opacity:0;transform:translateX(90px)}}"
        f"{percent(6.39)},100%{{visibility:hidden;opacity:0;transform:translateX(90px)}}}}"
        + "".join(turning(str(width), width * grow, count) for width in widths)
        # Without animation the first book simply faces us.
        + f".back{{transform:scaleX(0)}}.front{{transform:translateX({(STAND_WIDTH - WIDTH) / 2:g}px)}}.dim{{opacity:0}}"
    )
    visits = []
    for index, book in enumerate(books):
        kind = book.thick
        # Start with the first cover already facing the reader.
        delay = f'style="animation-delay:{index * TURN - LEAD:.1f}s"'
        visits.append(
            f'<g class="visit" {delay}>'
            f'<g class="t back back-{kind}" {delay}><g transform="scale({grow:.4f})">{spine(book)}'
            f'<rect class="t dim dimback-{kind}" {delay} width="{kind}" height="{SPINE_HEIGHT}" rx="5"/></g></g>'
            f'<g class="t front front-{kind}" {delay}>{cover(book)}'
            f'<rect class="t dim dimfront-{kind}" {delay} width="{WIDTH - 1}" height="{height}" rx="7"/></g></g>'
        )
    return css, f'<g transform="translate(0 {-height})">{"".join(visits)}</g>'


# ------------------------------------------------------------------ the study

@dataclass(frozen=True)
class Slice:
    """An upright strip of the study, and the image that shows it."""
    name: str
    x: int              # in pixels of the page
    pixels: int
    row: int
    book: Book | None = None
    solo: bool = False  # on a board of the books that stand on their own

    @property
    def left(self) -> float:
        return self.x * UNIT

    @property
    def width(self) -> float:
        return self.pixels * UNIT


def layout(books: tuple[Book, ...]) -> list[Slice]:
    """Cut the room into slices. Together the slices of a row are exactly as wide as the page.

    The books that stand on their own start on a board of their own, behind the crystal ball.
    """
    slices, row, x = [Slice("stand", 0, STAND, 0)], 0, STAND

    def finish() -> None:
        slices.append(Slice(f"wall-{row}" if row else "nook", x, PAGE - x, row, solo=bool(previous and previous.solo)))

    previous = None
    for book in books:
        width = spine_size(book)[1]
        if previous and book.solo and not previous.solo:
            finish()
            row, x = row + 1, EDGE + BALL
            slices += [Slice(f"edge-{row}", 0, EDGE, row), Slice("ball", EDGE, BALL, row)]
        if x + width > PAGE - (EDGE if row else NOOK):
            finish()
            row, x = row + 1, EDGE
            slices.append(Slice(f"edge-{row}", 0, EDGE, row))
        slices.append(Slice(f"{book.key}-spine", x, width, row, book))
        x += width
        previous = book
    finish()
    return slices


# The boards of a shelf: the front, the light along its edge and the shadow below.
WOOD = {"dark": ("#3D2A55", "#7A6096", "#1C1029"), "light": ("#8E7A9E", "#B7A6C4", "#5F4B72")}


def file_name(piece: Slice, rows: int, theme: Theme) -> str:
    """The file of a slice, with its size in the name.

    For five minutes after a change GitHub can send the old image, whatever the version in the link says. In a slot of
    another size that would leave steps in the shelf, so a slice of another size is another file.
    """
    height = wall(piece, rows, theme)[1]
    return f"{piece.name}-{piece.pixels}x{round(height / UNIT)}-{theme.name}.svg"


def wallpaper(height: float, theme: Theme, stars: list[tuple[int, int]]) -> str:
    """The wall of a room this tall, with small stars centred on the given points."""
    pattern = "".join(f"M{x} {y - 5}q1 4 5 5q-4 1 -5 5q-1 -4 -5 -5q4 -1 5 -5Z" for x, y in stars)
    return (
        f'<defs>{cover_gradient(theme)}</defs>'
        f'<rect width="{ROOM}" height="{height}" rx="12" fill="url(#cover)"/>'
        f'<path d="{pattern}" fill="{theme.grid}" opacity=".35"/>'
    )


def board(base: float, theme: Theme) -> str:
    """A shelf across the room, 16 thick, with its top at base."""
    wood, edge, shade = WOOD[theme.name]
    return (
        f'<path d="M0 {base}H{ROOM}V{base + 13}H0Z" fill="{wood}"/><path d="M0 {base}H{ROOM}v2.5H0Z" fill="{edge}"/>'
        f'<path d="M0 {base + 13}H{ROOM}v3H0Z" fill="{shade}"/>'
    )


def star_grid(bottom: float) -> list[tuple[int, int]]:
    """Where the stars on the wallpaper go, down to this height."""
    return [
        (x, y) for line, y in enumerate(range(30, math.ceil(bottom), 44)) for x in range(20 + 22 * (line % 2), ROOM, 44)
    ]


def wall(piece: Slice, rows: int, theme: Theme) -> tuple[float, float, str]:
    """Top and height of a slice, with the wallpaper and the board that run through it."""
    top = BOARD + 16 + STOREY * (piece.row - 1) if piece.row else 0
    base = BOARD + STOREY * piece.row
    bottom = base + (PLINTH if piece.row == rows - 1 else 16)
    last = BOARD + STOREY * (rows - 1)
    stars = [
        (x, y) for x, y in star_grid(last)
        if top - 5 < y < base + 5 and piece.left - 5 < x < piece.left + piece.width + 5
    ]
    return top, bottom - top, wallpaper(last + PLINTH, theme, stars) + board(base, theme)


def window(x: float, phase: float, theme: Theme) -> str:
    """An arched window on the forest, under the moon of tonight."""
    dark = theme.name == "dark"
    sky, frame = ("#2B3272", "#7A6096") if dark else ("#CFC6E6", "#8E7A9E")
    pines = ("#1D1B4F", "#17143F", "#100D2E") if dark else ("#B9AECB", "#A99CBE", "#988AB0")
    lit = forest_floor.MOONLIGHT[theme.name][0]
    arch = f"M{x - 52} 236V96A52 60 0 0 1 {x + 52} 96V236Z"
    trees = "".join(
        f'<path d="{forest_floor._pine(x + offset, 244, height)}" fill="{fill}"/>'
        for offset, height, fill in ((-10, 78, pines[0]), (22, 70, pines[0]), (-38, 96, pines[1]), (6, 60, pines[2]), (44, 112, pines[2]))
    )
    return (
        f'<clipPath id="arch"><path d="{arch}"/></clipPath><g clip-path="url(#arch)"><path d="{arch}" fill="{sky}"/>'
        f'<circle cx="{x + 16}" cy="90" r="36" fill="{lit}" opacity=".16"/>'
        f'{grimoire.moon(x + 16, 90, 20, phase, lit, lit)}{trees}</g>'
        f'<g fill="none" stroke="{frame}"><path d="{arch}" stroke-width="5"/>'
        f'<path d="M{x} 36V236M{x - 52} 146H{x + 52}" stroke-width="2.6"/></g>'
        f'<path d="M{x - 60} 234h120v8h-120Z" fill="{frame}"/>'
    )


def candle(x: float, y: float, glow: str) -> str:
    """A stub of a candle that burns in the colour of the newest ingredient."""
    return (
        f'<path d="M{x - 7} {y - 3}V{y - 25}H{x + 7}V{y - 3}Z" fill="{CREAM}"/>'
        f'<path d="M{x - 7} {y - 25}h14v7q-2 5 -4 0q-2 -4 -4 2q-3 6 -6 -3Z" fill="#CFBF9A"/>'
        f'<path d="M{x - 15} {y}q-2 -4 0 -5h30q2 1 0 5Z" fill="{glow}"/><path d="M{x} {y - 25}v-4" stroke="#5A4668" stroke-width="1.4"/>'
        f'<g class="flicker" style="transform-origin:{x}px {y - 28}px"><path d="M{x} {y - 48}q10 13 0 21q-10 -8 0 -21Z" fill="{glow}"/>'
        f'<path d="M{x} {y - 39}q5 7 0 11q-5 -4 0 -11Z" fill="{CREAM}"/></g>'
    )


def crystal_ball(x: float, y: float, glow: str, theme: Theme) -> str:
    """A crystal ball on a small stand, with a mist in the colour of the newest ingredient."""
    glass = "#1B1640" if theme.name == "dark" else "#F7F2FA"
    line = theme.text if theme.name == "light" else CREAM
    star = "q.6 5 5 5.6q-4.400 .6 -5 5.600q-.6 -5 -5 -5.600q4.400 -.6 5 -5.600Z"
    return (
        f'<radialGradient id="mist" cy=".7" r=".62"><stop stop-color="{glow}" stop-opacity=".95"/>'
        f'<stop offset="1" stop-color="{glow}" stop-opacity=".12"/></radialGradient>'
        f'<circle cx="{x:g}" cy="{y - 38}" r="23" fill="{glass}"/>'
        f'<circle class="pulse" cx="{x:g}" cy="{y - 38}" r="23" fill="url(#mist)" style="animation-name:mist"/>'
        f'<g fill="{line}"><path d="M{x - 4:g} {y - 49}{star}"/><circle cx="{x + 9:g}" cy="{y - 33}" r="1.3"/>'
        f'<circle cx="{x - 10:g}" cy="{y - 29}" r="1.1"/></g>'
        f'<circle cx="{x:g}" cy="{y - 38}" r="23" fill="none" stroke="{line}" stroke-width="1.6"/>'
        f'<path d="M{x - 16:g} {y - 44}A17 17 0 0 1 {x - 6:g} {y - 54}" fill="none" stroke="{line}" stroke-width="1.8" '
        f'stroke-linecap="round" opacity=".7"/>'
        f'<path d="M{x - 15:g} {y - 20}Q{x:g} {y - 11} {x + 15:g} {y - 20}L{x + 12:g} {y - 12}Q{x + 10:g} {y - 6} {x + 19:g} {y}'
        f'H{x - 19:g}Q{x - 10:g} {y - 6} {x - 12:g} {y - 12}Z" fill="{"#7A6096" if theme.name == "dark" else "#5F4B72"}" '
        f'stroke="{line}" stroke-width="1.4" stroke-linejoin="round"/>'
    )


def render_slice(piece: Slice, rows: int, theme: Theme, books: tuple[Book, ...], ingredient: str | None, moon: int) -> str:
    glow = banner.accent(ingredient, theme) if ingredient else theme.accent
    top, height, body = wall(piece, rows, theme)
    base = BOARD + STOREY * piece.row
    css, name = "", ""
    if piece.book:
        scale, _ = spine_size(piece.book)
        left = piece.left + (piece.width - piece.book.thick * scale) / 2
        css, name = BOOK_CSS, label(piece.book)
        body += f'<g transform="translate({left:.2f} {base - SPINE_HEIGHT * scale:.2f}) scale({scale:.4f})">{spine(piece.book)}</g>'
    elif piece.name == "stand":
        moves, drawing = turning_books(tuple(book for book in books if book.url or book.preview))
        css, name = BOOK_CSS + moves, "The books on this shelf, turning round one by one to show their covers"
        body += (
            grimoire.heading(MARGIN, 42, "The Witch ", theme.text, 24, second="Library", second_fill=glow)
            + f'<g transform="translate({MARGIN - (STAND_WIDTH - WIDTH) / 2 * SCALE:g} {base}) scale({SCALE})">{drawing}</g>'
        )
    elif piece.name == "ball":
        css = CSS + "@keyframes mist{0%,100%{opacity:1}50%{opacity:.55}}"
        name = "A crystal ball between the books of the agentic workflow and the ones that stand on their own"
        body += crystal_ball(piece.left + piece.width / 2, base, glow, theme)
    elif piece.name == "nook":
        flame = 866
        css, name = forest_floor.CSS + CSS, "A cat keeps the candle company, under tonight's moon"
        body += (
            window(ROOM - 78, moon / 8, theme)
            + f'<radialGradient id="light"><stop stop-color="{glow}" stop-opacity=".5"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="room"><rect width="{ROOM}" height="{top + height}" rx="{12 if rows == 1 else 0}"/></clipPath>'
            f'<circle cx="{flame}" cy="{base - 36}" r="{min(110, flame - piece.left):g}" fill="url(#light)" clip-path="url(#room)"/>'
            f'<g transform="translate(797 {base + 1}) scale(2.7)">{forest_floor._sitting_cat(0, 0, theme)}</g>'
            + candle(flame, base, glow)
        )
    elif piece.name.startswith("wall"):
        drawing = curios.scene(piece.solo, piece.left, piece.width, base, theme, glow)
        if drawing:
            css, name = CSS + curios.CSS, curios.words(piece.solo, piece.width)
            body += drawing
    return svg(
        piece.width, height, name, css, body, left=piece.left, top=top, fit=FILL, shown=(piece.pixels, round(height / UNIT)),
    )


def study(books: tuple[Book, ...] = BOOKS, ingredient: str | None = None, moon: int | None = None) -> dict[str, str]:
    """Every image of the study by file name."""
    state = brew.load_state()
    ingredient = ingredient or (brew.pot(state) or [None])[-1]
    moon = state["moon"] if moon is None else moon
    slices = layout(books)
    return {
        file_name(piece, slices[-1].row + 1, theme): render_slice(piece, slices[-1].row + 1, theme, books, ingredient, moon)
        for piece in slices for theme in THEMES
    }


def shelf_html(books: tuple[Book, ...] = BOOKS) -> str:
    """The slices side by side. No white space between them, or the room would show gaps."""
    def source(name: str) -> str:
        return f"{IMAGES}/{name}?v={hashlib.sha256((OUT_DIR / name).read_bytes()).hexdigest()[:16]}"

    tiles, slices = [], layout(books)
    for piece in slices:
        words = alt(piece.book) if piece.book else {
            "stand": "The Witch Library: a shelf of books. The first one stands face out and keeps changing.",
            "ball": "A crystal ball, with the books that stand on their own behind it.",
            "nook": "At the end of the shelf, a black cat and a candle under a window with tonight's moon.",
        }.get(piece.name, curios.words(piece.solo, piece.width) if piece.name.startswith("wall") else "")
        dark, light = (source(file_name(piece, slices[-1].row + 1, theme)) for theme in sorted(THEMES, key=lambda t: t.name))
        # Rounded up a hair, or browsers would drop a fraction of a pixel. Aligned to the top, so that rows touch.
        share = math.ceil(piece.pixels / PAGE * 1e8) / 1e6
        picture = (
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}">'
            f'<source media="(prefers-color-scheme: light)" srcset="{light}">'
            f'<img src="{dark}" alt="{esc(words)}" width="{share:.6f}%" align="top"></picture>'
        )
        tiles.append(f'<a href="{esc(piece.book.url)}">{picture}</a>' if piece.book and piece.book.url else picture)
    # The line breaks sit inside the tags, where they do not count as white space.
    return '<p align="center">' + "\n>".join(tile[:-1] for tile in tiles) + "></p>"


def alt(book: Book) -> str:
    return f"{title(book)}: {book.about}. {''.join(book.tagline)}{'' if book.url else ' Not available yet.'}"


def update_shelf() -> None:
    text = banner.README_PATH.read_text(encoding="utf-8")
    start, end = "<!-- LIBRARY:SHELF:START -->", "<!-- LIBRARY:SHELF:END -->"
    if start not in text or end not in text:
        raise RuntimeError("The README is missing the LIBRARY:SHELF markers")
    head, rest = text.split(start, 1)
    text = f"{head}{start}\n{shelf_html()}\n{end}{rest.split(end, 1)[1]}"
    banner.README_PATH.write_text(text, encoding="utf-8")


# ------------------------------------------------------------------ moon rule

def rule_colours(theme: Theme) -> list[str]:
    """The banner's night purples and blue, lifted in the dark until they show on GitHub's page."""
    night = COVER["dark"]
    return [legible(colour, GITHUB_DARK, 2.6) for colour in night] if theme.name == "dark" else list(night)


def render_rule(theme: Theme, ingredient: str | None = None) -> str:
    """Seven moons on a line; light in the colour of the newest ingredient passes along them."""
    key = ingredient or (brew.pot(brew.load_state()) or [None])[-1]
    glow = banner.accent(key, theme) if key else theme.accent
    width, height = 900, 84
    middle = height // 2
    moons = lights = ""
    for index, phase in enumerate((.09, .2, .3, .5, .7, .8, .91)):
        x, r = 450 + (index - 3) * 38, 11 if index == 3 else 8
        moons += grimoire.moon(x, middle, r, phase, "url(#night)", "url(#night)")
        lights += (
            f'<g class="light" style="animation-delay:{index * .7:.1f}s">'
            f'<circle cx="{x}" cy="{middle}" r="{r * 2.2:g}" fill="url(#halo)"/>'
            f"{grimoire.moon(x, middle, r, phase, glow, glow)}</g>"
        )
    # In user space, because a horizontal line has no height for a gradient to be measured against.
    stops = "".join(f'<stop offset="{at}" stop-color="{c}"/>' for at, c in zip((0, .55, 1), rule_colours(theme)))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        "<style>@keyframes wax{0%,40%,100%{opacity:0}12%{opacity:1}}"
        ".light{opacity:0;animation:wax 4.9s ease-in-out infinite}"
        "@media(prefers-reduced-motion:reduce){.light{animation:none}.light:nth-child(4){opacity:1}}</style>"
        f'<defs><linearGradient id="night" gradientUnits="userSpaceOnUse" x1="20" y1="0" x2="880" y2="0">{stops}</linearGradient>'
        f'<radialGradient id="halo"><stop offset=".3" stop-color="{glow}" stop-opacity=".4"/>'
        f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient></defs>'
        f'<path d="M20 {middle}H306M594 {middle}H880" stroke="url(#night)"/>{moons}<g>{lights}</g></svg>'
    )


def render_rules(ingredient: str | None = None) -> list[Path]:
    paths = write_pair(RULE_STEM, lambda theme: render_rule(theme, ingredient))
    update_readme_asset_links(paths, banner.README_PATH, RULE_LINK_RE, "moon rule")
    return paths


def render_study(ingredient: str | None = None, moon: int | None = None) -> list[Path]:
    """Draw the study. Files that did not change stay as they are, so a new brew only touches a few."""
    paths = []
    drawings = study(BOOKS, ingredient, moon)
    for path in OUT_DIR.glob("*.svg"):  # slices that got another size, or left the shelf
        if path.name not in drawings and not path.name.startswith(RULE_STEM.name):
            path.unlink()
    for name, drawing in drawings.items():
        path = OUT_DIR / name
        path.write_text(drawing, encoding="utf-8")
        paths.append(path)
    update_shelf()
    return paths


def render_all() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return render_study() + render_rules()


if __name__ == "__main__":
    for p in render_all():
        print(f"wrote {p.relative_to(ASSETS.parent)} ({p.stat().st_size // 1024} KB)")
