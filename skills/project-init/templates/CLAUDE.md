# {{Project name}}

{{One paragraph: what this project is for, who it serves, and what "done" looks like.}}

@HANDOFF.md

## Structure

`STRUCTURE.md` shows every folder, what it holds, and where a new file goes. Read it before you
create, move or rename a file or folder.

## Rules

- {{A rule every session must follow, for example: which GitHub account, what never gets committed, the writing style.}}

## Continuity files

This project follows the continuity convention in `~/.claude/skills/handoff/SKILL.md`. Run
`/handoff` to end a session and `/handoff checkpoint` to save in the middle of one.

| File | Holds | Write rule |
| --- | --- | --- |
| `HANDOFF.md` | Where things stand now, and the next steps | Rewritten at every handoff. Under 80 lines. Loaded every session through the import above. |
| `PLAN.md` | Goal, milestones and the task checklist | Tick tasks as they land, with the date |
| `DECISIONS.md` | Decisions and rejected approaches, each with its reason | Append only. Supersede an entry; never rewrite it. |
| `LOG.md` | One short entry per session | Append only, newest first |
| `STRUCTURE.md` | The folders, what each one holds, and where a new file goes | Updated when a folder is added, moved or renamed. Checked at every handoff. |
| `memory/` | Durable facts, preferences and corrections | One fact per file, indexed in `memory/MEMORY.md` |
