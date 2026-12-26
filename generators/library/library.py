"""Bind the README's bookshelf: python generators/library/library.py.

One animated cover and one spine per book in BOOKS, a stand on which the books take turns
showing their covers, and the moon-phase rule between chapters. To add a book, add it to BOOKS
and run this file: it also rewrites the shelf in the README.
A book is an object with its own colours, so it has no light and dark variants.
"""

from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "brew"))

import banner  # noqa: E402
import brew  # noqa: E402
import grimoire  # noqa: E402
from nord import (  # noqa: E402
    ASSETS, COVER, FONT, Theme, esc, legible, update_readme_asset_links, write_pair,
)

OUT_DIR = ASSETS / "library"
RULE_STEM = OUT_DIR / "moons"
RULE_LINK_RE = re.compile(r"assets/library/moons-(?:dark|light)\.svg(?:[?#][^\"'<>\s]*)?(?=[\"'])")
GITHUB_DARK = "#22272E"  # the dimmed theme, the lightest of GitHub's dark pages
WIDTH, HEIGHT = 300, 420
SPINE = 22
CENTRE = SPINE + (WIDTH - SPINE - 8) / 2
CREAM = "#EFE3C6"

# The shelf, in the same units as the covers. Spine images stand edge to edge in the README,
# so each one carries its own piece of the board and the shelf grows by wrapping.
SHELF_SCALE = .75
SHELF_HEIGHT = 448
BOARD = 428         # top of the board
SPINE_HEIGHT = 412
STAND_WIDTH = 340
TURN = 6.4          # seconds each book spends on the stand


@dataclass(frozen=True)
class Book:
    key: str
    roman: str          # first title line
    italic: str         # second title line, in the accent colour
    tagline: tuple[str, str, str]  # before, the joke word, after
    dark: str
    light: str
    accent: str
    emblem: str         # name of the drawing function below
    about: str          # what the book holds, for the alt text
    url: str
    one_word: bool = False  # roman and italic are halves of one word, set on one line


BOOKS = (
    Book("arcanum-artifex", "Arcanum", "Artifex", ("Occasionally ", "heretical", "."),
         "#0F0719", "#29173F", "#6FC07C", "eye",
         "prompts, skills and agents", "https://github.com/MarieLynneBlock/arcanum-artifex"),
    Book("bestiarium-artificis", "Bestiarium", "Artificis", ("Mostly ", "tame", "."),
         "#08140D", "#1B3625", "#D8B054", "pangolin",
         "a bestiary of AI agents", "https://github.com/MarieLynneBlock/bestiarium-artificis"),
    Book("familiaris", "Famili", "aris", ("Who is walking ", "whom", "?"),
         "#031115", "#0D3B47", "#C9B4FF", "tracks",
         "a personal feedback loop for working with AI", "https://github.com/MarieLynneBlock/familiaris", one_word=True),
    Book("sonic-alchemy-lab", "Sonic", "Alchemy Lab", ("Sound, ", "distilled", "."),
         "#04141B", "#0E3442", "#7FD1E0", "spectrum",
         "notebooks for sound analysis", "https://github.com/MarieLynneBlock/sonic-alchemy-lab"),
    Book("claude-lab", "Claude", "Lab", ("Tested, verified, ", "opinionated", "."),
         "#1A0808", "#43191A", "#F0A070", "candle",
         "notes on Claude Code", "https://github.com/MarieLynneBlock/claude-lab"),
    Book("harmony", "Harmony in", "Algorithmic Beauty", ("Plants you can ", "hear", "."),
         "#14140A", "#35341A", "#C6D67A", "plant",
         "bachelor thesis on L-systems", "https://github.com/MarieLynneBlock/MarieLynneBlock.github.io"),
    Book("munchkin", "The Munchkin", "Algorithm", ("No ", "static", " pixels."),
         "#0A0F2C", "#1F2A60", "#F2A7C8", "jellyfish",
         "my website", "https://themunchkinalgorithm.world"),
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
    """Paws and shoes walking each other round the moon, as on the familiaris banner."""
    paw = (
        '<ellipse cy="6" rx="9.5" ry="7.5"/><ellipse cx="-4" cy="-10" rx="3.7" ry="5.4"/>'
        '<ellipse cx="4" cy="-10" rx="3.7" ry="5.4"/>'
        '<ellipse cx="-11" cy="-4" rx="3.6" ry="5" transform="rotate(-25 -11 -4)"/>'
        '<ellipse cx="11" cy="-4" rx="3.6" ry="5" transform="rotate(25 11 -4)"/>'
    )
    shoe = '<path d="M-7 3C-9 -5 -10 -18 -1 -20C8 -20 9 -8 6 3ZM-6 7H6C7 15 5 19 0 19C-5 19 -7 15 -6 7Z"/>'
    prints = []
    for index in range(8):
        angle = -67.5 + index * 45
        radius = 53 if index % 2 else 44
        x, y = radius * math.cos(math.radians(angle)), radius * math.sin(math.radians(angle))
        is_paw = index < 4
        scale = .9 if is_paw else .8
        mirror = -scale if index % 2 == 0 else scale  # left and right foot
        prints.append(
            f'<g class="step" fill="{book.accent if is_paw else CREAM}" style="animation-delay:{index * .6 - 4.8:.1f}s" '
            f'transform="translate({x:.1f} {y:.1f}) rotate({angle + 180:g}) scale({mirror:g} {scale:g})">'
            f'{paw if is_paw else shoe}</g>'
        )
    return (
        "<style>@keyframes step{0%,100%{opacity:.35}12%,45%{opacity:1}}.step{animation:step 4.8s linear infinite}</style>"
        f'<g stroke="none">{"".join(prints)}'
        f'<path d="M4.5 -15.7A16.3 16.3 0 1 0 14.6 6.7A13.5 13.5 0 0 1 4.5 -15.7Z" fill="{CREAM}"/></g>'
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


def candle(book: Book) -> str:
    return (
        f'<circle class="pulse" cy="-30" r="20" fill="{book.accent}" stroke="none" style="opacity:.14;animation:none"/>'
        f'<g class="flicker" style="transform-origin:0 -16px">'
        f'<path d="M0 -58C12 -42 13 -32 9 -25C6 -19 -6 -19 -9 -25C-13 -32 -9 -40 0 -58Z" fill="{book.accent}" stroke="none"/></g>'
        '<path d="M0 -20V-11"/><path d="M-10 -11H10V24H-10Z"/><path d="M-10 -6C-6 -2 -6 8 -3 8S0 -4 10 -7"/>'
        '<path d="M0 36C-14 25 -34 24 -54 30V50C-34 44 -14 46 0 56C14 46 34 44 54 50V30C34 24 14 25 0 36ZM0 36V56"/>'
        '<path d="M-45 37C-31 33 -18 34 -8 41M45 37C31 33 18 34 8 41" opacity=".6"/>'
    )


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


EMBLEMS = {f.__name__: f for f in (eye, pangolin, tracks, spectrum, candle, plant, jellyfish)}


# ------------------------------------------------------------------ covers

def lettering(book: Book) -> str:
    if book.one_word:
        return (
            f'<text x="{CENTRE:g}" y="308" fill="{CREAM}" font-family="{grimoire.SERIF}" font-size="46" '
            f'text-anchor="middle">{esc(book.roman)}<tspan fill="{book.accent}" font-style="italic">'
            f'{esc(book.italic)}</tspan></text>'
        )
    size = 36 if max(len(book.roman), len(book.italic)) <= 11 else 30
    return (
        grimoire.serif(CENTRE, 284, book.roman, CREAM, size, anchor="middle")
        + grimoire.serif(CENTRE, 284 + size * 1.08, book.italic, book.accent, size, italic=True, anchor="middle")
    )


def title(book: Book) -> str:
    return f"{book.roman}{'' if book.one_word else ' '}{book.italic}"


def tagline(book: Book, x: float, y: float, size: float) -> str:
    before, word, after = book.tagline
    return (
        f'<text x="{x:g}" y="{y:g}" fill="{CREAM}" font-family="{FONT}" font-size="{size:g}" text-anchor="middle">'
        f'{esc(before)}<tspan fill="{book.accent}" font-weight="bold" font-style="italic">{esc(word)}</tspan>{esc(after)}</text>'
    )


def svg(width: float, height: float, label: str, css: str, body: str, scale: float = 1) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * scale:g}" height="{height * scale:g}" '
        f'viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>'
        f'<style>{grimoire.font_css("roman", "italic")}{CSS}{css}</style>{body}</svg>'
    )


def cover(book: Book) -> str:
    corners = "".join(
        f'<path d="M0 22V0H22M5 16A11 11 0 0 0 16 5" transform="translate({x} {y}) scale({sx} {sy})"/>'
        for x, y, sx, sy in (
            (SPINE + 14, 16, 1, 1), (WIDTH - 20, 16, -1, 1),
            (SPINE + 14, HEIGHT - 24, 1, -1), (WIDTH - 20, HEIGHT - 24, -1, -1),
        )
    )
    return (
        f'<defs><radialGradient id="cover-{book.key}" cx=".5" cy=".36" r=".75"><stop stop-color="{book.light}"/>'
        f'<stop offset="1" stop-color="{book.dark}"/></radialGradient></defs>'
        # page block peeking out behind the cover
        f'<rect x="8" y="6" width="{WIDTH - 9}" height="{HEIGHT - 7}" rx="6" fill="#D9CBA8"/>'
        f'<path d="M12 {HEIGHT - 5}H{WIDTH - 4}M{WIDTH - 4.5} 12V{HEIGHT - 6}" stroke="#A8976F" stroke-width="1" fill="none"/>'
        f'<rect width="{WIDTH - 6}" height="{HEIGHT - 8}" rx="7" fill="url(#cover-{book.key})"/>'
        f'<path d="M7 0H{SPINE}V{HEIGHT - 8}H7A7 7 0 0 1 0 {HEIGHT - 15}V7A7 7 0 0 1 7 0Z" fill="{book.dark}"/>'
        f'<g stroke="{book.accent}" stroke-width="2" opacity=".8"><path d="M0 52H{SPINE}M0 58H{SPINE}'
        f'M0 {HEIGHT - 66}H{SPINE}M0 {HEIGHT - 60}H{SPINE}"/></g>'
        f'<g fill="none" stroke="{book.accent}" stroke-width="1.3" opacity=".85">{corners}</g>'
        f'<g transform="translate({CENTRE:g} 138)">{grimoire.ring(88, CREAM, book.accent)}'
        f'<g fill="none" stroke="{CREAM}" stroke-width="1.6" stroke-linejoin="round">{EMBLEMS[book.emblem](book)}</g></g>'
        + lettering(book) + tagline(book, CENTRE, 364, 12.5)
    )


def label(book: Book) -> str:
    return f"{title(book)}. {''.join(book.tagline)}"


def render(book: Book) -> str:
    return svg(WIDTH, HEIGHT, label(book), "", cover(book))


# ------------------------------------------------------------------ spines, stand and shelf

def serif_width(content: str) -> float:
    """Rough width of a serif line in ems; there is no font engine here to ask."""
    return sum(
        .86 if c in "mwMW" else .3 if c in "iljtfr' " else .7 if c.isupper() else .52 for c in content
    )


def spine_lines(book: Book) -> tuple[bool, float]:
    """Whether the title fits on one line of the spine, and its type size."""
    room = 250
    single = min(35, room / serif_width(title(book)))
    if book.one_word or single >= 28:
        return True, single
    return False, min(31, room / max(serif_width(book.roman), serif_width(book.italic)))


def thickness(book: Book) -> int:
    return 80 if spine_lines(book)[0] else 104


def spine(book: Book) -> str:
    """The back of a book, SPINE_HEIGHT tall: emblem at the head, title and tagline reading downwards."""
    width, middle = thickness(book), 253
    single, size = spine_lines(book)
    if single:
        lines = (
            f'<text x="{middle}" y="1" fill="{CREAM}" font-family="{grimoire.SERIF}" font-size="{size:.1f}" text-anchor="middle">'
            f'{esc(book.roman)}{"" if book.one_word else " "}<tspan fill="{book.accent}" font-style="italic">'
            f'{esc(book.italic)}</tspan></text>' + tagline(book, middle, 25, 13.5)
        )
    else:
        lines = (
            grimoire.serif(middle, -17, book.roman, CREAM, round(size, 1), anchor="middle")
            + grimoire.serif(middle, 13, book.italic, book.accent, round(size, 1), italic=True, anchor="middle")
            + tagline(book, middle, 36, 13.5)
        )
    bands = "".join(
        f'<rect y="{y}" width="{width}" height="9" fill="{book.light}"/><path d="M0 {y}H{width}M0 {y + 9}H{width}"/>'
        for y in (12, 106, SPINE_HEIGHT - 21)
    )
    return (
        f'<defs><linearGradient id="spine-{book.key}"><stop stop-color="{book.dark}"/><stop offset=".4" stop-color="{book.light}"/>'
        f'<stop offset="1" stop-color="{book.dark}"/></linearGradient></defs>'
        f'<rect width="{width}" height="{SPINE_HEIGHT}" rx="5" fill="url(#spine-{book.key})"/>'
        f'<g stroke="{book.accent}" stroke-width="1.6" opacity=".8">{bands}</g>'
        f'<g transform="translate({width / 2:g} 64) scale(.5)" fill="none" stroke="{CREAM}" stroke-width="2.6" '
        f'stroke-linejoin="round">{EMBLEMS[book.emblem](book)}</g>'
        f'<g transform="translate({width / 2:g} 0) rotate(90)">{lines}</g>'
    )


def board(width: float) -> str:
    return (
        f'<rect y="{BOARD}" width="{width:g}" height="16" fill="#3D2A55"/>'
        f'<rect y="{BOARD}" width="{width:g}" height="3" fill="#7A6096"/>'
        f'<rect y="{BOARD + 16}" width="{width:g}" height="4" fill="#1C1029"/>'
    )


def spine_size(book: Book) -> tuple[float, int]:
    """Scale of the book on the shelf, a little different for each, and the width of its image."""
    scale = (1, .95, .98, .93, .965)[sum(book.key.encode()) % 5]
    return scale, math.ceil((thickness(book) * scale + 2) / 4) * 4  # a multiple of 4 shows at whole pixels


def render_spine(book: Book) -> str:
    scale, width = spine_size(book)
    left, top = (width - thickness(book) * scale) / 2, BOARD - SPINE_HEIGHT * scale
    return svg(
        width, SHELF_HEIGHT, label(book), "",
        f'{board(width)}<g transform="translate({left:.2f} {top:.2f}) scale({scale:g})">{spine(book)}</g>', SHELF_SCALE,
    )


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


def render_stand(books: tuple[Book, ...] = ()) -> str:
    """The books, one after the other, come off the shelf and turn round to show their covers."""
    books = books or BOOKS
    count = len(books)
    height = HEIGHT - 1  # of a closed cover with its pages
    grow = height / SPINE_HEIGHT

    def percent(seconds: float) -> str:
        return f"{100 * seconds / (TURN * count):.3f}%"

    widths = sorted({thickness(book) for book in books})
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
        kind = thickness(book)
        # Start with the first cover already facing the reader.
        delay = f'style="animation-delay:{index * TURN - 1.7:.1f}s"'
        visits.append(
            f'<g class="visit" {delay}>'
            f'<g class="t back back-{kind}" {delay}><g transform="scale({grow:.4f})">{spine(book)}'
            f'<rect class="t dim dimback-{kind}" {delay} width="{kind}" height="{SPINE_HEIGHT}" rx="5"/></g></g>'
            f'<g class="t front front-{kind}" {delay}>{cover(book)}'
            f'<rect class="t dim dimfront-{kind}" {delay} width="{WIDTH - 1}" height="{height}" rx="7"/></g></g>'
        )
    return svg(
        STAND_WIDTH, SHELF_HEIGHT, "The books on this shelf, turning round one by one to show their covers", css,
        f'{board(STAND_WIDTH)}<g transform="translate(0 {BOARD - height})">{"".join(visits)}</g>', SHELF_SCALE,
    )


def shelf_html() -> str:
    """The stand and the spines. No white space between the images, or the board would show gaps."""
    tiles = [
        f'<img src="./assets/library/stand.svg" width="{STAND_WIDTH * SHELF_SCALE:g}" '
        'alt="A shelf of books. The first one stands face out and keeps changing.">'
    ] + [
        f'<a href="{esc(book.url)}"><img src="./assets/library/{book.key}-spine.svg" '
        f'width="{spine_size(book)[1] * SHELF_SCALE:g}" alt="{esc(alt(book))}"></a>'
        for book in BOOKS
    ]
    # The line breaks sit inside the tags, where they do not count as white space.
    return '<p align="center">' + "".join(tiles).replace("><img", "\n><img").replace("</a><a ", "</a\n><a ") + "</p>"


def covers_html() -> str:
    links = "\n".join(
        f'  <a href="{esc(book.url)}"><img src="./assets/library/{book.key}.svg" alt="{esc(alt(book))}" width="32%"></a>'
        for book in BOOKS
    )
    return f'<p align="center">\n{links}\n</p>'


def alt(book: Book) -> str:
    return f"{title(book)}: {book.about}. {''.join(book.tagline)}"


def update_shelf() -> None:
    text = banner.README_PATH.read_text(encoding="utf-8")
    for marker, content in (("LIBRARY:SHELF", shelf_html()), ("LIBRARY:COVERS", covers_html())):
        start, end = f"<!-- {marker}:START -->", f"<!-- {marker}:END -->"
        if start not in text or end not in text:
            raise RuntimeError(f"The README is missing the {marker} markers")
        head, rest = text.split(start, 1)
        text = f"{head}{start}\n{content}\n{end}{rest.split(end, 1)[1]}"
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


def render_all() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    paths = []
    for book in BOOKS:
        for name, drawing in ((book.key, render(book)), (f"{book.key}-spine", render_spine(book))):
            path = OUT_DIR / f"{name}.svg"
            path.write_text(drawing, encoding="utf-8")
            paths.append(path)
    stand = OUT_DIR / "stand.svg"
    stand.write_text(render_stand(), encoding="utf-8")
    paths.append(stand)
    update_shelf()
    return paths + render_rules()


if __name__ == "__main__":
    for p in render_all():
        print(f"wrote {p.relative_to(ASSETS.parent)} ({p.stat().st_size // 1024} KB)")
