"""Tests for christmas_tree.print_christmas_tree and its CLI."""

import io
import unittest
from contextlib import redirect_stdout

from christmas_tree import main, print_christmas_tree


def render(tree_base_size, **kwargs):
    """Run print_christmas_tree and return its stdout as a string."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        print_christmas_tree(tree_base_size, **kwargs)
    return buf.getvalue()


class ChristmasTreeTest(unittest.TestCase):
    def test_rejects_invalid_size(self):
        for bad in (0, -1, -10):
            with self.assertRaises(ValueError):
                print_christmas_tree(bad)

    def test_single_row_tree(self):
        out = render(1, seed=1, deco_char="@", trunk_char="#")
        self.assertEqual(out.splitlines(), ["*", "#"])

    def test_reproducible_with_seed(self):
        out1 = render(10, seed=42)
        out2 = render(10, seed=42)
        self.assertEqual(out1, out2)

    def test_different_seeds_differ(self):
        self.assertNotEqual(render(10, seed=1), render(10, seed=2))

    def test_centered_and_growing_rows(self):
        for n in range(1, 21):
            base = n + (1 if n % 2 == 0 else 0)  # rounded up to odd
            center = base // 2
            out = render(n, seed=7, deco_char="@", trunk_char="#")
            lines = out.splitlines()

            # first row: center spaces then a single star
            self.assertEqual(lines[0], " " * center + "*")
            # trunk: center spaces then '#'
            self.assertEqual(lines[-1], " " * center + "#")
            # no trailing whitespace on any line
            self.assertEqual(out, "".join(line + "\n" for line in lines))

            # left edge moves inward by 1 per row, reaching column 0 at the bottom
            left = [len(line) - len(line.lstrip(" ")) for line in lines[:-1]]
            self.assertEqual(left, list(range(center, -1, -1)))
            # bottom tree row spans the full base width
            self.assertEqual(len(lines[-2]), base)

    def test_custom_characters(self):
        out = render(5, seed=42, deco_char="X", trunk_char="+")
        self.assertEqual(out.splitlines()[0], "  *")
        self.assertEqual(out.splitlines()[-1], "  +")

    def test_trunk_height(self):
        out = render(5, seed=42, trunk_height=3, deco_char="@", trunk_char="#")
        self.assertEqual(out.splitlines()[-3], "  #")
        self.assertEqual(out.splitlines()[-2], "  #")
        self.assertEqual(out.splitlines()[-1], "  #")

    def test_cli_success_returns_zero(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(main(["3", "--seed", "1"]), 0)

    def test_cli_rejects_negative(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            with self.assertRaises(SystemExit) as exc:
                main(["-5"])
        self.assertEqual(exc.exception.code, 2)  # argparse usage error


if __name__ == "__main__":
    unittest.main(verbosity=2)
