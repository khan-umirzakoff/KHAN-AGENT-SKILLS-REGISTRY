#!/usr/bin/env python3
"""Fill the `Used` column of a catalog: in how many of our projects each library is installed.

A project is a top-level folder next to this registry. Counted: npm dependencies in
package.json and shadcn registries in components.json. A table row is counted by the
first `backticked` name in its first cell. Dry run by default; --write saves the file.
"""
from __future__ import annotations  # macOS ships Python 3.9

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"node_modules", ".git", ".next", "dist", "build", ".venv", "vendor", ".worktrees", ".turbo", "Pods"}
SOURCES = {"package.json": ("dependencies", "devDependencies"), "components.json": ("registries",)}


def scan(projects_dir: Path, exclude: Path | None = None) -> dict[str, int]:
    used: dict[str, set[str]] = {}
    for top in sorted(p for p in projects_dir.iterdir() if p.is_dir() and p != exclude):
        for dirpath, dirs, files in os.walk(top):
            deep = len(Path(dirpath).relative_to(top).parts) >= 3
            dirs[:] = [] if deep else [d for d in dirs if d not in SKIP]
            for fname, keys in SOURCES.items():
                if fname not in files:
                    continue
                try:
                    data = json.loads(Path(dirpath, fname).read_text())
                except (OSError, ValueError):
                    continue
                for key in keys:
                    section = data.get(key) if isinstance(data, dict) else None
                    for name in section if isinstance(section, dict) else ():
                        used.setdefault(name, set()).add(top.name)
    return {name: len(projects) for name, projects in used.items()}


def fill(text: str, counts: dict[str, int]) -> str:
    out, col = [], None
    for line in text.splitlines():
        cells = line.split("|")
        if not line.startswith("|"):
            col = None
        elif col is None:
            names = [c.strip() for c in cells]
            col = names.index("Used") if "Used" in names else -1
        elif col > 0 and not re.fullmatch(r"\s*:?-+:?\s*", cells[col]):
            name = re.search(r"`([^`]+)`", cells[1])
            if name:
                cells[col] = f" {counts.get(name.group(1), 0)} "
                line = "|".join(cells)
        out.append(line)
    return "\n".join(out) + "\n"


def self_check() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for project, files in {
            "a": {"package.json": {"dependencies": {"motion": "1"}}, "web/components.json": {"registries": {"@x": "u"}}},
            "b": {"package.json": {"devDependencies": {"motion": "1"}, "dependencies": []}, "node_modules/z/package.json": {"dependencies": {"sonner": "1"}}},
            "registry": {"package.json": {"dependencies": {"motion": "1"}}},
        }.items():
            for rel, data in files.items():
                path = root / project / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(data))
        (root / "a" / "broken").mkdir()
        (root / "a" / "broken" / "package.json").write_text("{not json")
        counts = scan(root, exclude=root / "registry")
        assert counts == {"motion": 2, "@x": 1}, counts
        table = "| Library | Used | For |\n| :-- | --: | :-- |\n| `motion` x `sonner` | 9 | a |\n| Plain | – | b |\n\n| Library | For |\n| `motion` | c |\n"
        want = "| Library | Used | For |\n| :-- | --: | :-- |\n| `motion` x `sonner` | 2 | a |\n| Plain | – | b |\n\n| Library | For |\n| `motion` | c |\n"
        assert fill(table, counts) == want, fill(table, counts)
        assert fill("| Library | Used |\n| - | - |\n| `gone` | 5 |\n", counts).splitlines()[2] == "| `gone` | 0 |"
    print("self-check ok")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*", type=Path, default=[ROOT / "templates" / "UI-CATALOG.md"])
    ap.add_argument("--projects", type=Path, default=ROOT.parent, help="folder that holds the projects")
    ap.add_argument("--write", action="store_true", help="save the updated file")
    ap.add_argument("--self-check", action="store_true")
    args = ap.parse_args()
    if args.self_check:
        self_check()
        return 0
    counts = scan(args.projects, exclude=ROOT)
    for path in args.files:
        old = path.read_text()
        new = fill(old, counts)
        changed = sum(a != b for a, b in zip(old.splitlines(), new.splitlines()))
        if args.write and new != old:
            path.write_text(new)
        print(f"{path.name}: {changed} row(s) {'updated' if args.write else 'would change (run with --write)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
