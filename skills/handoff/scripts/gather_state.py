#!/usr/bin/env python3
"""Print the facts a handoff needs, so they are read from disk and not recalled.

Usage: gather_state.py <project-root> [--hours 24]

For each git repository at the root or up to two levels below it, the script reports:
branch and upstream, uncommitted files, unpushed commits, stashes, the last commit, and
open pull requests (when `gh` works for that remote). It also lists files changed in the
last N hours that are outside every git repository.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "archive",
        ".next", "dist", "build", ".cache"}

MAX_FILES = 40  # recent files to list before summarizing the rest


def run(cmd, cwd, timeout=20):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except Exception as e:  # missing tool, timeout
        return 1, str(e)


def find_repos(root, depth=2):
    repos = []
    def walk(p, d):
        if (p / ".git").exists():
            repos.append(p)
        if d == 0:
            return
        try:
            for c in sorted(p.iterdir()):
                if c.is_dir() and c.name not in SKIP and not c.name.startswith("."):
                    walk(c, d - 1)
        except PermissionError:
            pass
    walk(root, depth)
    return repos


def repo_report(repo):
    out = [f"## {repo}"]
    _, status = run(["git", "status", "--porcelain=v1", "-b"], repo)
    lines = status.splitlines()
    out.append(f"- branch: {lines[0][3:] if lines else '?'}")
    dirty = lines[1:]
    out.append(f"- uncommitted files: {len(dirty)}")
    out += [f"  - {l}" for l in dirty[:25]]
    if len(dirty) > 25:
        out.append(f"  - ... {len(dirty) - 25} more")
    code, ahead = run(["git", "log", "--oneline", "@{u}..HEAD"], repo)
    if code == 0:
        out.append(f"- unpushed commits: {len(ahead.splitlines()) if ahead else 0}")
        out += [f"  - {l}" for l in ahead.splitlines()[:10]]
    else:
        out.append("- unpushed commits: no upstream set")
    _, stash = run(["git", "stash", "list"], repo)
    if stash:
        out.append(f"- stashes: {len(stash.splitlines())}")
    _, last = run(["git", "log", "-1", "--format=%h %cs %s"], repo)
    out.append(f"- last commit: {last}")
    code, prs = run(["gh", "pr", "list", "--state", "open", "--json",
                     "number,title,headRefName,isDraft,url"], repo)
    if code == 0 and prs:
        items = json.loads(prs)
        out.append(f"- open PRs: {len(items)}")
        out += [f"  - #{p['number']} {p['title']} ({p['headRefName']}){' draft' if p['isDraft'] else ''}"
                for p in items[:15]]
    elif code != 0:
        out.append("- open PRs: not checked (gh unavailable or no GitHub remote)")
    return out


def recent_files(root, repos, hours):
    cutoff = time.time() - hours * 3600
    repo_set = {str(r) for r in repos}
    hits = []
    for dirpath, dirnames, filenames in os.walk(root):
        if dirpath in repo_set:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP and not d.startswith(".")
                       and os.path.join(dirpath, d) not in repo_set]
        for f in filenames:
            p = os.path.join(dirpath, f)
            try:
                if f != ".DS_Store" and os.path.getmtime(p) >= cutoff:
                    hits.append((os.path.getmtime(p), p))
            except OSError:
                pass
    hits.sort(reverse=True)
    out = [f"- {time.strftime('%Y-%m-%d %H:%M', time.localtime(t))}  {os.path.relpath(p, root)}"
           for t, p in hits[:MAX_FILES]]
    if len(hits) > MAX_FILES:
        out.append(f"- ... {len(hits) - MAX_FILES} older files not shown")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--hours", type=float, default=24)
    a = ap.parse_args()
    root = Path(a.root).expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"not a directory: {root}")
    print(f"# State of {root} at {time.strftime('%Y-%m-%d %H:%M %Z')}\n")
    repos = find_repos(root)
    if not repos:
        print("No git repositories found.\n")
    for r in repos:
        print("\n".join(repo_report(r)) + "\n")
    print(f"## Files changed in the last {a.hours:g} hours outside git")
    files = recent_files(root, repos, a.hours)
    print("\n".join(files) if files else "- none")


if __name__ == "__main__":
    main()
