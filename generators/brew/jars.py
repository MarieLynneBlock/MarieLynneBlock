"""The ingredient shelf: one clickable jar per ingredient, in a dark and a light variant."""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import brew  # noqa: E402
import grimoire  # noqa: E402
from banner import BAT, cream, tint  # noqa: E402
from nord import ASSETS, Theme, esc, text, write_pair  # noqa: E402

OUT_DIR = ASSETS / "brew"
WIDTH, HEIGHT = 220, 250
JAR = "M72 56V68C48 74 42 88 42 104V156Q42 176 62 176H158Q178 176 178 156V104C178 88 172 74 148 68V56Z"

# Drawn around the origin, roughly 70 units wide; `currentColor` is the ingredient.
ICONS = {
    "stardust": '<path d="M0 -34Q3 -3 34 0Q3 3 0 34Q-3 3 -34 0Q-3 -3 0 -34Z"/>'
                '<path d="M26 -30q1 8 9 9q-8 1 -9 9q-1 -8 -9 -9q8 -1 9 -9ZM-27 14q1 7 8 8q-7 1 -8 8q-1 -7 -8 -8q7 -1 8 -8Z"/>',
    "moonwater": '<path d="M0 -36C18 -10 26 2 26 14A26 26 0 0 1 -26 14C-26 2 -18 -10 0 -36Z"/>'
                 '<path d="M4 -4A17 17 0 1 0 16 24A20 20 0 0 1 4 -4Z" fill="{bg}" opacity=".75"/>',
    "nightshade": f'<g transform="scale(1.7)"><path d="{BAT}"/></g>',
    "ember": '<path d="M0 36C-28 34 -30 8 -14 -8C-12 2 -6 4 -4 0C-10 -16 2 -30 10 -38C8 -20 30 -10 26 14C24 28 14 36 0 36Z"/>'
             '<path d="M1 34C-14 32 -12 16 -2 6C2 16 14 18 12 26C10 32 6 34 1 34Z" fill="{bg}" opacity=".6"/>',
    "toadstool": '<path d="M-8 34Q-3 14 -7 0H7Q3 14 8 34Z" fill="{cream}"/><path d="M-36 4Q-32 -34 0 -34T36 4Q0 14 -36 4Z"/>'
                 '<g fill="{cream}"><circle cx="-15" cy="-8" r="5"/><circle cx="5" cy="-21" r="4.5"/><circle cx="19" cy="-5" r="4"/></g>',
    "fern": '<path d="M0 36Q-4 0 8 -34M-1 20Q-20 16 -28 4M-1 8Q-18 2 -24 -8M1 -6Q-12 -12 -16 -20M-1 20Q18 20 28 8M0 8Q18 8 26 -4M2 -6Q16 -6 23 -16" '
            'fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/>',
    "whisker": '<path d="M-36 0Q-19 -22 -3 0Q-19 17 -36 0ZM36 0Q19 -22 3 0Q19 17 36 0Z"/>'
               '<g fill="{bg}"><ellipse cx="-19.5" cy="-1" rx="3" ry="9"/><ellipse cx="19.5" cy="-1" rx="3" ry="9"/></g>'
               '<path d="M-8 22L-34 18M-8 26L-32 30M8 22L34 18M8 26L32 30" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "rune": '<path d="M-14 34V-34L12 -16L-14 2L14 34M-34 -14L-44 0L-34 14M34 -14L44 0L34 14" fill="none" '
            'stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
}


def render(item: brew.Ingredient, theme: Theme) -> str:
    colour = tint(item.colour, theme)
    icon = ICONS[item.key].replace("{bg}", theme.bg).replace("{cream}", cream(theme))
    title = f"{item.label}: colours the potion {item.effect}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f"<style>{grimoire.font_css('italic')}"
        "@keyframes slosh{from{transform:translateX(-40px)}to{transform:none}}.slosh{animation:slosh 5s linear infinite}"
        "@keyframes float{from{transform:translateY(3px) rotate(-3deg)}to{transform:translateY(-4px) rotate(3deg)}}"
        ".float{animation:float 3.4s ease-in-out infinite alternate}"
        "@media(prefers-reduced-motion:reduce){.slosh,.float{animation:none}}</style>"
        f'<clipPath id="jar"><path d="{JAR}"/></clipPath>'
        f'<path d="{JAR}" fill="{theme.panel}"/>'
        f'<g clip-path="url(#jar)"><path class="slosh" d="M0 100{"q10 -7 20 0t20 0" * 7}V180H0Z" fill="{colour}" opacity=".28"/></g>'
        f'<g transform="translate(110 122)"><g class="float" fill="{colour}" color="{colour}">{icon}</g></g>'
        f'<path d="{JAR}" fill="none" stroke="{theme.text}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M54 104V146" stroke="{theme.text}" stroke-width="3" stroke-linecap="round" opacity=".45"/>'
        f'<path d="M78 56L82 34H138L142 56Z" fill="{theme.accent}"/>'
        f'<rect x="66" y="50" width="88" height="10" rx="4" fill="{theme.panel}" stroke="{theme.text}" stroke-width="2.4"/>'
        + grimoire.serif(110, 211, item.label, theme.text, 27, italic=True, anchor="middle")
        + text(110, 235, item.effect, theme.muted, 14, anchor="middle") + "</svg>"
    )


def render_all() -> list[Path]:
    return [path for item in brew.INGREDIENTS
            for path in write_pair(OUT_DIR / item.key, lambda theme, item=item: render(item, theme))]
