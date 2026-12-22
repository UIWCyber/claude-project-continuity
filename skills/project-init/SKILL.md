---
name: project-init
description: Set up a project folder with the continuity files (CLAUDE.md, HANDOFF.md, PLAN.md, DECISIONS.md, LOG.md, STRUCTURE.md, memory/) so every later session can pick up where the last one stopped. Use when the user creates a new folder or project and describes what they want to do ("initialize this directory", "set up this project", "/project-init"), and with the argument "adopt" to bring an existing project onto the convention without overwriting anything.
---

# Project init

This skill turns a folder and the user's description into a project that the `handoff` skill can maintain. The convention, what each file holds and its write rule, is in `~/.claude/skills/handoff/SKILL.md`. Read that table first.

## Modes

- **new** (default): the folder is empty, or has no continuity files.
- **adopt** (`/project-init adopt`): the project already has its own files, such as a HANDOFF.md, a TODO.md, a root MEMORY.md, or an AGENTS.md. Map them; never overwrite or duplicate them.

## Procedure

1. **Target folder.** Use the path the user gives, or else the working directory. Create it if it does not exist. List what is already there.

2. **Understand the project.** Read the user's description. Ask only for what is missing and needed to write the files, in one AskUserQuestion round at most:
   - the goal and what "done" looks like;
   - the deliverables;
   - the constraints, deadlines and people involved;
   - the kinds of files it will hold, when the description does not show it;
   - the tools and accounts it uses (for example, which GitHub account);
   - whether it will be a git repository.

   Read any files already in the folder first. They often answer these questions.

3. **Decide the file set.** The core set is always CLAUDE.md, HANDOFF.md, PLAN.md, DECISIONS.md, LOG.md, STRUCTURE.md and memory/. Add `SPEC.md` only when the project builds a product with defined behavior. Add `WORKFLOW.md` only when the project is a repeatable pipeline (a grading run, a proposal pipeline, a monthly report). In adopt mode, map each existing file to its role. For example, `TODO.md` plays PLAN's role, and the notes in a root `MEMORY.md` move into `memory/` (step 5). Create only the roles that have no file yet.

4. **Write the files** from `~/.claude/skills/project-init/templates/`, filled with real content from step 2. Leave no `{{placeholder}}` behind.
   - **CLAUDE.md:** purpose, a pointer to STRUCTURE.md, rules, the "Continuity files" table naming the actual files (including any adopted ones), and the line `@HANDOFF.md`. In adopt mode with an existing CLAUDE.md, add only the "Continuity files" section and the `@HANDOFF.md` line, after showing the user the addition.
   - **PLAN.md:** the goal, milestones and first tasks drawn from the description.
   - **DECISIONS.md:** D-001 records the choices made at setup, with their reasons.
   - **HANDOFF.md:** the state right after setup, and the first next steps.
   - **LOG.md:** the setup session as its first entry.
   - **STRUCTURE.md:** what each folder holds, and where a new file goes.
     - In a new project, propose the few folders the work needs now, and create them once the user agrees. Use plain names that say what is inside. Do not create folders for work that may never come.
     - In adopt mode, describe the folders as they are. Suggest a better arrangement if you see one, but move nothing without the user's yes.
     - Draw the tree with the command below, then replace each `TODO: describe` with one short line. Look inside a folder before you describe it.
     - Fill "Where a new file goes" with one row for each kind of file the project handles. Describe versions by rule ("the highest `vN/` is the latest draft"), because a named version goes out of date.
     - End the description with `[not expanded]` when the names inside are private or too many to list, for example one folder per student. Then run the command again.
     - If an existing CLAUDE.md has a layout table, offer to move its rows here and leave a pointer, so there is one list to maintain.

     ```bash
     python3 ~/.claude/skills/handoff/scripts/structure.py <project-dir> --write
     ```
   - **memory/MEMORY.md:** the index, holding only facts that will last.

5. **Link Claude Code's memory to the project.** This makes the auto-memory for the folder and the project's `memory/` the same place, so Claude Code and Cowork share it:

   ```bash
   python3 ~/.claude/skills/project-init/scripts/link_memory.py <project-dir> [--also <subdir> ...]
   ```

   Pass `--also` for each sub-folder where sessions will also be started, for example each repository inside a multi-repo folder. Run with `--dry-run` first in adopt mode. The script never deletes anything. If the auto-memory folder already holds notes, the script copies them into `memory/`, renames the old folder to `memory.pre-link-<timestamp>`, and reports any name clash for you to resolve.

   **A root `MEMORY.md`:** Claude Code reads only `memory/MEMORY.md`, so the script reports a root file and leaves it alone. Copy each lasting fact in it to its own note in `memory/`, with an index line in `memory/MEMORY.md`. Then ask the user before you replace the root file with a one-line pointer to `memory/MEMORY.md`. Do not keep two indexes.

6. **git.** Run `git init` only when the user wants a repository. Ask before adding the continuity files to `.gitignore`, or before committing them. In a repository that other people see, memory notes with private facts must stay out of commits.

7. **Report.** List the files created or mapped, with one line each. Name the next step from HANDOFF.md, and remind the user of `/handoff` and `/handoff checkpoint`.

## Rules

- **Windows:** the commands above say `python3`. If that is not found, or it opens the Microsoft Store, use `python` or `py -3`. `~` means `%USERPROFILE%`.

- Never overwrite an existing file. In adopt mode, show the user the plan first: which file plays which role, and what will be created.
- Write the files in the user's style, as stated in their global CLAUDE.md, the project's CLAUDE.md and memory. Use absolute dates and short sentences.
- Never put a secret, token or password in any of these files. Name where it lives instead, for example "set as the `API_TOKEN` repository secret".
