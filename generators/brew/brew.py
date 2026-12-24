"""The visitor brew: what is in the pot, and what it does to the banner.

The pot holds seven ingredients. A new one goes in on top and the oldest boils
off, so every visitor changes the scene and nobody has to clean the cauldron.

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
    effect: str   # what it adds to the banner, shown on the jar
    colour: str
    adjective: str  # used when it is the runner-up in the pot
    essence: str    # used when it dominates the pot


INGREDIENTS = (
    Ingredient("stardust", "Stardust", "more stars", NORD13, "Glittering", "Fallen Stars"),
    Ingredient("moonwater", "Moonwater", "low mist", NORD8, "Moonlit", "Still Waters"),
    Ingredient("nightshade", "Nightshade", "bats", NORD15, "Midnight", "Velvet Wings"),
    Ingredient("ember", "Ember", "sparks and fire", NORD12, "Smouldering", "Dragon's Breath"),
    Ingredient("toadstool", "Toadstool", "toadstools", NORD11, "Bewildering", "Little Red Hats"),
    Ingredient("fern", "Fern", "undergrowth", NORD14, "Whispering", "the Old Forest"),
    Ingredient("whisker", "Cat's whisker", "watching eyes", NORD9, "Nine-Lived", "Curious Cats"),
    Ingredient("rune", "Rune", "floating glyphs", NORD7, "Recursive", "Unspoken Code"),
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


def potion_name(keys: list[str]) -> str:
    """Name the brew after its two strongest ingredients; ties go to the newest."""
    ranked = sorted(set(keys), key=lambda k: (-keys.count(k), keys[::-1].index(k)))
    if not ranked:
        return "Plain Water"
    name = f"{VESSELS[len(ranked)]} of {BY_KEY[ranked[0]].essence}"
    return f"{BY_KEY[ranked[1]].adjective} {name}" if len(ranked) > 1 else name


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
    return json.dumps({
        "potSize": POT_SIZE,
        "maxPerIssue": MAX_PER_ISSUE,
        "vessels": VESSELS,
        "ingredients": [vars(i) for i in INGREDIENTS],
    }, indent=1, ensure_ascii=False) + "\n"


def render_all(state: dict) -> list[Path]:
    """Redraw the banner and the cauldron. Jars and live-page files only change with the code: see main()."""
    import banner
    import cauldron

    state["moon"] = moon_index()
    paths = write_pair(banner.OUT_STEM, lambda t: banner.render(state, t))
    banner.update_readme_links(paths)
    pots = write_pair(cauldron.OUT_STEM, lambda t: cauldron.render(state, t))
    cauldron.update_readme_links(pots)
    return paths + pots


def main() -> None:
    import banner
    import jars

    state = load_state()
    paths = render_all(state) + jars.render_all()
    paths += write_pair(banner.PREVIEW_STEM, banner.render_preview)
    PAGE_DATA.write_text(page_data(), encoding="utf-8")
    save_state(state)
    for path in paths + [PAGE_DATA]:
        print(f"wrote {path.relative_to(REPO_ROOT)} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
