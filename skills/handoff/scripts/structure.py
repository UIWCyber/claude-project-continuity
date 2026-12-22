#!/usr/bin/env python3
"""Keep the folder tree in a project's STRUCTURE.md in step with the folders on disk.

Usage: structure.py <project-root> [--write] [--depth N]

Without --write, the script only reports: folders missing from the tree, folders in the tree
that are gone from disk, and folders with no description. It exits 1 when there is any.
With --write, it redraws the tree between the two markers in STRUCTURE.md. Descriptions are
kept, a new folder gets "TODO: describe", and nothing outside the markers changes.

The start marker stores how many levels to show (2 unless --depth changes it). The script does
not look inside a nested git repository, a link, or a folder whose description ends with
"[not expanded]". Hidden folders and tool folders such as node_modules are left out.
"""
import argparse
import os
import re
import sys
from pathlib import Path

SKIP = {"node_modules", "venv", "__pycache__"}
TODO = "TODO: describe"
CLOSED = "[not expanded]"
BLOCK = re.compile(r"<!-- structure:start depth=(\d+) -->\n(.*?)<!-- structure:end -->", re.S)
ROW = re.compile(r"^((?:│   |    )*)(?:├── |└── )(.+?)/(?:\s+# ?(.*))?$")


def parse(block):
    """Return {relative path: description} from the tree text."""
    found, parents = {}, []
    for line in block.splitlines():
        m = ROW.match(line.rstrip())
        if m:
            level = len(m.group(1)) // 4
            parents = parents[:level] + [m.group(2)]
            found["/".join(parents)] = (m.group(3) or "").strip()
    return found


def scan(root, depth, notes):
    """Return [(relative path, tree prefix and name)] for the folders to show."""
    rows = []

    def walk(folder, rel, indent, left):
        try:
            subs = sorted((c for c in folder.iterdir()
                           if c.is_dir() and not c.name.startswith(".") and c.name not in SKIP),
                          key=lambda c: c.name.lower())
        except PermissionError:
            return
        for i, c in enumerate(subs):
            last = i == len(subs) - 1
            path = f"{rel}/{c.name}" if rel else c.name
            rows.append((path, f"{indent}{'└── ' if last else '├── '}{c.name}/"))
            stop = (left <= 1 or os.path.realpath(c) != os.path.join(os.path.realpath(folder), c.name)
                    or (c / ".git").exists() or notes.get(path, "").endswith(CLOSED))
            if not stop:
                walk(c, path, indent + ("    " if last else "│   "), left - 1)

    walk(root, "", "", depth)
    return rows


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--depth", type=int)
    a = ap.parse_args()
    if a.depth is not None and a.depth < 1:
        ap.error("--depth must be 1 or more")
    root = Path(a.root).expanduser().resolve()
    doc = root / "STRUCTURE.md"
    if not doc.is_file():
        sys.exit(f"no STRUCTURE.md in {root}: create it from the project-init template first")
    text = doc.read_text(encoding="utf-8")
    m = BLOCK.search(text)
    if not m:
        sys.exit("STRUCTURE.md has no structure:start and structure:end markers")

    depth = a.depth or int(m.group(1))
    notes = parse(m.group(2))
    rows = scan(root, depth, notes)
    paths = {p for p, _ in rows}
    new = [p for p, _ in rows if p not in notes]
    gone = [p for p in notes if p not in paths]
    blank = [p for p, _ in rows if p in notes and notes[p] in ("", TODO)]

    for p in new:
        print(f"new, needs a description: {p}/")
    for p in blank:
        print(f"needs a description: {p}/")
    for p in gone:
        why = "no longer shown" if (root / p).is_dir() else "gone from disk"
        print(f"{why}: {p}/  # {notes[p]}")

    if a.write:
        width = max([len(label) for _, label in rows], default=0)
        tree = [f"{root.name}/"] + [f"{label:<{width}}  # {notes.get(p) or TODO}" for p, label in rows]
        body = "\n".join([f"<!-- structure:start depth={depth} -->", "```text", *tree, "```",
                          "<!-- structure:end -->"])
        updated = text[:m.start()] + body + text[m.end():]
        if updated != text:
            doc.write_text(updated, encoding="utf-8")
        print(f"tree written: {len(rows)} folders, {depth} levels")
        return 0
    if new or gone or blank:
        return 1
    print(f"STRUCTURE.md matches the disk: {len(rows)} folders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
