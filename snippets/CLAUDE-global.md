## Project continuity
Every project keeps its state in Markdown files: `CLAUDE.md` (rules and a "Continuity files" map), `HANDOFF.md`, `PLAN.md`, `DECISIONS.md`, `LOG.md` and `memory/`. The convention is in `~/.claude/skills/handoff/SKILL.md`. A project's own map wins over the default.
- New folder: `/project-init`. Existing project not yet on the convention: `/project-init adopt`.
- End of session: `/handoff`. Mid-session save: `/handoff checkpoint`.
- Without being asked: when the user makes a decision or an approach fails, add it to DECISIONS.md then; when the user corrects you or states a preference, save it to memory then; run a checkpoint after a milestone, before a long or risky operation, and when the context is getting long.
