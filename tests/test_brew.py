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
from nord import THEMES


def state_with(*keys: str) -> dict:
    return {"pot": [{"ingredient": k, "by": "someone"} for k in keys], "added": 0, "brewers": [], "last": {}, "moon": 4}


def ranks(svg: str, key: str) -> list[str]:
    return re.findall(rf'data-ingredient="{key}" data-rank="(\d)"', svg)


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
    def test_each_ingredient_changes_the_banner_and_more_of_it_adds_to_it(self):
        for item in brew.INGREDIENTS:
            with self.subTest(ingredient=item.key):
                one = banner.render(state_with(item.key), THEMES[0])
                three = banner.render(state_with(*[item.key] * 3), THEMES[0])
                self.assertEqual(ranks(one, item.key), ["1"])
                self.assertEqual(ranks(three, item.key), ["1", "2", "3"])
                drawings = [banner.layers({**banner.AT_FLASK, **banner.SKY, **banner.ON_LINE},
                                          brew.counts([item.key] * n), THEMES[0]) for n in range(brew.POT_SIZE + 1)]
                sizes = [len(d) for d in drawings]
                self.assertEqual(sizes, sorted(set(sizes)))

    def test_any_pot_is_valid_svg_and_respects_reduced_motion(self):
        for theme in THEMES:
            for keys in ([], ["rune"], ["rune"] * 7, [i.key for i in brew.INGREDIENTS][:7]):
                for svg in (banner.render(state_with(*keys), theme), cauldron.render(state_with(*keys), theme)):
                    ET.fromstring(svg)
                    self.assertIn("prefers-reduced-motion", svg)

    def test_preview_draws_the_same_layers_as_the_banner(self):
        for theme in THEMES:
            preview = banner.render_preview(theme)
            for item in brew.INGREDIENTS:
                self.assertEqual(len(ranks(preview, item.key)), brew.POT_SIZE)
            svg = banner.render(state_with("rune", "ember", "ember"), theme)
            for layer in re.findall(r'<g data-ingredient=.*?(?=<g data-ingredient=|</g></g>)', svg):
                self.assertIn(layer, preview)
            self.assertEqual(preview.count("data-moon="), 8)

    def test_published_files_are_current(self):
        state = brew.load_state()
        for theme in THEMES:
            files = {
                banner.OUT_STEM.with_name(f"brew-{theme.name}.svg"): banner.render(state, theme),
                cauldron.OUT_STEM.with_name(f"cauldron-{theme.name}.svg"): cauldron.render(state, theme),
                banner.PREVIEW_STEM.with_name(f"banner-{theme.name}.svg"): banner.render_preview(theme),
                **{jars.OUT_DIR / f"{i.key}-{theme.name}.svg": jars.render(i, theme) for i in brew.INGREDIENTS},
            }
            for path, expected in files.items():
                with self.subTest(path=path.name):
                    ET.fromstring(expected)
                    self.assertTrue(path.read_text(encoding="utf-8") == expected, "stale; run python generators/brew/brew.py")
        self.assertEqual(brew.PAGE_DATA.read_text(encoding="utf-8"), brew.page_data())


    def test_pop_colour_is_readable(self):
        def luminance(colour):
            channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            channels = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in channels]
            return .2126 * channels[0] + .7152 * channels[1] + .0722 * channels[2]

        for theme in THEMES:
            high, low = sorted((luminance(banner.POP[theme.name]), luminance(theme.bg)), reverse=True)
            self.assertGreaterEqual((high + .05) / (low + .05), 4.5)


class ReadmeTests(unittest.TestCase):
    readme = banner.README_PATH.read_text(encoding="utf-8")

    def test_banner_and_cauldron_links_carry_the_current_version(self):
        for stem in (banner.OUT_STEM, cauldron.OUT_STEM):
            links = re.findall(rf"assets/{stem.parent.name}/{stem.name}-(\w+)\.svg\?v=(\w+)", self.readme)
            self.assertEqual([theme for theme, _ in links], ["dark", "light", "dark"])
            for theme, version in links:
                path = stem.with_name(f"{stem.name}-{theme}.svg")
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest()[:16], version)

    def test_every_ingredient_has_a_jar_that_opens_a_readable_issue(self):
        titles = re.findall(r"issues/new\?title=brew%3A%20(\w+)&", self.readme)
        self.assertEqual(titles, [i.key for i in brew.INGREDIENTS])

    def test_credits_name_the_current_potion(self):
        self.assertIn(f"Now brewing: {brew.potion_name(brew.pot(brew.load_state()))}", self.readme)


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
        self.assertIn("nightshade (bats)", comment)
        self.assertIn(brew.potion_name(["fern", "nightshade"]), comment)
        self.assertEqual(state["last"], {"by": "visitor", "ingredients": ["nightshade"]})
        json.dumps(state)

    def test_only_the_owner_can_overfill_the_ladle(self):
        recipe = "brew: " + " ".join(["ember"] * (brew.MAX_PER_ISSUE + 1))
        with self.assertRaisesRegex(playground.Refusal, "more than"):
            self.run_request(recipe, "visitor")
        _, state = self.run_request(recipe, playground.OWNER)
        self.assertEqual(len(state["pot"]), brew.MAX_PER_ISSUE + 2)


if __name__ == "__main__":
    unittest.main()
