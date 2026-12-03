# Decisions

Append only. Each entry has an ID, a date, a type and a status. To change a decision, add a new
entry that supersedes it. The only edit allowed to an old entry is setting its status to
"Superseded by D-NNN". Rejected approaches and dead ends are recorded here too, with type
Rejected, so nobody retries them blind.

## D-001: {{title}} ({{YYYY-MM-DD}})

- **Type:** Decision
- **Status:** Active
- **Context:** {{What forced a choice.}}
- **Decision:** {{What was chosen.}}
- **Why:** {{The reason, including who decided.}}
- **Alternatives rejected:** {{What else was considered, and why not.}}

<!-- Template for a dead end:
## D-NNN: {{what was tried}} ({{YYYY-MM-DD}})

- **Type:** Rejected
- **Status:** Active
- **Tried:** {{What was attempted.}}
- **Result:** {{What happened, with the exact error or measurement.}}
- **Why not again:** {{What would have to change before it is worth retrying.}}
-->
