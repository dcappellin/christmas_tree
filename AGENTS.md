# AGENTS.md — instructions for the agent

This file collects the operational rules to follow when working on this
project. It is the shared source of instructions: it is read by both me and
other agents (e.g. Claude Code).

## Versioning — SemVerDoc

This project follows the **Semantic Versioning for Documents (SemVerDoc)**
specification (https://raw.githubusercontent.com/nils-tekampe/semverdoc/refs/heads/master/semverdoc.md),
which in turn is based on semver.org.

### Single source of truth for the version

The version number is a **single source of truth**, contained in
**`version.txt`** at the root of the project. Do not modify the version in any
other file.

### Bump rules (X.Y.Z, integers ≥ 0, no leading zeros)

- **PATCH** (`X.Y.Z` → `X.Y.(Z+1)`): bug fixes, refactoring, small errors.
- **MINOR** (`X.Y.Z` → `X.(Y+1).0`): addition or removal of information.
- **MAJOR** (`X.Y.Z` → `(X+1).0.0`): significant or structural changes;
  the Y and Z components reset to 0.

Example of progress: `1.0.0` → `1.1.0` → `1.1.1` → `2.0.0`.

### Release workflow

1. Make the change.
2. Update `version.txt` with the new number.
3. `git add version.txt && git commit -m "Bump to X.Y.Z: <description>"`.
4. Create an annotated tag: `git tag -a vX.Y.Z -m "<summary (max 50 chars) of the changes relative to the previous tag>"`.

A version, once tagged, must not change anymore: every subsequent change is a
new version with its own new tag.

### Reading the current version

```console
$ git describe --tags HEAD | sed 's/^v//'   # → 1.0.0
$ cat version.txt                            # → 1.0.0
```

### Tag convention

Annotated tags, prefixed with `v`, e.g. `v1.0.0`, `v1.1.0`, `v2.0.0`.