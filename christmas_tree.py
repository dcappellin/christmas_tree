"""Print a centered ASCII Christmas tree."""

from __future__ import annotations

import argparse
import os
import random
import sys
from typing import Optional


class BColors:
    YELLOW = "\033[93m"
    RED = "\033[91m"
    DARKYELLOW = "\033[33m"
    DARKGRAY = "\033[90m"
    ENDC = "\033[0m"


# Shading ramp: light (sparse) -> dark (dense). The 3D cone uses it diagonally
# (lit from the north-west: top-left bright, bottom-right dark); the shadow
# column uses it vertically, darkening toward the bottom -- the north-west
# light casts the shadow toward the south-east.
SHADE_RAMP = "░▒▓"


def _color_enabled(stream, use_color: Optional[bool]) -> bool:
    """Whether ANSI colors should be emitted.

    ``use_color`` forces the decision when not ``None``; otherwise colors are
    enabled only when ``stream`` is a terminal and the ``NO_COLOR`` environment
    variable is unset (https://no-color.org).
    """
    if use_color is not None:
        return use_color
    if os.environ.get("NO_COLOR"):
        return False
    return stream.isatty()


def _three_d_row(
    width: int,
    deco_char: str,
    rng: random.Random,
    paint,
    row_index: int = 0,
    row_count: int = 1,
) -> list:
    """Build one row of the 3D cone: ``/`` + shaded interior + ``\\``.

    The interior is filled with a diagonal light->dark ramp so the cone looks
    lit from the north-west: the brightness depends on both the column and
    the row (``row_index`` out of ``row_count``), so the top-left is bright
    and the bottom-right dark. ``width // 2`` red decorations replace
    interior characters. The top row (width 1) is just the apex ``*``.
    """
    if width == 1:
        return ["*"]
    y = row_index / (row_count - 1) if row_count > 1 else 0.0
    interior = []
    for j in range(1, width - 1):
        t = 0.5 * (j / (width - 1)) + 0.5 * y
        idx = min(int(t * len(SHADE_RAMP)), len(SHADE_RAMP) - 1)
        interior.append(SHADE_RAMP[idx])
    row = ["/"] + interior + ["\\"]
    for pos in rng.sample(range(1, width - 1), width // 2):
        row[pos] = paint(BColors.RED, deco_char)
    return row


def print_christmas_tree(
    tree_base_size: int,
    *,
    seed: Optional[int] = None,
    deco_char: str = "@",
    trunk_char: str = "#",
    trunk_height: int = 1,
    show_star: bool = True,
    shadow: bool = False,
    three_d: bool = False,
    use_color: Optional[bool] = None,
) -> None:
    """Print a centered ASCII Christmas tree with colors.

    Each row is two columns wider than the previous and its left edge moves one
    column inward, so every row stays centered on the trunk. Decorations are
    colored red and the trunk dark yellow. By default a yellow star is printed on
    top; pass ``show_star=False`` to omit it (like version 1.0.0).

    ``shadow=True`` appends a dark-gray shadow column just to the right of the
    tree rows with width >= 3 (the star ``★`` and the ``*`` apex carry no
    shadow); the column darkens toward the bottom (``░`` -> ``▓``), as the
    north-west light casts the shadow toward the south-east.

    ``three_d=True`` renders the tree as a shaded cone (``/`` and ``\\`` edges
    with a diagonal interior ramp) so it reads as a 3D object lit from the
    north-west: top-left bright, bottom-right dark. The options combine.

    Colors are emitted only when the output stream is a terminal and ``NO_COLOR``
    is unset; pass ``use_color=True``/``False`` to override the auto-detection.

    Raises:
        ValueError: if ``tree_base_size`` is smaller than 1 or ``trunk_height``
        is negative.
    """
    if tree_base_size < 1:
        raise ValueError(f"tree_base_size must be >= 1, got {tree_base_size}")
    if trunk_height < 0:
        raise ValueError(f"trunk_height must be >= 0, got {trunk_height}")

    color = _color_enabled(sys.stdout, use_color)

    def paint(ansi_code: str, text: str) -> str:
        return f"{ansi_code}{text}{BColors.ENDC}" if color else text

    # Local RNG: reproducible output, and we never mutate the global random state.
    rng = random.Random(seed)

    # Round an even base up to the next odd width so the triangle is symmetric.
    base = tree_base_size + 1 if tree_base_size % 2 == 0 else tree_base_size
    center = base // 2

    # Optional yellow star on top, centered exactly like every tree row.
    if show_star:
        print(" " * center + paint(BColors.YELLOW, "★"))

    row_count = (base + 1) // 2  # number of cone rows (steps 1, 3, ..., base)
    row_index = 0
    shade_count = max(row_count - 1, 1)  # rows with width >= 3 carry the shadow
    shade_index = 0
    indent = center
    steps = 1
    while steps <= base:
        if three_d:
            row = _three_d_row(steps, deco_char, rng, paint, row_index, row_count)
        else:
            row = ["*"] * steps
            # Place `steps // 2` decorations at random, distinct positions.
            for pos in rng.sample(range(steps), steps // 2):
                row[pos] = paint(BColors.RED, deco_char)
        line = "".join(row)
        if shadow and steps > 1:
            y = shade_index / (shade_count - 1) if shade_count > 1 else 0.0
            shade = SHADE_RAMP[min(int(y * len(SHADE_RAMP)), len(SHADE_RAMP) - 1)]
            line += paint(BColors.DARKGRAY, shade)
            shade_index += 1
        print(" " * indent + line)
        steps += 2
        indent -= 1
        row_index += 1

    colored_trunk = paint(BColors.DARKYELLOW, trunk_char)
    for _ in range(trunk_height):
        print(" " * center + colored_trunk)


def _positive_int(value: str) -> int:
    """argparse type that accepts only integers >= 1 (usage error otherwise)."""
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not an integer")
    if n < 1:
        raise argparse.ArgumentTypeError(f"'{value}' must be >= 1")
    return n


def _non_negative_int(value: str) -> int:
    """argparse type that accepts only integers >= 0 (usage error otherwise)."""
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not an integer")
    if n < 0:
        raise argparse.ArgumentTypeError(f"'{value}' must be >= 0")
    return n


def _single_char(value: str) -> str:
    """argparse type that accepts exactly one character (usage error otherwise)."""
    if len(value) != 1:
        raise argparse.ArgumentTypeError(
            f"must be exactly one character, got {value!r}"
        )
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Print a centered ASCII Christmas tree.",
        prog="python3 christmas_tree.py",
    )
    parser.add_argument(
        "tree_base_size",
        metavar="N",
        type=_positive_int,
        help="width of the tree base (must be >= 1)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="random seed for reproducible decoration (optional)",
    )
    parser.add_argument(
        "--deco",
        type=_single_char,
        default="@",
        help="character used to decorate the tree (default: @)",
    )
    parser.add_argument(
        "--trunk",
        type=_single_char,
        default="#",
        help="character used for the trunk (default: #)",
    )
    parser.add_argument(
        "--trunk-height",
        type=_non_negative_int,
        default=1,
        metavar="H",
        help="number of trunk lines (default: 1, use 0 to omit)",
    )
    parser.add_argument(
        "--no-star",
        action="store_false",
        dest="show_star",
        help="omit the star on top (backward-compatible with version 1.0.0)",
    )
    parser.add_argument(
        "--shadow",
        action="store_true",
        help="cast a shadow to the right of the tree (░ column)",
    )
    parser.add_argument(
        "--3d",
        action="store_true",
        dest="three_d",
        help="render the tree as a shaded 3D cone",
    )
    color_group = parser.add_mutually_exclusive_group()
    color_group.add_argument(
        "--color",
        action="store_true",
        dest="use_color",
        default=None,
        help="force colored output (default: color only on a terminal)",
    )
    color_group.add_argument(
        "--no-color",
        action="store_false",
        dest="use_color",
        help="disable colors (the NO_COLOR env var has the same effect)",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    print_christmas_tree(
        args.tree_base_size,
        seed=args.seed,
        deco_char=args.deco,
        trunk_char=args.trunk,
        trunk_height=args.trunk_height,
        show_star=args.show_star,
        shadow=args.shadow,
        three_d=args.three_d,
        use_color=args.use_color,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
