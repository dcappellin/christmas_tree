"""Tests for christmas_tree.print_christmas_tree and its CLI."""

import io
import os
import re
import unittest
from contextlib import redirect_stdout
from unittest import mock

from christmas_tree import BColors, main, print_christmas_tree

# Matches ANSI escape sequences like "\x1b[93m".
ANSI = re.compile(r"\x1b\[[0-9;]*m")


class TtyStringIO(io.StringIO):
    """StringIO that pretends to be a terminal."""

    def isatty(self) -> bool:
        return True


def render(tree_base_size, **kwargs):
    """Run print_christmas_tree and return its stdout as a string."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        print_christmas_tree(tree_base_size, **kwargs)
    return buf.getvalue()


def plain(text):
    """Strip ANSI color codes so layout can be asserted character by character."""
    return ANSI.sub("", text)


class ChristmasTreeTest(unittest.TestCase):
    def test_rejects_invalid_size(self):
        for bad in (0, -1, -10):
            with self.assertRaises(ValueError):
                print_christmas_tree(bad)

    def test_single_row_tree(self):
        # size 1 -> star, one row, trunk (center = 0)
        out = plain(render(1, seed=1, deco_char="@", trunk_char="#"))
        self.assertEqual(out.splitlines(), ["★", "*", "#"])

    def test_reproducible_with_seed(self):
        self.assertEqual(render(10, seed=42), render(10, seed=42))

    def test_different_seeds_differ(self):
        self.assertNotEqual(render(10, seed=1), render(10, seed=2))

    def test_centered_and_growing_rows(self):
        for n in range(1, 21):
            base = n + (1 if n % 2 == 0 else 0)  # rounded up to odd
            center = base // 2
            out = plain(render(n, seed=7, deco_char="@", trunk_char="#"))
            lines = out.splitlines()

            # star centered on top, then the tree rows, then the trunk
            self.assertEqual(lines[0], " " * center + "★")
            self.assertRegex(lines[-1], r"^ {" + str(center) + r"}#$")
            # no blank lines and no trailing whitespace anywhere
            self.assertTrue(all(line == line.rstrip() for line in lines))

            rows = lines[1:-1]
            # left edge moves inward by 1 per row, reaching column 0 at the bottom
            left = [len(line) - len(line.lstrip(" ")) for line in rows]
            self.assertEqual(left, list(range(center, -1, -1)))
            # bottom tree row spans the full base width
            self.assertEqual(len(rows[-1].strip()), base)

    def test_color_codes_present(self):
        # the star, decorations and trunk each carry their own ANSI color
        out = render(5, seed=42, deco_char="@", trunk_char="#", use_color=True)
        self.assertIn(f"{BColors.YELLOW}★{BColors.ENDC}", out)
        self.assertIn(BColors.RED, out)
        self.assertIn(BColors.DARKYELLOW, out)

    def test_colors_off_when_redirected(self):
        # redirect_stdout gives a non-tty stream: no ANSI codes are emitted
        self.assertNotIn("\x1b", render(5, seed=42))

    def test_use_color_forces_colors(self):
        out = render(5, seed=42, use_color=True)
        self.assertIn(BColors.RED, out)

    def test_auto_color_on_tty(self):
        buf = TtyStringIO()
        with redirect_stdout(buf):
            print_christmas_tree(5, seed=42)
        self.assertIn("\x1b", buf.getvalue())

    def test_no_color_env_var(self):
        buf = TtyStringIO()
        with redirect_stdout(buf), mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            print_christmas_tree(5, seed=42)
        self.assertNotIn("\x1b", buf.getvalue())

    def test_cli_color_flag(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["5", "--seed", "1", "--color"]), 0)
        self.assertIn("\x1b", buf.getvalue())

    def test_cli_no_color_flag(self):
        buf = TtyStringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["5", "--seed", "1", "--no-color"]), 0)
        self.assertNotIn("\x1b", buf.getvalue())

    def test_custom_characters(self):
        out = plain(render(5, seed=42, deco_char="X", trunk_char="+"))
        lines = out.splitlines()
        self.assertEqual(lines[1], "  *")  # first tree row (right after the star)
        self.assertEqual(lines[-1], "  +")

    def test_star_omitted(self):
        # with show_star=False the output matches version 1.0.0 (no star)
        out = plain(render(5, seed=42, show_star=False, deco_char="@", trunk_char="#"))
        lines = out.splitlines()
        self.assertEqual(lines[0], "  *")
        # without show_star the star is present
        self.assertIn("★", plain(render(5, seed=42)))

    def test_cli_no_star_flag(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["5", "--seed", "1", "--no-star"]), 0)
        self.assertNotIn("★", plain(buf.getvalue()))

    def test_trunk_height(self):
        out = plain(render(5, seed=42, trunk_height=3, deco_char="@", trunk_char="#"))
        lines = out.splitlines()
        self.assertEqual(lines[-3], "  #")
        self.assertEqual(lines[-2], "  #")
        self.assertEqual(lines[-1], "  #")

    def test_cli_success_returns_zero(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["3", "--seed", "1"]), 0)

    def test_cli_rejects_negative(self):
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as exc:
            main(["-5"])
        self.assertEqual(exc.exception.code, 2)  # argparse usage error

    def test_cli_rejects_multi_char_deco(self):
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as exc:
            main(["5", "--deco", "XX"])
        self.assertEqual(exc.exception.code, 2)

    def test_function_rejects_negative_trunk_height(self):
        with self.assertRaises(ValueError):
            render(5, seed=42, trunk_height=-1)

    def test_cli_rejects_negative_trunk_height(self):
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as exc:
            main(["5", "--trunk-height", "-1"])
        self.assertEqual(exc.exception.code, 2)

    def test_cli_accepts_zero_trunk_height(self):
        out = render(5, seed=42, trunk_height=0)
        self.assertNotIn("#", plain(out))

    def test_cli_rejects_multi_char_trunk(self):
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as exc:
            main(["5", "--trunk", "++"])
        self.assertEqual(exc.exception.code, 2)


    def test_shadow_appends_column_to_rows(self):
        out = plain(render(7, seed=42, shadow=True))
        lines = out.splitlines()
        # the star and the apex `*` carry no shadow; the trunk neither
        self.assertFalse(lines[0].endswith("░"))   # star
        self.assertTrue(lines[1].endswith("*"))         # apex is bare
        self.assertFalse(lines[1].endswith("░"))
        self.assertFalse(lines[-1].endswith("░"))  # trunk
        for line in lines[2:-1]:
            self.assertIn(line[-1], "░▒▓")
        # the shadow darkens toward the bottom (light from the north-west)
        self.assertTrue(lines[2].endswith("░"))    # first shaded row: lightest
        self.assertTrue(lines[-2].endswith("▓"))   # base row: darkest

    def test_shadow_off_by_default(self):
        self.assertNotIn("░", plain(render(7, seed=42)))

    def test_shadow_color_when_enabled(self):
        out = render(7, seed=42, shadow=True, use_color=True)
        self.assertIn(BColors.DARKGRAY, out)

    def test_three_d_cone_edges(self):
        out = plain(render(7, seed=42, three_d=True))
        rows = out.splitlines()[1:-1]  # skip star and trunk
        # apex row is a single "*"; wider rows are /...backslash
        self.assertEqual(rows[0].strip(), "*")
        for row in rows[1:]:
            stripped = row.strip()
            self.assertTrue(stripped.startswith("/"))
            self.assertTrue(stripped.endswith("\\"))

    def test_three_d_reproducible_with_seed(self):
        self.assertEqual(
            render(7, seed=42, three_d=True),
            render(7, seed=42, three_d=True),
        )

    def test_three_d_and_shadow_combine(self):
        out = plain(render(7, seed=42, three_d=True, shadow=True))
        for row in out.splitlines()[2:-1]:
            self.assertIn(row[-1], "░▒▓")

    def test_cli_shadow_flag(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["7", "--seed", "1", "--shadow"]), 0)
        self.assertIn("░", plain(buf.getvalue()))

    def test_cli_3d_flag(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["7", "--seed", "1", "--3d"]), 0)
        out = plain(buf.getvalue())
        self.assertIn("/", out)
        self.assertIn("\\", out)

    def test_three_d_gradient_is_diagonal_north_west(self):
        # Lit from the north-west: rows get darker toward the bottom, so the
        # base row is darker than the upper rows.
        rows = plain(render(9, seed=42, three_d=True)).splitlines()
        self.assertIn("▒", rows[3])  # upper rows stay light
        self.assertGreater(rows[-2].count("▓"), rows[3].count("▓"))

    def test_cli_light_flag_removed(self):
        # The --light option no longer exists; the NW gradient is the default.
        buf = io.StringIO()
        with redirect_stdout(buf), self.assertRaises(SystemExit) as exc:
            main(["7", "--3d", "--light", "nw"])
        self.assertEqual(exc.exception.code, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
