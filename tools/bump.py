"""Give the plugin its next version in the three files that hold it.

  python tools/bump.py          raise the minor version: 0.26.3 becomes 0.27.0
  python tools/bump.py 0.26.4   use this version; it must be after the current one

Changes one line in each file: the "version" of plugin.json and of .claude-plugin/marketplace.json,
and the "## Unreleased" heading of CHANGELOG.md, which becomes "## <version>".
When a file is not as expected, says why and changes nothing.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = ("plugin.json", ".claude-plugin/marketplace.json")
CHANGELOG = "CHANGELOG.md"
VERSION = re.compile(r'"version": "(\d+\.\d+\.\d+)"')
UNRELEASED = re.compile(r"(?m)^## Unreleased$")


class Problem(Exception):
    """Why there is no release. Raised before any file is written."""


def numbers(version: str) -> tuple:
    return tuple(int(part) for part in version.split("."))


def current(texts: dict) -> str:
    """The version the manifests hold now."""
    found = {name: VERSION.findall(texts[name]) for name in MANIFESTS}
    for name, versions in found.items():
        if len(versions) != 1:
            raise Problem(f'{name}: expected one "version", found {len(versions)}')
    first, second = (found[name][0] for name in MANIFESTS)
    if first != second:
        raise Problem(f"{MANIFESTS[0]} has {first}, but {MANIFESTS[1]} has {second}")
    return first


def following(old: str, wanted: str) -> str:
    """The version to release: the one asked for, or the next minor version."""
    if not wanted:
        major, minor, _ = numbers(old)
        return f"{major}.{minor + 1}.0"
    if not re.fullmatch(r"\d+\.\d+\.\d+", wanted):
        raise Problem(f"not a version (X.Y.Z): {wanted}")
    if numbers(wanted) <= numbers(old):
        raise Problem(f"{wanted} is not after the current version, {old}")
    return wanted


def bump(wanted: str = "") -> tuple:
    """Write the new version to the three files. Returns (old, new)."""
    # Bytes, not text: on Windows, write_text would change the line endings.
    texts = {name: (ROOT / name).read_bytes().decode("utf-8") for name in (*MANIFESTS, CHANGELOG)}
    old = current(texts)
    new = following(old, wanted)
    if len(UNRELEASED.findall(texts[CHANGELOG])) != 1:
        raise Problem(f'{CHANGELOG}: expected one "## Unreleased" heading; without it there is nothing to release')
    for name in MANIFESTS:
        texts[name] = VERSION.sub(f'"version": "{new}"', texts[name])
    texts[CHANGELOG] = UNRELEASED.sub(f"## {new}", texts[CHANGELOG])
    for name, text in texts.items():
        (ROOT / name).write_bytes(text.encode("utf-8"))
    return old, new


def main(argv: list) -> int:
    if len(argv) > 1 or (argv and argv[0].startswith("-")):
        print("usage: bump.py [<X.Y.Z>]", file=sys.stderr)
        return 2
    try:
        old, new = bump(argv[0] if argv else "")
    except Problem as problem:
        print(problem, file=sys.stderr)
        return 1
    print(f"{old} -> {new}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
