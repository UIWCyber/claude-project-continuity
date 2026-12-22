#!/usr/bin/env python3
"""Point Claude Code's auto-memory for a folder at that project's memory/ directory.

Usage: link_memory.py <project-dir> [--also <subdir> ...] [--dry-run]

Claude Code keeps auto-memory in ~/.claude/projects/<slug>/memory, where <slug> is the
folder's absolute path with every character outside [A-Za-z0-9-] replaced by "-". This script
replaces that folder with a link to <project-dir>/memory, so Claude Code and anything that
reads the project folder (such as Cowork) share one memory. On macOS and Linux the link is a
symlink. On Windows it is a directory junction, which needs no administrator rights or
Developer Mode.

Nothing is deleted. Notes already in the auto-memory folder are copied into the project's
memory/, index lines are merged into memory/MEMORY.md, and the old folder is renamed to
memory.pre-link-<timestamp>. A file whose name exists on both sides with different content is
copied as <name>.from-auto.md and reported, for a person to resolve.
"""
import argparse
import filecmp
import stat
import os
import re
import shutil
import sys
import time
from pathlib import Path

INDEX_HEADER = "# Memory index\n\nOne line per note: `- [Title](file.md) - hook`. The notes are the files beside this one.\n\n"


def is_link(p):
    """True for a symlink, or for a Windows directory junction."""
    if p.is_symlink():
        return True
    if os.name == "nt" and p.exists():
        if hasattr(os.path, "isjunction"):  # Python 3.12+
            return os.path.isjunction(p)
        attrs = getattr(os.lstat(p), "st_file_attributes", 0)
        return bool(attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    return False


def make_link(link_path, target):
    if os.name == "nt":
        import _winapi  # CPython's own junction call; needs no special rights
        _winapi.CreateJunction(str(target), str(link_path))
    else:
        link_path.symlink_to(target)


def slug(path):
    return re.sub(r"[^A-Za-z0-9-]", "-", str(path))


def say(dry, msg):
    print(("[dry-run] " if dry else "") + msg)


def ensure_project_memory(mem, dry):
    if not mem.exists():
        say(dry, f"create {mem}/MEMORY.md")
        if not dry:
            mem.mkdir(parents=True)
            (mem / "MEMORY.md").write_text(INDEX_HEADER)
    elif not (mem / "MEMORY.md").exists():
        say(dry, f"create {mem}/MEMORY.md")
        if not dry:
            (mem / "MEMORY.md").write_text(INDEX_HEADER)


def merge_index(src, dst, dry):
    have = dst.read_text().splitlines() if dst.exists() else []
    new = [l for l in src.read_text().splitlines()
           if l.strip().startswith("- ") and l not in have]
    if new:
        say(dry, f"merge {len(new)} index line(s) into {dst}")
        if not dry:
            with dst.open("a") as f:
                f.write(("\n" if have and have[-1].strip() else "") + "\n".join(new) + "\n")


def link(work_dir, mem, dry):
    auto = Path.home() / ".claude" / "projects" / slug(work_dir) / "memory"
    conflicts = []
    if is_link(auto):
        if auto.resolve() == mem.resolve():
            print(f"ok: {auto} already points to {mem}")
            return conflicts
        print(f"STOP: {auto} links to {auto.resolve()}, not {mem}. Resolve it by hand.")
        return None
    if auto.exists():
        files = [f for f in auto.iterdir() if f.name != ".DS_Store"]
        for f in files:
            dest = mem / f.name
            if f.name == "MEMORY.md":
                merge_index(f, dest, dry)
            elif f.is_dir():
                say(dry, f"copy folder {f.name}/")
                if not dry:
                    shutil.copytree(f, dest, dirs_exist_ok=True)
            elif not dest.exists():
                say(dry, f"copy {f.name}")
                if not dry:
                    shutil.copy2(f, dest)
            elif not filecmp.cmp(f, dest, shallow=False):
                alt = dest.with_name(dest.stem + ".from-auto" + dest.suffix)
                conflicts.append((dest, alt))
                say(dry, f"CLASH {f.name}: copied as {alt.name}")
                if not dry:
                    shutil.copy2(f, alt)
        backup = auto.with_name("memory.pre-link-" + time.strftime("%Y%m%d-%H%M%S"))
        say(dry, f"rename {auto} to {backup.name}")
        if not dry:
            auto.rename(backup)
    say(dry, f"link {auto} -> {mem}")
    if not dry:
        auto.parent.mkdir(parents=True, exist_ok=True)
        make_link(auto, mem.resolve())
    return conflicts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--also", action="append", default=[],
                    help="a sub-folder where sessions also start; may repeat")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    project = Path(os.path.abspath(os.path.expanduser(a.project_dir)))
    if not project.is_dir():
        sys.exit(f"not a directory: {project}")
    mem = project / "memory"
    ensure_project_memory(mem, a.dry_run)
    if (project / "MEMORY.md").is_file():
        print(f"NOTE: {project / 'MEMORY.md'} is not the memory index and was not read. "
              f"Move its notes into {mem}.")
    work_dirs = [project] + [Path(os.path.abspath(project / s)) for s in a.also]
    all_conflicts, failed = [], False
    for w in work_dirs:
        r = link(w, mem, a.dry_run)
        if r is None:
            failed = True
        else:
            all_conflicts += r
    if all_conflicts:
        print("\nResolve these clashes, then delete the .from-auto copy:")
        for d, alt in all_conflicts:
            print(f"- {d.name} vs {alt.name}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
