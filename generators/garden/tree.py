"""Render a commit-history tree with one limb per active season-year."""

from __future__ import annotations

import math
import random
import re
from datetime import date

from generators.garden import berries, forest_floor, lsystem, sky as night_sky
import grimoire
from nord import Theme, esc, svg_open, text

Point = tuple[float, float]
Palette = tuple[list[str], list[str]]

# Flat wood that stands out against the background, like ink on paper.
WOOD = {"dark": "#B4A9C6", "light": "#3A2A4C"}
# The highest the crown may reach, leaving clear space below the title.
CROWN_CEILING = 60
MONTHS =("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _ratio(value: int, maximum: int) -> float:
    return math.log1p(value) / math.log1p(maximum)


def _bezier(p0: Point, p1: Point, p2: Point, p3: Point, t: float) -> Point:
    u = 1 - t
    return (
        u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
        u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
    )


def _ribbon(points: list[Point], widths: list[float], fill: str) -> str:
    left, right = [], []
    for index, (x, y) in enumerate(points):
        a = points[max(index - 1, 0)]
        b = points[min(index + 1, len(points) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        norm = math.hypot(dx, dy) or 1
        nx, ny = -dy / norm * widths[index] / 2, dx / norm * widths[index] / 2
        left.append(f"{x + nx:.1f} {y + ny:.1f}")
        right.append(f"{x - nx:.1f} {y - ny:.1f}")
    return f'<path d="M{"L".join(left)}L{"L".join(reversed(right))}Z" fill="{fill}"/>'


# Per season: share of tips in leaf, leaves per tip, leaf size.
FOLIAGE = {
    "winter": (.5, 1, .8),
    "spring": (1.0, 2, 1.0),
    "summer": (1.0, 3, 1.0),
    "autumn": (.85, 2, 1.05),
}


def _season_growth(
    year: int, season: str, count: int, maximum: int, season_index: int,
    origin: Point, heading: float, girth: float, palette: Palette, wood: str,
    bounds: tuple[float, float, float], detail: float,
) -> tuple[str, float]:
    """Draw one season's growth; returns its markup and the highest y it reaches."""
    ratio = _ratio(count, maximum)
    iterations = max(1, round((4 + 4.4 * ratio) * detail**.45))
    rng = random.Random(year * 4 + season_index)
    segments, leaves = lsystem.turtle(lsystem.expand(iterations), heading, rng)
    if not segments or not leaves:
        raise RuntimeError(f"No drawable seasonal growth for {season} {year}")
    coordinates = [
        (x, y)
        for segment in segments
        for x, y in ((segment[0], segment[1]), (segment[2], segment[3]))
    ]
    reach = max(math.hypot(x, y) for x, y in coordinates)
    scale = (46 + 96 * ratio) / reach
    left, right, bottom = bounds
    if not (left < origin[0] < right and origin[1] < bottom):
        raise RuntimeError(f"Seasonal growth origin is outside the canvas for {season} {year}")
    min_x, max_x = min(x for x, _ in coordinates), max(x for x, _ in coordinates)
    max_y = max(y for _, y in coordinates)
    # Keep unusually wide growth inside the artwork and away from the legend.
    # Upward growth is never squashed: the canvas grows taller to fit the crown instead.
    margin = 10
    for distance, extent in (
        (origin[0] - left - margin, -min_x), (right - origin[0] - margin, max_x),
        (bottom - origin[1] - margin, max_y),
    ):
        if extent > 0:
            scale = min(scale, max(distance, 0) / extent)

    def transform(x: float, y: float) -> Point:
        return (round(origin[0] + scale * x, 1), round(origin[1] + scale * y, 1))

    paths: dict[int, list[str]] = {}
    ends: dict[int, Point] = {}
    highest = origin[1]
    for x1, y1, x2, y2, forks in segments:
        start, end = transform(x1, y1), transform(x2, y2)
        highest = min(highest, start[1], end[1])
        move = "" if ends.get(forks) == start else f"M{start[0]} {start[1]}"
        paths.setdefault(forks, []).append(f"{move}L{end[0]} {end[1]}")
        ends[forks] = end

    title = f"{season} {year}: {count} public commit contributions"
    parts = [f'<g class="season" data-season="{season}" data-commits="{count}"><title>{esc(title)}</title>']
    thickness = min(girth * .9, 1.6 + 3 * ratio)
    for forks, commands in sorted(paths.items()):
        stroke = max(.45, thickness * lsystem.WIDTH_DECAY**forks)
        parts.append(
            f'<path d="{"".join(commands)}" fill="none" stroke="{wood}" '
            f'stroke-width="{stroke:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )

    share, cluster, size = FOLIAGE[season]
    if detail < .5:
        cluster = 1
    tips = rng.sample(leaves, max(1, round(len(leaves) * share)))
    colours = palette[1]
    length = (4.6 + 1.6 * ratio) * size
    # Leaves are short flat strokes fanned out from each twig's tip.
    strokes: dict[str, list[str]] = {}
    for x, y, twig in tips:
        tx, ty = transform(x, y)
        for leaf in range(cluster):
            angle = math.radians(twig + (rng.uniform(-55, 55) if leaf else rng.uniform(-12, 12)))
            span = length * rng.uniform(.75, 1.15)
            highest = min(highest, ty + math.sin(angle) * span)
            strokes.setdefault(rng.choice(colours), []).append(
                f"M{tx:.1f} {ty:.1f}l{math.cos(angle) * span:.1f} {math.sin(angle) * span:.1f}"
            )
    leaf_width = (2.1 + .8 * ratio) * size
    parts.append('<g class="leaves">')
    for colour, commands in sorted(strokes.items()):
        parts.append(
            f'<path d="{"".join(commands)}" fill="none" stroke="{colour}" '
            f'stroke-width="{leaf_width:.1f}"/>'
        )
    parts.append("</g></g>")
    return "".join(parts), highest - leaf_width / 2


def _legend(seasons: tuple[str, ...], palettes: dict[str, Palette], theme: Theme, y: float) -> str:
    parts = []
    for index, season in enumerate(seasons):
        x = 28 + index * 110
        parts.append(f'<g class="legend-marker" data-legend-season="{season}">')
        for marker, colour in enumerate(palettes[season][1]):
            cx = x + (marker - 1) * 5
            if season == "winter":
                parts.append(
                    f'<path d="M{cx - 2} {y}h4M{cx} {y - 2}v4" fill="none" '
                    f'stroke="{colour}" stroke-width="1.5" stroke-linecap="round"/>'
                )
            elif season == "summer":
                parts.append(
                    f'<ellipse cx="{cx}" cy="{y}" rx="3" ry="2" fill="{colour}" '
                    f'transform="rotate(-35 {cx} {y})"/>'
                )
            elif season == "autumn":
                parts.append(
                    f'<path d="M{cx} {y - 3}l3 3l-3 3l-3 -3Z" fill="{colour}"/>'
                )
            else:
                parts.append(f'<circle cx="{cx}" cy="{y}" r="2.7" fill="{colour}"/>')
        parts.append("</g>")
        parts.append(text(x + 12, y + 4, season, theme.text, 11, weight="bold"))
    return "".join(parts)


def validate_history(years: list[dict], seasons: tuple[str, ...]) -> list[int]:
    if not years:
        raise ValueError("Commit history has no season-years")
    if any(isinstance(year["year"], bool) or not isinstance(year["year"], int) for year in years):
        raise ValueError("Commit history season-years must be integers")
    if any(a["year"] >= b["year"] for a, b in zip(years, years[1:])):
        raise ValueError("Commit history season-years must be strictly increasing")

    totals = []
    for year in years:
        if set(year["seasons"]) != set(seasons):
            raise ValueError(f"Invalid seasons in season-year {year['year']}")
        counts = [year["seasons"][season]["commits"] for season in seasons]
        if any(isinstance(count, bool) or not isinstance(count, int) or count < 0 for count in counts):
            raise ValueError(f"Invalid commit count in season-year {year['year']}")
        totals.append(sum(counts))
    return totals


def _compact(image: str) -> str:
    """Write path coordinates as briefly as SVG allows, without moving any of them."""
    def shorten(match: re.Match[str]) -> str:
        path = re.sub(r"(\d)\.0(?!\d)", r"\1", match.group(1))
        path = re.sub(r"(?<![\d.])0\.(?=\d)", ".", path)
        return f' d="{path.replace(" -", "-")}"'
    return re.sub(r' d="([^"]*)"', shorten, image)


def render(history: dict, theme: Theme, seasons: tuple[str, ...], summary: str) -> str:
    for detail in (1.0, .75, .5, .25, .1, .05):
        image, crown = _render(history, theme, seasons, summary, detail, 0)
        # The layout hangs from the ground, so extra headroom shifts the whole tree
        # down without changing its shape; grow the canvas until the crown fits.
        headroom = max(0, math.ceil(CROWN_CEILING - crown))
        if headroom:
            image, _ = _render(history, theme, seasons, summary, detail, headroom)
        image = _compact(image)
        if len(image.encode("utf-8")) < lsystem.MAX_BYTES:
            return image
    raise OverflowError(
        f"Commit tree exceeds the {lsystem.MAX_BYTES:,}-byte image limit even at minimum detail"
    )


def _render(
    history: dict, theme: Theme, seasons: tuple[str, ...], summary: str, detail: float, headroom: int,
) -> tuple[str, float]:
    """Render the tree with headroom extra pixels above it; returns the image and its crown's top y."""
    years = history["years"]
    pull_requests = history.get("pull_requests", [])
    sky = history.get("sky")
    totals = validate_history(years, seasons)
    maximum_year = max(totals)
    maximum_season = max(
        year["seasons"][season]["commits"] for year in years for season in seasons
    )
    palettes = lsystem.LIGHT_SEASON_PALETTES if theme.name == "light" else lsystem.SEASON_PALETTES
    wood = WOOD[theme.name]

    width = 900
    height = 570 + max(0, 18 * (len(years) - 1) - 196) + headroom
    centre, base, top = width / 2, height - 98, 214 + headroom
    if pull_requests:
        height += 18  # room for the berry caption
    if sky:
        night_sky.validate(sky)
        height += 18  # and for the sky's
    crown = math.inf
    rng = random.Random(years[0]["year"])
    title = f"Commit tree for {history['login']}: {summary}"
    description = (
        "Each active season-year is a limb with seasonal foliage. "
        "The oldest year is at the roots, the newest at the crown, and empty years are knots. "
        "Winter starts in the previous December."
    )
    if pull_requests:
        description += f" Beside the tree stand berry bushes. {berries.caption(pull_requests)}"
    if sky:
        description += f" {night_sky.caption(sky)}"
    parts = [svg_open(width, height, theme, title), f"<desc>{esc(description)}</desc>"]
    parts.append(
        "<style>"
        "@keyframes sway{0%,100%{transform:rotate(-.5deg)}50%{transform:rotate(.5deg)}}"
        ".limb{animation:sway 9s ease-in-out infinite}"
        + forest_floor.CSS + (night_sky.CSS if sky else "") + grimoire.font_css("roman", "italic") +
        "@media(prefers-reduced-motion:reduce){.limb{animation:none}}"
        "</style>"
    )
    through = date.fromisoformat(history["through"])
    phase = grimoire.moon_phase(through)
    if sky:
        parts.append(forest_floor.backdrop(
            width, base, phase, theme, night_sky.glow(sky["week"]),
            night_sky.stars(sky["stars"], width, base - 205, theme),
        ))
    else:
        parts.append(forest_floor.backdrop(width, base, phase, theme))
    parts.append(
        f'<text x="28" y="42" fill="{theme.text}" font-family="{grimoire.SERIF}" font-size="30">'
        f'The Witch <tspan font-style="italic" fill="{theme.accent}">Forest</tspan></text>'
    )
    parts.append(forest_floor.earth(width, base, height, theme))

    spacing = (base - 62 - top) / max(len(years) - 1, 1)
    anchors = [top if len(years) == 1 else base - 62 - index * spacing for index in range(len(years))]

    # Each limb grows on the lighter side of the tree, and the trunk leans away from it.
    sides: dict[int, int] = {}
    weight = 0.0
    for index, total in enumerate(totals):
        if total:
            side = -1 if weight >= 0 else 1
            if sides and abs(weight) < .35:
                side = -list(sides.values())[-1]
            sides[index] = side
            weight += side * _ratio(total, maximum_year)
    knots = [(centre, base + 2.0), (centre, base - 34.0)]
    drift, slope = 0.0, 0.0
    for index, y in enumerate(anchors):
        drift += slope * (knots[-1][1] - y)
        drift = max(-44.0, min(44.0, drift))
        knots.append((centre + drift, y))
        if index in sides:
            slope = slope * .45 - sides[index] * (.14 + .28 * _ratio(totals[index], maximum_year)) + rng.uniform(-.04, .04)

    def spline(y: float) -> float:
        for (x1, y1), (x2, y2) in zip(knots, knots[1:]):
            if y >= y2:
                return x1 + (x2 - x1) * (y1 - y) / (y1 - y2)
        return knots[-1][0]

    crown = knots[-1][1]
    trunk = [(spline(y), y) for y in (base + 2 + (crown - base - 2) * step / 200 for step in range(201))]
    for _ in range(2):  # soften the corners where the trunk forks
        trunk = [
            (sum(x for x, _ in trunk[max(i - 6, 0):i + 7]) / len(trunk[max(i - 6, 0):i + 7]), y)
            for i, (_, y) in enumerate(trunk)
        ]

    def trunk_x(y: float) -> float:
        return min(trunk, key=lambda point: abs(point[1] - y))[0]

    rows = []
    limbs = []
    for index, (year, total, y) in enumerate(zip(years, totals, anchors)):
        x = trunk_x(y)
        rows.append((year, total, x, y))
        if total:
            limbs.append((index, year, total, x, y))

    branches = []
    for order, (index, year, total, x, y) in enumerate(limbs):
        ratio = _ratio(total, maximum_year)
        side = sides[index]
        height_fraction = .5 if len(years) == 1 else index / (len(years) - 1)
        leader = order == len(limbs) - 1 and len(limbs) > 1
        lean = (10 if leader else 66 - 44 * height_fraction) + rng.uniform(-5, 5)
        length = (60 + 125 * ratio) * (1 - .35 * height_fraction)

        def direction(degrees: float) -> Point:
            return (side * math.sin(math.radians(degrees)), -math.cos(math.radians(degrees)))

        out, aim, up = direction(lean + 8), direction(lean), direction(max(lean - 10, 0))
        # Keep upper limbs short enough that their foliage crowns the tree rather than towering over it.
        length = min(length, (y - (top - 70)) / -aim[1], (width / 2 - 90) / abs(aim[0] or 1))
        end = (x + aim[0] * length, y + aim[1] * length)
        c1 = (x + out[0] * length * .4, y + out[1] * length * .4)
        c2 = (end[0] - up[0] * length * .32, end[1] - up[1] * length * .32)
        curve = [_bezier((x, y), c1, c2, end, step / 16) for step in range(17)]
        crown = min(crown, *(point[1] for point in curve))
        thickness = 3 + 6 * ratio
        widths = [1.2 + (thickness - 1.2) * (1 - step / 16) for step in range(17)]
        motion_rng = random.Random(year["year"] * 97)
        duration = 7 + motion_rng.uniform(0, 3)
        delay = motion_rng.uniform(0, duration)
        label = f"{year['year']} season-year: {total} public commit contributions"
        branch = [
            f'<g class="limb" data-year="{year["year"]}" data-commits="{total}" data-anchor-y="{y:.1f}" '
            f'style="transform-origin:{x:.1f}px {y:.1f}px;animation-duration:{duration:.1f}s;'
            f'animation-delay:-{delay:.1f}s"><title>{esc(label)}</title>',
            _ribbon(curve, widths, wood),
        ]
        active = [
            (season, year["seasons"][season]["commits"])
            for season in seasons if year["seasons"][season]["commits"]
        ]
        # The year's last season carries the limb on; earlier ones fork off on alternating sides.
        for slot, (season, count) in enumerate(active):
            last = slot == len(active) - 1
            t = 1.0 if last else .34 + .5 * slot / max(len(active) - 2, 1) + rng.uniform(-.03, .03)
            if len(active) == 2 and not last:
                t = .55 + rng.uniform(-.03, .03)
            position = round(min(t, 1.0) * 16)
            origin = curve[position]
            a, b = curve[max(position - 1, 0)], curve[min(position + 1, 16)]
            heading = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            if not last:
                fork = -side if slot % 2 == 0 else side
                heading += fork * (38 + rng.uniform(-8, 8))
            growth, highest = _season_growth(
                year["year"], season, count, maximum_season, seasons.index(season),
                origin, heading, widths[position], palettes[season], wood,
                (20, width - 20, base - 12), detail,
            )
            branch.append(growth)
            crown = min(crown, highest)
        branch.append("</g>")
        branches.append("".join(branch))

    # The trunk's girth carries the combined width of all limbs above it.
    limb_widths = [(y, 3 + 6 * _ratio(total, maximum_year)) for _, _, total, _, y in limbs]
    widths = [
        math.sqrt(3**2 + sum(w**2 for limb_y, w in limb_widths if limb_y < y)) * 1.05
        for _, y in trunk
    ]
    parts.extend(branches)
    tip_x, tip_y = trunk[-1]
    crown = min(crown, tip_y - widths[-1] / 2)
    parts.append(
        f'<g class="trunk">{_ribbon(trunk, widths, wood)}'
        f'{forest_floor.roots(trunk[0][0], max(widths[0] / 2, 3), width, base, wood)}'
        f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="{widths[-1] / 2:.1f}" fill="{wood}"/></g>'
    )

    for year, total, x, y in rows:
        if not total:
            label = f"{year['year']} season-year: no public commit contributions"
            parts.append(
                f'<g class="quiet-year" data-year="{year["year"]}" data-commits="0" data-anchor-y="{y:.1f}">'
                f'<title>{esc(label)}</title><ellipse cx="{x:.1f}" cy="{y:.1f}" rx="1.6" ry="3.2" '
                f'fill="{theme.bg}"/></g>'
            )
    if not maximum_year:
        parts.append(text(width / 2, 130, "No public commit contributions recorded yet.", theme.muted, 13, anchor="middle"))

    parts.append(berries.render(
        pull_requests, history["login"], lambda x: forest_floor.ground(x, width, base) + 2, theme,
    ))
    parts.append(forest_floor.inhabitants(width, base, theme))
    parts.append(_legend(seasons, palettes, theme, base + 34))
    parts.append(text(
        28, base + 68,
        "Oldest at the roots; newest in the crown. Size reflects activity on a logarithmic scale. "
        f"Moon that night: {grimoire.moon_name(phase)}.",
        theme.muted, 10,
    ))
    through_text = f"{through.day} {MONTHS[through.month - 1]} {through.year}"
    parts.append(text(
        28, base + 86,
        f"Public commit contributions through {through_text} UTC. Winter begins in the previous December; empty years are knots.",
        theme.muted, 10,
    ))
    if pull_requests:
        parts.append(berries.legend(theme, 568, base + 34))
        parts.append(text(28, base + 104, berries.caption(pull_requests), theme.muted, 10))
    if sky:
        parts.append(text(28, base + (122 if pull_requests else 104), night_sky.caption(sky), theme.muted, 10))
    parts.append("</svg>")
    return "".join(parts), crown
