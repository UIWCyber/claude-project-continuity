# Claude project continuity

Two Claude Code skills that keep a project's state in plain Markdown files. Any new session, or a
teammate, can then pick up where the last one stopped.

- **`/project-init`** sets up a folder from your description of the project. It writes the
  continuity files, and it links Claude Code's built-in memory for the folder to the project's own
  `memory/` folder.
- **`/handoff`** saves the session's state into those files. Use it at the end of a session, or as
  `/handoff checkpoint` for a quick save in the middle of one.

## Why

Long sessions get compacted, and new sessions start cold. Without a fixed place for state, every
project grows its own mix of notes: a handoff that only grows, a TODO list that drifts from the
plan, decisions nobody can find. These skills give every project the same small set of files,
each with one job and one write rule.

## The files

| File | Holds | Write rule |
| --- | --- | --- |
| `CLAUDE.md` | Purpose, rules, and a "Continuity files" map | Contains `@HANDOFF.md`, so the handoff loads automatically every session |
| `HANDOFF.md` | Where things stand now, what is in flight, next steps, what waits on the user | **Rewritten** at every handoff. Under 80 lines. |
| `PLAN.md` | Goal, milestones, task checklist | Tick tasks as they land, with the date |
| `DECISIONS.md` | Decisions **and** rejected approaches, each with its reason | Append only, numbered D-001, D-002 and so on. Supersede an entry; never rewrite it. |
| `LOG.md` | One short entry per session | Append only, newest first |
| `STRUCTURE.md` | The folder tree, what each folder holds, and where a new file goes | The tree is drawn from the disk by a script; you write the descriptions. Checked at every handoff. |
| `memory/` | Durable facts, preferences, corrections | One fact per file, indexed in `memory/MEMORY.md` |
| `SPEC.md` (optional) | Required behavior, when the project builds a product | Edited in place |
| `WORKFLOW.md` (optional) | A repeatable pipeline: inputs, steps, checks | Edited in place |

Each fact goes to one place:

- true only until the next session: `HANDOFF.md`;
- a task: `PLAN.md`;
- a choice, or something that did not work: `DECISIONS.md`;
- where files belong: `STRUCTURE.md`;
- still true in months, and not readable from the code or git: `memory/`.

Some files you may know from elsewhere are folded in on purpose:

- `REJECTED.md` and `SCRATCHPAD.md` live inside `DECISIONS.md`, so there is one place to check before retrying an idea.
- `TODO.md`, `TASKS.md` and `PROGRESS.md` are `PLAN.md`.
- `LOG.md` holds the history, so `HANDOFF.md` can be rewritten each time and stay short.

A project's own map in its `CLAUDE.md` always wins. A project that already keeps a `TODO.md`
keeps it, and `/project-init adopt` records it as the file that plays PLAN's role.

## Requirements

- [Claude Code](https://claude.com/claude-code)
- Python 3.8 or later. The three helper scripts use only the standard library.
- Optional: `git`, and the [GitHub CLI](https://cli.github.com/) (`gh`). With them, the handoff also
  reports branches, unpushed commits and open pull requests.

## Install

### macOS and Linux

```bash
git clone https://github.com/UIWCyber/claude-project-continuity.git
cd claude-project-continuity
./install.sh            # symlinks the skills into ~/.claude/skills, so `git pull` updates them
./install.sh --copy     # or copy them instead
```

If `~/.claude/skills/handoff` or `~/.claude/skills/project-init` already exists, the installer
moves it to `~/.claude/skills-backup/<name>-<timestamp>` first. The backup is kept outside the
skills folder, so Claude does not load it as a second skill. The installer never deletes anything.

### Windows

You need [Claude Code](https://claude.com/claude-code) installed on Windows and Python 3
from [python.org](https://www.python.org/downloads/windows/). Tick "Add python.exe to PATH" in the
Python installer.

In PowerShell:

```powershell
git clone https://github.com/UIWCyber/claude-project-continuity.git
cd claude-project-continuity
powershell -ExecutionPolicy Bypass -File .\install.ps1          # copies the skills
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Link    # or links them, so `git pull` updates them
```

- **No git?** On the repository page choose **Code**, then **Download ZIP**. Extract it, open
  PowerShell in the extracted folder, and run the same `install.ps1` line.
- **`-ExecutionPolicy Bypass`** applies to that one command only. It does not change your system's
  policy.
- **`-Link`** makes directory junctions, which need no administrator rights or Developer Mode.
- **The skills go into `%USERPROFILE%\.claude\skills\`.** Any existing copy moves to
  `%USERPROFILE%\.claude\skills-backup\` first.
- **Python name:** the skills call `python3`. If Windows answers with the Microsoft Store, or
  says the command is not found, Claude uses `python` or `py -3` instead.
- **Memory links:** on Windows, the memory link that `/project-init` makes is also a directory
  junction.

### Then: tell every session about the convention

Add the contents of [`snippets/CLAUDE-global.md`](snippets/CLAUDE-global.md) to your global
`~/.claude/CLAUDE.md`. It tells Claude to record decisions and corrections when they happen, and
to run a checkpoint before the context runs low, without being asked.

Restart Claude Code, or start a new session, so it loads the skills.

### Claude.ai and other Claude apps

Skills installed in `~/.claude/skills` are read by Claude Code. To use them in another Claude app
that supports skills, upload each folder under `skills/` as a skill there.

## Use

**A new project:**

```text
mkdir my-project && cd my-project && claude
> /project-init I want to build a dashboard that tracks our team's weekly grant deadlines.
```

Claude reads anything already in the folder. It asks in one round for what is still missing: the
goal, deliverables, deadlines, people, tools, and whether to make a git repository. Then it writes
the files.

**An existing project:** run `/project-init adopt`. Claude shows you which existing file plays
which role, and what it will add, before it writes anything. It never overwrites a file.

**During and after a session:**

| Command | What it does |
| --- | --- |
| `/handoff checkpoint` | Records new decisions and memory, updates `PLAN.md`, rewrites `HANDOFF.md`, then checks the result, including the folders in `STRUCTURE.md`. One-line report. |
| `/handoff` | Everything above, plus a `LOG.md` entry. Archives old entries once files grow. Reports each file touched. |

Before it writes, the handoff runs `skills/handoff/scripts/gather_state.py`. That way it records
the real state of every git repository in the project, and the files changed in the last day,
rather than what the session remembers.

## Folder structure

`STRUCTURE.md` answers two questions: what is in this folder, and where does this file go?

- `skills/handoff/scripts/structure.py <project>` compares the tree with the disk. It reports new
  folders, folders that are gone, and folders with no description.
- `--write` redraws the tree and keeps your descriptions. It changes nothing else in the file, and
  it never moves or deletes a folder.
- `--depth N` sets how many levels to show. The default is 2.
- End a description with `[not expanded]` to hide the folders inside it. Use this for private names.

An existing project gets the file from `/project-init adopt`.

## Shared memory

Claude Code keeps each folder's auto-memory in `~/.claude/projects/<slug>/memory`. `<slug>` is the
folder's absolute path, with every character other than letters, digits and `-` replaced by `-`.
`/project-init` runs `skills/project-init/scripts/link_memory.py`, which replaces that folder with
a link to the project's `memory/`: a symlink on macOS and Linux, a directory junction on
Windows. Claude Code and anything else reading the project folder
then share one copy.

- Pass `--also <subfolder>` for each sub-folder where you also start sessions, such as each
  repository inside a multi-repo folder.
- Use `--dry-run` to see what it would do.
- Notes already in the auto-memory are copied into the project.
- Index lines are merged into `memory/MEMORY.md`.
- When the same file name exists on both sides with different content, the incoming copy is kept
  as `<name>.from-auto.md` for you to resolve.
- A `MEMORY.md` in the project's root is reported, not merged. `/project-init adopt` moves its notes.
- The old folder is renamed to `memory.pre-link-<timestamp>`. Nothing is deleted.

## Privacy

The continuity files and `memory/` hold whatever your sessions learn about the project. They can
include names and private details. Before committing them to a repository other people can see,
read them, or add `memory/` to `.gitignore`. The skills never write secrets, tokens or passwords
into these files; they record where a secret lives instead.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
