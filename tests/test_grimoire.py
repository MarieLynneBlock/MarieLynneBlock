import hashlib
import re
import unittest
import xml.etree.ElementTree as ET
from datetime import date

from generators.library import library  # first: puts generators/ on sys.path
from generators.social import social
from generators.workflow import loop
from nord import THEMES
import curios
import grimoire

README = library.ASSETS.parent / "README.md"


def without_size(images: dict[str, str]) -> dict[str, str]:
    """The images of the study by name, without the size of the slice in it."""
    return {re.sub(r"-\d+x\d+(?=-(?:dark|light)\.svg$)", "", name): drawing for name, drawing in images.items()}


def luminance(colour):
    channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    channels = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in channels]
    return .2126 * channels[0] + .7152 * channels[1] + .0722 * channels[2]


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + .05) / (low + .05)


class GrimoireTests(unittest.TestCase):
    def test_moon_phase_matches_known_dates(self):
        for day, name in (
            (date(2024, 4, 8), "new moon"), (date(2025, 3, 14), "full moon"), (date(2026, 8, 12), "new moon"),
        ):
            with self.subTest(day=day):
                self.assertEqual(grimoire.moon_name(grimoire.moon_phase(day)), name)

    def test_page_and_cover_colours_are_readable(self):
        for theme in THEMES:
            for colour in (theme.text, theme.muted, theme.accent):
                self.assertGreaterEqual(contrast(colour, theme.bg), 4.5)
                self.assertGreaterEqual(contrast(colour, theme.panel), 4.5)
        for book in library.BOOKS:
            with self.subTest(book=book.key):
                self.assertGreaterEqual(contrast(library.CREAM, book.light), 4.5)
                self.assertGreaterEqual(contrast(book.accent, book.light), 4.5)

    def test_study_is_current_and_holds_every_book(self):
        readme = README.read_text(encoding="utf-8")
        self.assertIn(library.shelf_html(), readme)
        self.assertIsNone(re.search(r">\s+<", library.shelf_html()), "white space would show as gaps in the room")
        images = library.study()
        for name, rendered in images.items():
            with self.subTest(image=name):
                ET.fromstring(rendered)
                self.assertIn(library.FILL, rendered, "rounding would leave steps in the board")
                self.assertTrue((library.OUT_DIR / name).read_text(encoding="utf-8") == rendered, "stale; run library.py")
                width, height = re.search(r'<svg [^>]*?width="(\d+)" height="(\d+)"', rendered).groups()
                self.assertIn(f"-{width}x{height}-", name, "an old image could end up in a slot of another size")
        kept = {path.name for path in library.OUT_DIR.glob("*.svg") if not path.name.startswith("moons-")}
        self.assertEqual(kept, set(images), "files that nothing shows")
        shelf = re.sub(r"-\d+x\d+(?=-(?:dark|light)\.svg)", "", library.shelf_html())
        images = without_size(images)
        for book in library.BOOKS:
            self.assertIn(f"{book.key}-spine-dark.svg", images)
            self.assertIn("prefers-reduced-motion", images[f"{book.key}-spine-dark.svg"])
            released = self.assertIn if book.url else self.assertNotIn
            shown = self.assertIn if book.url or book.preview else self.assertNotIn
            shown(f'id="cover-{book.key}"', images["stand-dark.svg"])
            released(f'<a href="{book.url or "#"}"><picture><source media="(prefers-color-scheme: dark)" '
                     f'srcset="{library.IMAGES}/{book.key}-spine-dark.svg', shelf)
            self.assertEqual("Not available yet." in images[f"{book.key}-spine-dark.svg"], not book.url)
        self.assertNotIn('href=""', library.shelf_html())
        self.assertNotIn('"./assets/library/', readme, "GitHub drops the version from relative links")
        self.assertIn("prefers-reduced-motion", images["stand-dark.svg"])

    def test_books_fit_on_their_boards(self):
        for book in library.BOOKS:
            with self.subTest(book=book.key):
                self.assertGreaterEqual(book.thick, 66 if library.spine_lines(book)[0] else 100)
                self.assertLess(library.SPINE_HEIGHT * library.spine_size(book)[0], library.STOREY - 16)

    def test_study_follows_the_brew_without_redrawing_the_spines(self):
        fern, ember = (without_size(library.study(ingredient=i, moon=m)) for i, m in (("fern", 1), ("ember", 4)))
        self.assertEqual(
            {name for name in fern if fern[name] != ember[name]},
            {f"{part}-{theme.name}.svg" for part in ("stand", "ball", "nook", "wall-1", "wall-2") for theme in THEMES},
        )
        for theme in THEMES:
            for part in ("stand", "ball", "nook", "wall-1", "wall-2"):
                self.assertIn(library.banner.accent("fern", theme), fern[f"{part}-{theme.name}.svg"])

    def test_crystal_ball_stands_between_the_workflow_and_the_other_books(self):
        workflow = tuple(book for book in library.BOOKS if not book.solo)
        solo = tuple(book for book in library.BOOKS if book.solo)
        self.assertEqual(library.BOOKS, workflow + solo)
        for books in (library.BOOKS, workflow * 3 + solo, workflow * 5 + solo):
            order = [piece.book or piece.name for piece in library.layout(books) if piece.book or piece.name == "ball"]
            self.assertEqual(order, [*books[:-len(solo)], "ball", *solo])
            rows = {bool(piece.book.solo): piece.row for piece in reversed(library.layout(books)) if piece.book}
            self.assertGreater(rows[True], max(p.row for p in library.layout(books) if p.book and not p.book.solo))

    def test_curios_make_room_for_books(self):
        self.assertEqual(curios.CREAM, library.CREAM)
        self.assertEqual(curios.HEAD, 16 - library.STOREY)
        for solo, every in ((False, curios.WORKSHOP), (True, curios.MUSIC)):
            self.assertEqual(len(curios.on_board(solo, 440)), len(every))
            for width in range(0, 900, 20):
                with self.subTest(solo=solo, width=width):
                    kept = curios.on_board(solo, width)
                    self.assertLessEqual(sum(curio.left + curio.right for curio in kept), width)
                    self.assertEqual(bool(kept), bool(curios.words(solo, width)))
                    for theme in THEMES:
                        drawing = curios.scene(solo, 0, width, 0, theme, theme.accent)
                        self.assertEqual(bool(kept), bool(drawing))
                        ET.fromstring(f"<svg>{drawing}</svg>")
            self.assertEqual(curios.scene(solo, 0, library.EDGE, 0, THEMES[0], THEMES[0].accent), "")

    def test_every_row_of_the_study_fills_the_page(self):
        workflow, solo = library.BOOKS[:3], library.BOOKS[3:]
        for books in (workflow[:1], library.BOOKS, workflow * 2 + solo, workflow * 3 + solo, workflow * 9 + solo):
            slices = library.layout(books)
            self.assertEqual([piece.book for piece in slices if piece.book], list(books))
            for row in range(slices[-1].row + 1):
                x = 0
                for piece in (piece for piece in slices if piece.row == row):
                    self.assertEqual(piece.x, x)
                    self.assertGreater(piece.pixels, 0)
                    x += piece.pixels
                self.assertEqual(x, library.PAGE)

    def test_moon_rule_glows_with_the_newest_ingredient(self):
        readme = README.read_text(encoding="utf-8")
        for theme in THEMES:
            with self.subTest(theme=theme.name):
                rendered = library.render_rule(theme)
                ET.fromstring(rendered)
                self.assertIn("prefers-reduced-motion", rendered)
                self.assertIn(library.banner.accent("fern", theme), library.render_rule(theme, "fern"))
                path = library.RULE_STEM.with_name(f"moons-{theme.name}.svg")
                self.assertEqual(path.read_text(encoding="utf-8"), rendered)
                version = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
                versions = re.findall(rf"assets/library/{path.name}([^\"]*)", readme)
                self.assertEqual(set(versions), {f"?v={version}"})

    def test_diagram_of_the_loop_is_current_and_holds_every_book_of_the_workflow(self):
        readme = README.read_text(encoding="utf-8")
        for theme in THEMES:
            with self.subTest(theme=theme.name):
                rendered = loop.render(theme)
                ET.fromstring(rendered)
                path = loop.OUT_STEM.with_name(f"loop-{theme.name}.svg")
                self.assertTrue(path.read_text(encoding="utf-8") == rendered, "stale; run loop.py")
                self.assertIn(f"assets/workflow/{path.name}", readme)
        names = {f"{box.first} {box.second}" for box in loop.BOXES}
        for book in library.BOOKS:
            if not book.solo:
                name = book.first + book.second if book.one_word else f"{book.first} {book.second}"
                self.assertTrue(any(drawn.startswith(name) for drawn in names), name)
        self.assertIn(loop.TITLE, readme)

    def test_social_buttons_are_current_and_the_only_ones_kept(self):
        readme = README.read_text(encoding="utf-8")
        expected = set()
        for key, label, width, accent in social.BUTTONS:
            for theme in THEMES:
                rendered = social.render(key, label, width, accent, theme)
                ET.fromstring(rendered)
                path = social.OUT_DIR / f"{key}-{social.EDITION}-{theme.name}.svg"
                self.assertTrue(path.read_text(encoding="utf-8") == rendered, "stale; run social.py")
                self.assertIn(f"assets/social/{path.name}", readme)
                expected.add(path.name)
        self.assertEqual({path.name for path in social.OUT_DIR.iterdir()}, expected, "old editions left behind")

    def test_local_files_and_chapters_linked_in_readme_exist(self):
        readme = README.read_text(encoding="utf-8")
        root = README.parent
        paths = re.findall(r'(?:src|srcset)="\./([^"?]+)', readme) + re.findall(r"\]\(((?:generators|\.github)[^)]*)\)", readme)
        self.assertTrue(paths)
        for path in paths:
            self.assertTrue((root / path).exists(), path)
        slugs = {
            re.sub(r"[^\w\- ]", "", heading.lower()).strip().replace(" ", "-")
            for heading in re.findall(r"^#+ (.+)$", readme, re.M)
        }
        for anchor in re.findall(r'href="#([^"]+)"', readme):
            self.assertIn(anchor, slugs)


if __name__ == "__main__":
    unittest.main()
