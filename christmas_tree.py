"""Print a centered ASCII Christmas tree."""

from __future__ import annotations

import argparse
import random
from typing import Optional


class BColors:
    YELLOW = "\033[93m"
    RED = "\033[91m"
    DARKYELLOW = "\033[33m"
    ENDC = "\033[0m"


def print_christmas_tree(
    tree_base_size: int,
    *,
    seed: Optional[int] = None,
    deco_char: str = "@",
    trunk_char: str = "#",
    trunk_height: int = 1,
    show_star: bool = True,
) -> None:
    """Print a centered ASCII Christmas tree with colors.

    Each row is two columns wider than the previous and its left edge moves one
    column inward, so every row stays centered on the trunk. Decorations are
    colored red and the trunk dark yellow. By default a yellow star is printed on
    top; pass ``show_star=False`` to omit it (like version 1.0.0).

    Raises:
        ValueError: if ``tree_base_size`` is smaller than 1.
    """
    if tree_base_size < 1:
        raise ValueError(f"tree_base_size must be >= 1, got {tree_base_size}")

    # Local RNG: reproducible output, and we never mutate the global random state.
    rng = random.Random(seed)

    # Round an even base up to the next odd width so the triangle is symmetric.
    base = tree_base_size + 1 if tree_base_size % 2 == 0 else tree_base_size
    center = base // 2

    # Optional yellow star on top, centered exactly like every tree row.
    if show_star:
        print(" " * center + f"{BColors.YELLOW}★{BColors.ENDC}")

    indent = center
    steps = 1
    while steps <= base:
        row = ["*"] * steps
        # Place `steps // 2` decorations at random, distinct positions.
        for pos in rng.sample(range(steps), steps // 2):
            row[pos] = f"{BColors.RED}{deco_char}{BColors.ENDC}"
        print(" " * indent + "".join(row))
        steps += 2
        indent -= 1

    colored_trunk = f"{BColors.DARKYELLOW}{trunk_char}{BColors.ENDC}"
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
        type=str,
        default="@",
        help="character used to decorate the tree (default: @)",
    )
    parser.add_argument(
        "--trunk",
        type=str,
        default="#",
        help="character used for the trunk (default: #)",
    )
    parser.add_argument(
        "--trunk-height",
        type=int,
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
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
