# Memory index

One line per note: `- [Title](file.md) - hook`. Each note is one file beside this one, holding
one durable fact, with this frontmatter:

```markdown
---
name: short-kebab-case-slug
description: one-line summary, used to decide whether the note is relevant
metadata:
  type: user | feedback | project | reference
---

The fact. For feedback and project notes, follow with **Why:** and **How to apply:** lines.
Link related notes with [[their-name]].
```

