"""The visitor brew: what is in the pot, and what it does to the banner.

The pot holds seven ingredients. A new one goes in on top and the oldest boils
off, so every visitor changes the potion and nobody has to clean the cauldron.

A request is one to three ingredient names separated by spaces or commas:
    stardust
    nightshade ember rune
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import grimoire  # noqa: E402
from nord import (  # noqa: E402
    NORD7, NORD8, NORD9, NORD11, NORD12, NORD13, NORD14, NORD15, REPO_ROOT, write_pair,
)

STATE_PATH = Path(__file__).resolve().parent / "state.json"
PAGE_DATA = REPO_ROOT / "docs" / "brew.json"

POT_SIZE = 7
MAX_PER_ISSUE = 3


@dataclass(frozen=True)
class Ingredient:
    key: str
    label: str
    effect: str   # the colour it gives the banner, shown on the jar
    colour: str
    adjective: str  # used when it is the runner-up in the pot
    essence: str    # used when it dominates the pot


INGREDIENTS = (
    Ingredient("stardust", "Stardust", "starlight gold", NORD13, "Glittering", "Fallen Stars"),
    Ingredient("moonwater", "Moonwater", "icy blue", NORD8, "Moonlit", "Still Waters"),
    Ingredient("nightshade", "Nightshade", "dusky violet", NORD15, "Midnight", "Velvet Wings"),
    Ingredient("ember", "Ember", "ember orange", NORD12, "Smouldering", "Dragon's Breath"),
    Ingredient("toadstool", "Toadstool", "toadstool red", NORD11, "Bewildering", "Little Red Hats"),
    Ingredient("fern", "Fern", "moss green", NORD14, "Whispering", "the Old Forest"),
    Ingredient("whisker", "Cat's whisker", "twilight blue", NORD9, "Nine-Lived", "Curious Cats"),
    Ingredient("rune", "Rune", "runic teal", NORD7, "Recursive", "Unspoken Code"),
)
BY_KEY = {i.key: i for i in INGREDIENTS}
# Indexed by the number of different ingredients in the pot.
VESSELS = ("Water", "Essence", "Tincture", "Draught", "Elixir", "Philtre", "Potion", "Panacea")


# ----------------------------------------------------------------------------- state

def load_state() -> dict:
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def pot(state: dict) -> list[str]:
    """Ingredient keys in the pot, oldest first."""
    return [entry["ingredient"] for entry in state["pot"]]


def counts(keys: list[str]) -> dict[str, int]:
    return {i.key: keys.count(i.key) for i in INGREDIENTS}


def ranked(keys: list[str]) -> list[str]:
    """Different ingredients, strongest first; ties go to the newest."""
    return sorted(set(keys), key=lambda k: (-keys.count(k), keys[::-1].index(k)))


def potion_name(keys: list[str]) -> str:
    """Name the brew after its two strongest ingredients."""
    top = ranked(keys)
    if not top:
        return "Plain Water"
    name = f"{VESSELS[len(top)]} of {BY_KEY[top[0]].essence}"
    return f"{BY_KEY[top[1]].adjective} {name}" if len(top) > 1 else name


def moon_index(now: datetime | None = None) -> int:
    """Tonight's moon in eighths of a cycle, so the banner only changes when the moon visibly does."""
    return round(grimoire.moon_phase((now or datetime.now(timezone.utc)).date()) * 8) % 8


# ----------------------------------------------------------------------------- requests

def parse_request(raw: str) -> list[str]:
    keys = [t for t in re.split(r"[\s,]+", raw.strip().lower()) if t]
    if not keys:
        raise ValueError("That request is empty. Titles look like `brew: stardust`.")
    for key in keys:
        if key not in BY_KEY:
            # Never echo the request: it is a stranger's text in a comment posted by the owner's bot.
            raise ValueError(f"I don't stock that ingredient. On the shelf: {', '.join(BY_KEY)}.")
    return keys


def add(state: dict, keys: list[str], actor: str) -> str:
    state["pot"] = (state["pot"] + [{"ingredient": k, "by": actor} for k in keys])[-POT_SIZE:]
    state["added"] = state.get("added", 0) + len(keys)
    state["brewers"] = ([actor] + [b for b in state.get("brewers", []) if b != actor])[:8]
    state["last"] = {"by": actor, "ingredients": keys}
    return describe(keys)


def describe(keys: list[str]) -> str:
    labels = [BY_KEY[k].label.lower() for k in keys]
    return labels[0] if len(labels) == 1 else f"{', '.join(labels[:-1])} and {labels[-1]}"


# ----------------------------------------------------------------------------- output

def page_data() -> str:
    """Everything the live page needs to know, so the rules live only here."""
    from banner import accent
    from nord import THEMES

    return json.dumps({
        "potSize": POT_SIZE,
        "maxPerIssue": MAX_PER_ISSUE,
        "vessels": VESSELS,
        "ingredients": [{**vars(i), "accent": {t.name: accent(i.key, t) for t in THEMES}} for i in INGREDIENTS],
    }, indent=1, ensure_ascii=False) + "\n"


def render_all(state: dict) -> list[Path]:
    """Redraw the banner, the cauldron, the study, the toolbox, the STEAM emblems and the moon rule. Jars and live-page files only change with the code: see main()."""
    import banner
    import cauldron
    import jars
    from library import library
    from maker import steam
    from toolbox import toolbox

    state["moon"] = moon_index()
    paths = write_pair(banner.OUT_STEM, lambda t: banner.render(state, t))
    banner.update_readme_links(paths)
    pots = write_pair(cauldron.OUT_STEM, lambda t: cauldron.render(state, t))
    jars.update_readme()
    newest = (pot(state) or [None])[-1]
    return (
        paths + pots + library.render_study(newest, state["moon"]) + library.render_rules(newest)
        + toolbox.render_all(newest) + steam.render_all(newest)
    )


def main() -> None:
    import banner
    import grimoire
    import jars

    state = load_state()
    paths = jars.render_all() + render_all(state)  # the README links to the jars, so they come first
    paths += write_pair(banner.PREVIEW_STEM, banner.render_preview)
    PAGE_DATA.write_text(page_data(), encoding="utf-8")
    # Pages only serves docs/, so the live page needs its own copy of the title font.
    font = PAGE_DATA.parent / "fonts" / "grimoire-display.woff2"
    font.parent.mkdir(exist_ok=True)
    font.write_bytes((grimoire.FONTS / font.name).read_bytes())
    paths.append(font)
    save_state(state)
    for path in paths + [PAGE_DATA]:
        print(f"wrote {path.relative_to(REPO_ROOT)} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
