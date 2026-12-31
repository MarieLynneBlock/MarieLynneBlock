"""How the books of the agentic workflow connect: python generators/workflow/loop.py.

Drawn by hand instead of with Mermaid, whose versions disagree on how to bend an arrow. Every line
runs straight or turns a corner, and none of them cross. The colour of a book says what it does.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "brew"))

import grimoire  # noqa: E402
from library import library  # noqa: E402
from nord import (  # noqa: E402
    ASSETS, NORD4, NORD9, NORD12, NORD13, NORD14, NORD15, Theme, legible, text, write_pair,
)

OUT_STEM = ASSETS / "workflow" / "loop"
WIDTH, HEIGHT = library.ROOM, 910
BOX_HEIGHT = 54
INK = "#242933"
TITLE = (
    "How the books connect. In the improvement loop, Arcanum Artifex passes instructions, skills and agents to "
    "Malleus Daemonum, which checks them for Homunculus to run. Three paths lead back to Arcanum: through Conventus, "
    "through Familiaris, and through Clavis Sigillata and Liber Paenitentialis, with the verdicts of Probatio Diabolica "
    "on the behaviour and of Lapis Lydius on the result. Research into instruction adherence feeds Grammatica Arcana, "
    "which tells Malleus which rules are worth checking. Outside the loop, Homunculus shares session context with Ars "
    "Memoriae and sends its log to Acta Agentium, which passes it on to Speculum Agentium, whose recorded runs go to "
    "Ratio Ponderis, and Catena Aurea checks that the tools still fit together. Bestiarium Artificis stands on its own."
)

ROLES = {
    "write": (NORD9, "write and check"), "run": (NORD12, "run"), "test": (NORD15, "test and improve"),
    "human": (NORD14, "the human"), "observe": (NORD4, "observe and remember"), "research": (NORD13, "research"),
}


@dataclass(frozen=True)
class Box:
    x: int      # centre
    y: int
    role: str
    first: str
    second: str = ""
    width: int = 160


BOXES = (
    Box(530, 50, "observe", "Ratio", "Ponderis", 150),
    Box(130, 150, "write", "Bestiarium", "Artificis"),
    Box(400, 150, "research", "Research into", "instruction adherence", 190),
    Box(620, 150, "observe", "Ars", "Memoriae", 150),
    Box(790, 50, "observe", "Speculum", "Agentium", 150),
    Box(790, 150, "observe", "Acta", "Agentium", 150),
    Box(400, 280, "write", "Grammatica", "Arcana"),
    Box(130, 395, "write", "Arcanum", "Artifex"),
    Box(400, 395, "write", "Malleus", "Daemonum"),
    Box(670, 395, "run", "Homunculus"),
    Box(400, 500, "test", "Conventus"),
    Box(400, 600, "human", "Familiaris", "the human"),
    Box(670, 700, "test", "Probatio", "Diabolica"),
    Box(400, 700, "test", "Clavis", "Sigillata"),
    Box(130, 700, "test", "Liber", "Paenitentialis"),
    Box(805, 560, "test", "Lapis", "Lydius", 120),
    Box(400, 866, "write", "Catena", "Aurea"),
)


@dataclass(frozen=True)
class Arrow:
    role: str
    path: str                                       # ends 3 before the box, where the head points
    labels: tuple[tuple[int, int, str, str], ...]   # x, y, anchor, words
    outside: bool = False                           # dashed: not a step of the loop
    both: bool = False


ARROWS = (
    Arrow("research", "M400 177V250", ((410, 205, "start", "findings"),), outside=True),
    Arrow("write", "M400 307V365", ((410, 341, "start", "rules worth checking"),)),
    Arrow("write", "M210 395H317", ((264, 386, "middle", "instructions,"), (264, 412, "middle", "skills, agents"))),
    Arrow("write", "M480 395H587", ((534, 386, "middle", "checked files"),)),
    Arrow("test", "M625 422V500H483", ((553, 491, "middle", "solo and team runs"),)),
    Arrow("test", "M320 500H170V425", ((246, 491, "middle", "one agent or a team"),)),
    Arrow("human", "M670 422V600H483", ((575, 591, "middle", "session logs"),)),
    Arrow("human", "M320 600H130V425", ((226, 591, "middle", "habits worth trying"),)),
    Arrow("test", "M715 422V670", ((705, 641, "end", "behaviour"),)),
    Arrow("test", "M590 700H483", ((536, 691, "middle", "verdict"),)),
    Arrow("test", "M750 395H805V530", ((795, 480, "end", "the result"),)),
    Arrow("test", "M805 587V760H400V730", ((536, 751, "middle", "verdict"),)),
    Arrow("test", "M320 700H213", ((266, 691, "middle", "handover"),)),
    Arrow("test", "M90 673V425", ((100, 641, "start", "proposed fix"),)),
    Arrow("observe", "M620 365V180", ((610, 246, "end", "session context"),), outside=True, both=True),
    Arrow("observe", "M720 368V310H790V180", ((800, 246, "start", "log"),), outside=True),
    Arrow("observe", "M790 123V80", ((780, 105, "end", "shared log"),), outside=True),
    Arrow("write", "M400 839V795", ((410, 819, "start", "do the tools still fit together?"),), outside=True),
    Arrow("observe", "M715 50H608", ((662, 41, "middle", "recorded runs"),), outside=True),
)


def line_colour(role: str, theme: Theme) -> str:
    return legible(ROLES[role][0], theme.panel, 3.2)


def draw_box(box: Box, theme: Theme) -> str:
    human = box.role == "human"
    lines = [box.first] + ([box.second] if box.second else [])
    size = 15 if box.role == "research" else 17
    baselines = (box.y + 6,) if len(lines) == 1 else (box.y - 4, box.y + 16)
    words = grimoire.heading(box.x, baselines[0], lines[0], INK, size, anchor="middle")
    if len(lines) == 2:
        words += (
            text(box.x, baselines[1] - 1, lines[1], INK, 12, "middle") if human
            else grimoire.heading(box.x, baselines[1], lines[1], INK, size, anchor="middle")
        )
    return (
        f'<rect x="{box.x - box.width / 2:g}" y="{box.y - BOX_HEIGHT / 2:g}" width="{box.width}" height="{BOX_HEIGHT}" '
        f'rx="6" fill="{ROLES[box.role][0]}" stroke="{line_colour(box.role, theme)}"/>{words}'
    )


def draw_arrow(arrow: Arrow, theme: Theme) -> str:
    dashes = ' stroke-dasharray="3 5"' if arrow.outside else ""
    start = f' marker-start="url(#{arrow.role})"' if arrow.both else ""
    return (
        f'<path d="{arrow.path}" fill="none" stroke="{line_colour(arrow.role, theme)}" stroke-width="2"{dashes}{start} '
        f'marker-end="url(#{arrow.role})"/>'
        + "".join(text(x, y, words, theme.text, 12, anchor) for x, y, anchor, words in arrow.labels)
    )


def legend(theme: Theme) -> str:
    items = ""
    for index, (colour, words) in enumerate(ROLES.values()):
        x, y = 50 + 200 * (index // 3), 38 + 28 * (index % 3)
        items += f'<rect x="{x}" y="{y - 11}" width="14" height="14" rx="3" fill="{colour}" stroke="{theme.muted}"/>'
        items += text(x + 23, y, words, theme.text, 12)
    return items


def render(theme: Theme) -> str:
    heads = "".join(
        f'<marker id="{role}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" '
        f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="{line_colour(role, theme)}"/></marker>'
        for role in ROLES
    )
    body = (
        f"<defs>{heads}</defs>" + library.wallpaper(HEIGHT, theme, []) + legend(theme)
        + f'<rect x="20" y="218" width="860" height="572" rx="10" fill="{theme.panel}" fill-opacity=".45" stroke="{theme.muted}" stroke-opacity=".5"/>'
        + grimoire.heading(50, 262, "The Improvement ", theme.text, 19, second="Loop", second_fill=theme.accent)
        + "".join(draw_arrow(arrow, theme) for arrow in ARROWS) + "".join(draw_box(box, theme) for box in BOXES)
    )
    return library.svg(WIDTH, HEIGHT, TITLE, grimoire.font_css("display"), body)


def render_all() -> list[Path]:
    return write_pair(OUT_STEM, render)


if __name__ == "__main__":
    for path in render_all():
        print(f"wrote {path.relative_to(ASSETS.parent)} ({path.stat().st_size // 1024} KB)")
