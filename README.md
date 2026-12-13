# print_christmas_tree

Print a centered ASCII Christmas tree. 🎄

Each row is two columns wider than the previous one and its left edge moves one
column inward, so every row stays centered on the trunk. A yellow star `★` sits
on top, rows are decorated with random red characters, and the trunk is drawn in
dark yellow. The decorations change on every run unless you pass a seed.

> Color output uses ANSI escape codes. The examples below show the plain ASCII,
> with `★` marking the star at the top.

## Usage

```
python3 christmas_tree.py N [--seed SEED] [--deco CHAR] [--trunk CHAR] [--trunk-height H] [--no-star] [--shadow] [--3d] [--color | --no-color]
```

### Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `N` | width of the tree base (rounded up to the next odd number; must be `>= 1`) | — |

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--seed SEED` | integer seed for reproducible `@` placement (optional) | random |
| `--deco CHAR` | character used to decorate the tree | `@` |
| `--trunk CHAR` | character used for the trunk | `#` |
| `--trunk-height H` | number of trunk lines (use `0` to omit the trunk) | `1` |
| `--no-star` | omit the yellow star on top (backward-compatible with version 1.0.0) | shown |
| `--shadow` | append a dark-gray shadow column to the right of each tree row (the star and the `*` apex carry none); it darkens toward the bottom (the north-west light casts the shadow toward the south-east) | off |
| `--3d` | render the tree as a lit 3D cone with `/`...`\` edges and a diagonal `░▒▓` gradient (lit from the north-west) | flat |
| `--color` | force colored output | auto (terminal only) |
| `--no-color` | disable colored output | — |

## Install (optional)

Install the package to get a `christmas-tree` command on your PATH:

```console
$ pip install .
$ christmas-tree 5
```

The version number is read dynamically from `version.txt` (single source of
truth, see `AGENTS.md`).

## Docker

The image is published on GitHub Container Registry as a multi-arch manifest
(`linux/amd64` + `linux/arm64`), so it runs natively on both Intel and Apple
Silicon machines:

```console
$ docker pull ghcr.io/dcappellin/print_christmas_tree:latest
$ docker run --rm -it ghcr.io/dcappellin/print_christmas_tree:latest 8
```

**Colors in the terminal:** the CLI emits ANSI colors only when its output is a
terminal. `docker run` without `-t` does not allocate a pseudo-TTY, so colors
are suppressed. Use `-it` (interactive + TTY) to get colors in iTerm, or pass
`--color` to force them regardless of the TTY (useful in scripts/pipes):

```console
$ docker run --rm ghcr.io/dcappellin/print_christmas_tree:latest 8 --color
```

## Examples

```console
$ python3 christmas_tree.py 5 --seed 42
  ★
  *
 **@
@***@
  #
```

```console
$ python3 christmas_tree.py 10 --seed 7
     ★
     *
    *@*
   *@*@*
  @****@@
 *@@*@***@
@**@***@@*@
     #
```

```console
$ python3 christmas_tree.py 5 --seed 42 --trunk-height 3
  ★
  *
 **@
@***@
  #
  #
  #
```

```console
$ python3 christmas_tree.py 5 --seed 1 --deco X --trunk +
  ★
  *
 X**
X***X
  +
```

```console
$ python3 christmas_tree.py 7 --seed 42 --shadow
   ★
   *
  **@░
 @***@▒
*@@**@*▓
   #
```

```console
$ python3 christmas_tree.py 7 --seed 42 --3d
   ★
   *
  /@\
 /@@▓\
/@@▓▓@\
   #
```

```console
$ python3 christmas_tree.py 7 --seed 42 --3d --shadow
   ★
   *
  /@\░
 /@@▓\▒
/@@▓▓@\▓
   #
```

```console

```console
$ python3 christmas_tree.py 9 --seed 42 --3d
    ★
    *
   /@\
  /@@▒\
 /@@▒▓@\
/@▒▓▓@@@\
    #
```

## Notes

- A yellow star `★` is printed on top by default; use `--no-star` to omit it.
- `--shadow` adds a dark-gray shadow column on the right of every tree row with width >= 3 (the star `★` and the `*` apex carry none); the column darkens toward the bottom (`░` -> `▓`), consistent with the north-west light casting the shadow toward the south-east.
- `--3d` draws the tree as a cone with `/` and `\` edges and a diagonal `░▒▓` shading gradient lit from the north-west (top-left brightest, bottom-right darkest); red decorations are placed inside only. The two flags combine.
- Decorations are printed in red and the trunk in dark yellow via ANSI codes.
- Colors are printed only when the output is a terminal and `NO_COLOR` is unset; use `--color` to force them or `--no-color` to disable them.
- Without a `--seed` the `@` decorations change on every run.
- Even values (e.g. `6`, `10`) are rounded up to the nearest odd width so the
  tree stays symmetric.
- Invalid input (e.g. `0`, `-5`, negative `--trunk-height`, or multi-character
  `--deco`/`--trunk` values) is rejected with a usage error (exit code 2).
- Characters that are special in the shell (e.g. `#`) must be passed as a single quoted string, e.g. `--deco "#"`. The trunk already defaults to `#`, so you only need to quote when changing the decoration.

## AI-assisted development

Since version 1.0.0, the development of this project has been assisted by the
following language models: **Ornith 1.5 9B** and **Qwen4 35B A3B**.

## Running the tests

```console
$ python3 -m unittest tests.test_christmas_tree -v
```

Happy Christmas!
