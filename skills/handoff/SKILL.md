---
name: handoff
description: Save a project's state into its continuity files (HANDOFF.md, PLAN.md, DECISIONS.md, LOG.md, STRUCTURE.md, memory/) so a fresh session or a teammate can continue cold. Use for "/handoff", "handoff", "hand off", "wrap up the session", "save where we are", "record this in the MD files", and with the argument "checkpoint" for a quick save in the middle of a session ("checkpoint", "save progress"). Also use before the context runs low, before a long or risky operation, or when the user ends a session.
---

# Handoff

Save the state of the current project into its continuity files. There are two modes:

| Mode | When | Writes |
| --- | --- | --- |
| **full** (default, `/handoff`) | End of a session, or when the user asks for a handoff | All the steps below |
| **checkpoint** (`/handoff checkpoint`) | Mid-session: after a milestone, before a long or risky step, when the context is getting long | Every step except 7 (LOG) and 8 (archive). One-line report. |

## The convention

Each project keeps its state in these files. The project's own `CLAUDE.md` holds a "Continuity files" table. When that table names different files, the table wins.

| File | Holds | Write rule |
| --- | --- | --- |
| `CLAUDE.md` | Purpose, rules, the file map, and `@HANDOFF.md` so the handoff loads every session | Change only when the rules or the map change |
| `HANDOFF.md` | Where things stand **now**, what is in flight, the next steps, what waits on the user | **Rewritten** at every handoff, not appended. Under 80 lines. |
| `PLAN.md` | Goal, milestones, the task checklist | Tick tasks as they land. Add new tasks under the right milestone. |
| `DECISIONS.md` | Decisions **and** rejected approaches or dead ends, each with its reason | Append only. Number entries D-001, D-002 and so on. To change one, add a new entry that supersedes it. |
| `LOG.md` | One short entry per session | Append only, newest first |
| `STRUCTURE.md` | The folder tree, what each folder holds, and where a new file goes | Update it when a folder is added, moved or renamed. Step 9 checks it. |
| `memory/` | Durable facts: user preferences, corrections, references, project facts that outlive the current task | One fact per file, with an index line in `memory/MEMORY.md` |
| `SPEC.md` (optional) | What the product must do, when there is a product | Edit in place. Log big changes in DECISIONS. |
| `WORKFLOW.md` (optional) | A repeatable pipeline: inputs, steps, commands, checks | Edit in place |

Templates are in `~/.claude/skills/project-init/templates/`.

Where each fact goes:

- Is it true only until the next session? It goes in HANDOFF.
- Is it a task? It goes in PLAN.
- Is it a choice, or a thing that did not work? It goes in DECISIONS.
- Will it still be true in months, and is it not readable from the files or git? It goes in memory.
- Is it about where files belong? It goes in STRUCTURE.
- Is it already in the code, git history or another file? Point to it; do not copy it.

## Procedure

1. **Find the project root and its map.** Walk up from the working directory to the nearest `CLAUDE.md` that has a "Continuity files" section. If there is none, use the nearest folder that holds any of the files above. If the project has no continuity files at all, create the files this mode writes from the templates, then suggest `/project-init adopt` to the user. Never create a second file for a role an existing file already plays. For example, `TODO.md` plays PLAN's role: update it, and do not add a PLAN.md beside it.

2. **Collect facts, do not recall them.** Run:

   ```bash
   python3 ~/.claude/skills/handoff/scripts/gather_state.py <project-root>
   ```

   It prints each git repository's branch, uncommitted files, unpushed commits, stashes and open pull requests, plus the files outside git that changed in the last 24 hours. For a session that ran longer, add `--hours N`. Add what only the conversation knows:
   - what the user asked for, and what was done;
   - what failed, and why;
   - decisions the user made;
   - corrections the user gave;
   - files written outside any repository;
   - background jobs still running.

   Check every path and identifier you will write down.

3. **DECISIONS.md: append.** Add each decision made this session, and each approach that failed or was ruled out (type `Rejected`), unless it is already there. Each entry gets a date, a status and the reason. Never rewrite an old entry. The one permitted edit is setting its status to `Superseded by D-NNN`.

4. **memory/: save durable facts.** Save each correction, preference or lasting fact as its own file, using the frontmatter format in `memory/MEMORY.md`. Add one index line to `memory/MEMORY.md`. Update an existing note rather than writing a duplicate. Delete a note that proved wrong.

5. **PLAN.md: update.** Tick finished tasks, with the date. Add new tasks. Move finished milestones to the Done section.

6. **HANDOFF.md: rewrite the whole file** from the template's sections:
   - State now;
   - In flight (branches, PRs, uncommitted work, running jobs, each with where it lives);
   - Next steps (ordered, concrete, with the exact command where one exists);
   - Waiting on the user (decisions only they can make);
   - Traps that still bite;
   - Pointers.

   Put the date and the session id in the header. Write it so a session that has seen nothing can act on it cold. Keep it under 80 lines. Detail belongs in LOG, DECISIONS or memory.

7. **LOG.md: add one entry at the top** (full mode only). Give the date and a title. Record what was done, the files changed outside git, the commits or PRs, and the DECISIONS entries added. Use five to ten lines.

8. **Archive when files grow.** When LOG.md passes about 400 lines, or PLAN's Done section passes about 100, move the oldest part to `archive/LOG-<year>.md` or `archive/PLAN-done-<year>.md`. Leave a pointer line.

9. **Check before reporting.**
   - Every path you wrote exists.
   - `STRUCTURE.md` matches the folders. Run the command below. If it reports a difference, run it again with `--write`, then replace each `TODO: describe` with one line. For a renamed folder, reuse the old description that the script prints. If this session saved a new kind of file, add its row to "Where a new file goes".

     ```bash
     python3 ~/.claude/skills/handoff/scripts/structure.py <project-root>
     ```
   - Files this session created are in the folders that `STRUCTURE.md` gives for them. List any that are not, and ask before you move them.
   - If the project has no `STRUCTURE.md`, compare the layout in its `CLAUDE.md` with what this session added, moved or renamed. Correct a line that is out of date, and suggest `/project-init adopt` to add the file.
   - No secret, token, password or launch URL appears in any file.
   - Private personal data appears only where the project allows it.
   - Dates are absolute (2026-12-02, not "today").
   - The user's style rules hold, as stated in their global or project CLAUDE.md and in memory.

10. **Report.** In full mode, list each file touched with a few words on what changed, then the top of Next steps. In checkpoint mode, write one line.

## Rules

- **Windows:** the commands above say `python3`. If that is not found, or it opens the Microsoft Store, use `python` or `py -3`. `~` means `%USERPROFILE%`.

- **Facts only.** Write what you checked. Mark a guess as a guess. Never claim something is done, merged or passing unless you verified it.
- **Absolute dates.** Convert "yesterday" and "Thursday" to dates.
- **Do not copy the repository into the notes.** Git history, code and existing docs are the record. Point to them.
- **Never commit or push on your own** as part of a handoff. If the continuity files live in a git repository, say they are uncommitted, unless the project's rules say handoff commits are allowed.
- **Different projects, different maps.** A project whose CLAUDE.md names other files, for example a canonical `PLAN.md` in a sub-repository, keeps its own map. Follow it.

## During a session, without being asked

- When the user makes a decision, or an approach fails, add it to DECISIONS.md at that moment.
- When the user corrects you or states a preference, save it to memory at that moment.
- Before you create, move or rename a file or folder, read STRUCTURE.md. When you add a folder, describe it there at that moment.
- After a milestone, before a long or risky operation, and when the context is getting long, run a checkpoint.
