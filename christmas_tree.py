import argparse
import random


def print_christmas_tree(base_size: int) -> None:
    """Stampa un albero di Natale ASCII con decorazioni '@' casuali."""
    if base_size < 1:
        raise ValueError("tree_base_size deve essere >= 1")

    size = base_size + 1 if base_size % 2 == 0 else base_size
    indent = size // 2

    width = 1
    while width <= size:
        row = list('*' * width)
        for _ in range(width // 2):
            row[random.randrange(width)] = '@'
        print(' ' * indent + ''.join(row))
        width += 2
        indent -= 1

    print(' ' * (size // 2) + '#')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Print an ASCII Christmas tree')
    parser.add_argument('tree_base_size', metavar='N', type=int, help='size of tree base')
    args = parser.parse_args()

    print_christmas_tree(args.tree_base_size)
