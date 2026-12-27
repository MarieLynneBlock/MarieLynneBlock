import hashlib
import json
import re
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from unittest.mock import patch

from generators import playground  # first: puts generators/ and generators/brew on sys.path
import banner
import brew
import cauldron
import jars
from nord import LIGHT, THEMES, contrast
from maker import steam
from toolbox import toolbox


def state_with(*keys: str) -> dict:
    return {"pot": [{"ingredient": k, "by": "someone"} for k in keys], "added": 0, "brewers": [], "last": {}, "moon": 4}


def without_colours(svg: str) -> str:
    """The drawing itself, minus the potion's name and colour."""
    return re.sub(r'aria-label="[^"]*"|<title>.*?</title>|--accent:#\w+', "", svg)


class RulesTests(unittest.TestCase):
    def test_request_accepts_one_or_more_known_ingredients(self):
        self.assertEqual(brew.parse_request("Stardust"), ["stardust"])
        self.assertEqual(brew.parse_request("ember, rune  fern"), ["ember", "rune", "fern"])

    def test_bad_requests_are_rejected_without_echoing_them(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            brew.parse_request("  ")
        with self.assertRaises(ValueError) as caught:
            brew.parse_request("stardust @everyone")
        self.assertNotIn("everyone", str(caught.exception))

    def test_oldest_ingredient_boils_off(self):
        state = state_with("fern", *["ember"] * (brew.POT_SIZE - 1))
        self.assertEqual(brew.add(state, ["rune"], "visitor"), "rune")
        self.assertEqual(brew.pot(state), ["ember"] * (brew.POT_SIZE - 1) + ["rune"])
        self.assertEqual(state["pot"][-1]["by"], "visitor")
        self.assertEqual(state["brewers"], ["visitor"])

    def test_potion_is_named_after_the_strongest_and_ties_go_to_the_newest(self):
        self.assertEqual(brew.potion_name([]), "Plain Water")
        self.assertEqual(brew.potion_name(["ember"]), "Essence of Dragon's Breath")
        self.assertEqual(brew.potion_name(["ember", "ember", "rune"]), "Recursive Tincture of Dragon's Breath")
        self.assertEqual(brew.potion_name(["ember", "rune"]), "Smouldering Tincture of Unspoken Code")

    def test_moon_index_follows_the_real_moon(self):
        self.assertEqual(brew.moon_index(datetime(2025, 3, 14, tzinfo=timezone.utc)), 4)
        self.assertEqual(brew.moon_index(datetime(2024, 4, 8, tzinfo=timezone.utc)), 0)


class DrawingTests(unittest.TestCase):
    def test_brew_changes_only_the_accent_of_the_banner(self):
        for theme in THEMES:
            svgs = [banner.render(state_with(i.key), theme) for i in brew.INGREDIENTS]
            self.assertEqual(len({without_colours(svg) for svg in svgs}), 1)
            self.assertEqual(len({re.search(r"--accent:[^\"]*", svg).group() for svg in svgs}), len(svgs))

    def test_newest_ingredient_sets_the_accent(self):
        for theme in THEMES:
            svg = banner.render(state_with("ember", "ember", "fern"), theme)
            self.assertIn(f'--accent:{banner.accent("fern", theme)}"', svg)

    def test_any_pot_is_valid_svg_and_respects_reduced_motion(self):
        for theme in THEMES:
            for keys in ([], ["rune"], ["rune"] * 7, [i.key for i in brew.INGREDIENTS][:7]):
                for svg in (banner.render(state_with(*keys), theme), cauldron.render(state_with(*keys), theme)):
                    ET.fromstring(svg)
                    self.assertIn("prefers-reduced-motion", svg)

    def test_preview_has_the_accent_and_every_moon(self):
        for theme in THEMES:
            preview = banner.render_preview(theme)
            self.assertIn("--accent:", preview)
            self.assertEqual(preview.count("data-moon="), 8)

    def test_published_files_are_current(self):
        state = brew.load_state()
        for theme in THEMES:
            files = {
                banner.OUT_STEM.with_name(f"brew-{theme.name}.svg"): banner.render(state, theme),
                cauldron.OUT_STEM.with_name(f"cauldron-{theme.name}.svg"): cauldron.render(state, theme),
                banner.PREVIEW_STEM.with_name(f"banner-{theme.name}.svg"): banner.render_preview(theme),
                **{jars.OUT_DIR / f"{i.key}-{theme.name}.svg": jars.render(i, theme) for i in brew.INGREDIENTS},
                **{jars.OUT_DIR / f"shelf-{i.key}-{theme.name}.svg": jars.render_slice(n, theme)
                   for n, i in enumerate(brew.INGREDIENTS)},
            }
            for path, expected in files.items():
                with self.subTest(path=path.name):
                    ET.fromstring(expected)
                    self.assertTrue(path.read_text(encoding="utf-8") == expected, "stale; run python generators/brew/brew.py")
        self.assertEqual(brew.PAGE_DATA.read_text(encoding="utf-8"), brew.page_data())


    def test_every_ingredient_has_a_vessel_that_respects_reduced_motion(self):
        self.assertEqual(list(jars.VESSELS), [i.key for i in brew.INGREDIENTS])
        for theme in THEMES:
            for index in range(len(brew.INGREDIENTS)):
                self.assertIn("prefers-reduced-motion", jars.render_slice(index, theme))

    def test_a_row_of_jars_is_as_wide_as_the_page(self):
        x = 0
        for column in range(jars.PER_ROW):
            left, width = jars.edges(column)
            self.assertEqual(left, x)
            x += width
        self.assertEqual(x, jars.library.PAGE)
        self.assertEqual(len(brew.INGREDIENTS) % jars.PER_ROW, 0, "a half-empty row would leave a hole in the room")

    def test_accents_are_readable(self):
        for theme in THEMES:
            for item in brew.INGREDIENTS:
                with self.subTest(theme=theme.name, ingredient=item.key):
                    for cover in banner.COVER[theme.name]:
                        self.assertGreaterEqual(contrast(banner.accent(item.key, theme), cover), 4.5)


class ReadmeTests(unittest.TestCase):
    readme = banner.README_PATH.read_text(encoding="utf-8")

    def test_banner_and_cauldron_links_carry_the_current_version(self):
        for stem in (banner.OUT_STEM, cauldron.OUT_STEM):
            links = re.findall(rf"assets/{stem.parent.name}/{stem.name}-(\w+)\.svg\?v=(\w+)", self.readme)
            self.assertEqual([theme for theme, _ in links], ["dark", "light", "dark"])
            for theme, version in links:
                path = stem.with_name(f"{stem.name}-{theme}.svg")
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest()[:16], version)

    def test_room_is_current_and_has_no_gaps(self):
        self.assertIn(jars.room_html(), self.readme)
        self.assertIsNone(re.search(r">\s+<", jars.room_html()), "white space would show as gaps in the room")

    def test_every_ingredient_has_a_jar_that_opens_a_readable_issue(self):
        titles = re.findall(r"issues/new\?title=brew%3A%20(\w+)&", self.readme)
        self.assertEqual(titles, [i.key for i in brew.INGREDIENTS])

    def test_credits_name_the_current_potion(self):
        self.assertIn(f"Now brewing: {brew.potion_name(brew.pot(brew.load_state()))}", self.readme)

    def test_visitors_badge_wears_the_newest_ingredient(self):
        self.assertIn(playground.visitors_badge(brew.pot(brew.load_state())), self.readme)
        for keys in ([], *([key] for key in brew.BY_KEY)):
            with self.subTest(keys=keys):
                label, count = re.findall(r"Color=%23(\w{6})", playground.visitors_badge(keys))
                self.assertEqual(f"#{count}", banner.accent(keys[0], LIGHT) if keys else LIGHT.accent)
                for colour in (label, count):
                    self.assertGreaterEqual(contrast(f"#{colour}", "#FFFFFF"), 4.5)


class ToolboxTests(unittest.TestCase):
    def test_published_toolbox_glows_with_the_newest_ingredient(self):
        readme = playground.README.read_text(encoding="utf-8")
        newest = brew.pot(brew.load_state())[-1]
        for theme in THEMES:
            with self.subTest(theme=theme.name):
                path = toolbox.OUT_STEM.with_name(f"toolbox-{theme.name}.svg")
                published = path.read_text(encoding="utf-8")
                self.assertTrue(published == toolbox.render(toolbox.load_config(), theme, newest), "stale; run toolbox.py")
                self.assertIn(banner.accent(newest, theme), published)
                version = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
                self.assertEqual(set(re.findall(rf"assets/toolbox/{path.name}([^\"]*)", readme)), {f"?v={version}"})

    def test_any_brew_colours_the_toolbox(self):
        for key in (None, *brew.BY_KEY):
            for theme in THEMES:
                with self.subTest(ingredient=key, theme=theme.name):
                    rendered = toolbox.render(toolbox.load_config(), theme, key)
                    ET.fromstring(rendered)
                    self.assertIn("prefers-reduced-motion", rendered)
                    self.assertIn(banner.accent(key, theme) if key else theme.accent, rendered)

    def test_published_steam_emblems_glow_with_the_newest_ingredient(self):
        newest = brew.pot(brew.load_state())[-1]
        readme = banner.README_PATH.read_text(encoding="utf-8")
        for theme in THEMES:
            with self.subTest(theme=theme.name):
                path = steam.OUT_STEM.with_name(f"steam-{theme.name}.svg")
                self.assertTrue(path.read_text(encoding="utf-8") == steam.render(theme, newest), "stale; run steam.py")
                version = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
                self.assertEqual(set(re.findall(rf"assets/maker/{path.name}([^\"]*)", readme)), {f"?v={version}"})

    def test_any_brew_colours_the_steam_emblems(self):
        self.assertEqual("".join(emblem.name[0] for emblem in steam.EMBLEMS), "STEAM")
        for key in (None, *brew.BY_KEY):
            for theme in THEMES:
                with self.subTest(ingredient=key, theme=theme.name):
                    rendered = steam.render(theme, key)
                    ET.fromstring(rendered)
                    self.assertIn("prefers-reduced-motion", rendered)
                    self.assertIn(banner.accent(key, theme) if key else theme.accent, rendered)

    def test_every_tool_has_an_icon(self):
        for category in toolbox.load_config():
            for item in category["items"]:
                slug = item.get("icon", "")
                self.assertTrue(toolbox.logo(slug) or slug in toolbox.glyphs.DRAWINGS, item["name"])

    def test_every_tool_has_a_pill_that_fits_in_the_room(self):
        config = toolbox.load_config()
        for category, shelf in zip(config, toolbox.layout(config), strict=True):
            self.assertEqual([pill.name for pill in shelf.pills], [item["name"] for item in category["items"]])
            for pill in shelf.pills:
                self.assertLessEqual(pill.x + pill.width, toolbox.ROOM - toolbox.MARGIN)
                self.assertLess(pill.y + toolbox.PILL, shelf.base)
            for one, other in zip(shelf.pills, shelf.pills[1:]):
                self.assertTrue(other.y > one.y or other.x > one.x + one.width, "pills overlap")


class RequestTests(unittest.TestCase):
    def run_request(self, title: str, actor: str) -> tuple[str, dict]:
        state = state_with("fern")
        with (
            patch.object(playground.brew, "load_state", return_value=state),
            patch.object(playground, "check_rate_limit"),
            patch.object(playground, "render_everything"),
        ):
            return playground.run(title, actor, 7, 1000), state

    def test_visitor_is_told_what_changed(self):
        comment, state = self.run_request("brew: nightshade", "visitor")
        self.assertIn("nightshade (dusky violet)", comment)
        self.assertIn(brew.potion_name(["fern", "nightshade"]), comment)
        # The workflow swaps this for the commit it pushed, so that the reply shows its own banner.
        self.assertIn("/master/assets/header/brew-dark.svg", comment)
        self.assertEqual(state["last"], {"by": "visitor", "ingredients": ["nightshade"]})
        json.dumps(state)

    def test_the_latest_brewer_is_credited_once(self):
        state = {"brewers": ["visitor"], "last": {"by": "visitor", "ingredients": ["ember"]}}
        credit = playground.brewer_credit(state)
        self.assertEqual(credit.count("@visitor"), 1)
        self.assertNotIn("before that", credit)

        state["brewers"].append("earlier")
        credit = playground.brewer_credit(state)
        self.assertEqual(credit.count("@visitor"), 1)
        self.assertIn("@earlier", credit.split("before that")[1])

    def test_only_the_owner_can_overfill_the_ladle(self):
        recipe = "brew: " + " ".join(["ember"] * (brew.MAX_PER_ISSUE + 1))
        with self.assertRaisesRegex(playground.Refusal, "more than"):
            self.run_request(recipe, "visitor")
        _, state = self.run_request(recipe, playground.OWNER)
        self.assertEqual(len(state["pot"]), brew.MAX_PER_ISSUE + 2)


if __name__ == "__main__":
    unittest.main()
