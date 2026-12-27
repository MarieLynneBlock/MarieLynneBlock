"""Entry point for the playground workflow.

Reads a brew issue request, re-renders the dependent assets, updates the
README credit markers and writes the comment the workflow posts back on the issue.

Usage:
    python generators/playground.py --event "$GITHUB_EVENT_PATH"
    python generators/playground.py --title "brew: stardust" --actor someone --number 12
    python generators/playground.py --render-only      # rebuild assets from cached state
    python generators/playground.py --refresh-history --render-only  # nightly history sync
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE / "garden"))
sys.path.insert(0, str(HERE / "brew"))

import banner  # noqa: E402
import brew  # noqa: E402
from generators.garden import forest  # noqa: E402
from nord import LIGHT, REPO_ROOT  # noqa: E402

README = REPO_ROOT / "README.md"
OWNER = "MarieLynneBlock"
RATE_LIMIT = 10           # actions per user per 24 h
RATE_WINDOW = 24 * 3600
RATE_FILE = HERE / "ratelimit.json"
LIVE_URL = f"https://{OWNER.lower()}.github.io/{OWNER}/"

TITLE_RE = re.compile(r"^\s*brew\s*:\s*(.+?)\s*$", re.IGNORECASE)


class Refusal(Exception):
    """Raised when the request is valid syntax but not allowed."""


def parse_title(title: str) -> str:
    m = TITLE_RE.match(title or "")
    if not m:
        raise ValueError(
            "I could not read that title. Click a jar in the README: titles look like `brew: stardust`."
        )
    return m.group(1)


def check_rate_limit(actor: str, now: float) -> None:
    data = json.loads(RATE_FILE.read_text()) if RATE_FILE.exists() else {}
    recent = [t for t in data.get(actor, []) if now - t < RATE_WINDOW]
    if len(recent) >= RATE_LIMIT and actor != OWNER:
        raise Refusal(
            f"@{actor} has already made {RATE_LIMIT} changes in the last 24 hours. "
            "Thank you for the enthusiasm! Come back tomorrow and stir again. 🌙"
        )
    recent.append(now)
    data[actor] = recent
    # Drop stale users so the file never grows unbounded.
    data = {k: [t for t in v if now - t < RATE_WINDOW] for k, v in data.items()}
    data = {k: v for k, v in data.items() if v}
    RATE_FILE.write_text(json.dumps(data, indent=0, sort_keys=True) + "\n")


def update_readme_marker(marker: str, content: str) -> None:
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(rf"(<!-- {marker}:START -->)(.*?)(<!-- {marker}:END -->)", re.DOTALL)
    if not pattern.search(text):
        return
    README.write_text(pattern.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(3)}", text), encoding="utf-8")


def handles(names: list[str]) -> str:
    return " · ".join(f'<a href="https://github.com/{n}">@{n}</a>' for n in names) if names else "<em>nobody yet, be the first!</em>"


def brewer_credit(state: dict) -> str:
    """The newest brewer and what they added, then the earlier brewers if there are any."""
    last, brewers = state.get("last"), state.get("brewers", [])
    if not last:
        return f"<br><sub>recent brewers: {handles(brewers)}</sub>"
    credit = f"<br><sub>latest: {handles([last['by']])} added {brew.describe(last['ingredients'])}</sub>"
    earlier = [b for b in brewers if b != last["by"]]
    if earlier:
        credit += f"<br><sub>before that: {handles(earlier)}</sub>"
    return credit


def visitors_badge(keys: list[str]) -> str:
    """The visitor counter, in the colour of the newest ingredient on the purple of the books.

    The service writes in white, so both page themes get the light theme's accent: it is the deep one.
    """
    accent = banner.accent(keys[-1], LIGHT) if keys else LIGHT.accent
    page = f"path=https%3A%2F%2Fgithub.com%2F{OWNER}"
    colours = f"labelColor=%23{LIGHT.text[1:]}&countColor=%23{accent[1:]}"
    return (
        f'<a href="https://visitorbadge.io/status?{page}">'
        f'<img src="https://api.visitorbadge.io/api/visitors?{page}&label=visitors&{colours}&style=flat-square" '
        'alt="visitors"></a>'
    )


def refresh_readme(state: dict) -> None:
    history = forest.load_history()
    g_credit = f"<strong>{forest.summary(history)}</strong>" + "".join(
        f"<br><sub>{line}</sub>" for line in forest.credits(history)
    )
    update_readme_marker("GARDEN:CREDITS", g_credit)
    keys = brew.pot(state)
    inside = " · ".join(
        i.label.lower() + (f" ×{keys.count(i.key)}" if keys.count(i.key) > 1 else "")
        for i in brew.INGREDIENTS if i.key in keys
    )
    b_credit = f"<strong>Now brewing: {brew.potion_name(keys)}</strong><br><sub>in the pot: {inside}</sub>{brewer_credit(state)}"
    update_readme_marker("BREW:CREDITS", b_credit)
    update_readme_marker("BREW:VISITORS", visitors_badge(keys))


def render_everything(state: dict) -> None:
    forest.render_all((brew.pot(state) or [None])[-1])  # the state is only saved once everything is drawn
    brew.render_all(state)
    brew.save_state(state)
    refresh_readme(state)


def run(title: str, actor: str, number: int | None, now: float) -> str:
    state = brew.load_state()
    keys = brew.parse_request(parse_title(title))
    if len(keys) > brew.MAX_PER_ISSUE and actor != OWNER:
        raise Refusal(
            f"That is more than {brew.MAX_PER_ISSUE} ingredients in one go: the cauldron would boil over. "
            "Pick your favourites and try again. 🫧"
        )
    check_rate_limit(actor, now)
    added = brew.add(state, keys, actor)
    render_everything(state)
    stamp = number or int(now)
    effects = ", ".join(dict.fromkeys(brew.BY_KEY[k].effect for k in keys))
    return (
        f"🫧 Thank you, @{actor}! You added {added} ({effects}). "
        f"The cauldron now holds a **{brew.potion_name(brew.pot(state))}**.\n\n"
        f"![the banner, freshly brewed](https://raw.githubusercontent.com/{OWNER}/{OWNER}/master/assets/header/brew-dark.svg?v={stamp})\n\n"
        f"That is the banner on [the profile](https://github.com/{OWNER}) now; GitHub can take five minutes to show it. "
        f"You can also [try another recipe]({LIVE_URL}).\n\n"
        "_Closing this issue: it did its job._"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--event")
    ap.add_argument("--title")
    ap.add_argument("--actor", default="local")
    ap.add_argument("--number", type=int)
    ap.add_argument("--render-only", action="store_true")
    ap.add_argument("--refresh-history", action="store_true")
    ap.add_argument("--out", default=os.environ.get("PLAYGROUND_COMMENT_FILE", "comment.md"))
    args = ap.parse_args()

    now = time.time()
    if args.refresh_history:
        forest.refresh_history()
    if args.render_only:
        render_everything(brew.load_state())
        gh_out = os.environ.get("GITHUB_OUTPUT")
        if gh_out:
            with open(gh_out, "a", encoding="utf-8") as f:
                f.write("status=ok\n")
        print("rendered everything from state")
        return 0
    if args.event:
        event = json.loads(Path(args.event).read_text(encoding="utf-8"))
        issue = event["issue"]
        title, actor, number = issue["title"], issue["user"]["login"], issue["number"]
    else:
        title, actor, number = args.title or "", args.actor, args.number

    status = "ok"
    try:
        comment = run(title, actor, number, now)
    except Refusal as e:
        status, comment = "refused", f"🙈 {e}\n\n_Closing this issue without changes._"
    except ValueError as e:
        status, comment = "invalid", f"🤔 {e}\n\n_Closing this issue without changes._"

    Path(args.out).write_text(comment, encoding="utf-8")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"status={status}\n")
    print(f"[{status}] {title!r} by {actor}")
    print(comment)
    return 0


if __name__ == "__main__":
    sys.exit(main())
