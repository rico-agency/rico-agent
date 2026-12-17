---
name: retro
description: "Review of a delivered ticket with the retro agent, then writing of the chosen memory notes."
agent: retro
---

Run the `retro` agent as a subagent on the given ticket. Show its review, then ask the user which proposed memory notes to write. If it proposes an architecture decision, route it through the `architecture` skill ("revise" mode), validated by the user. Write only the notes the user chooses in `.rico/memory/`, and add them to `.rico/memory/MEMORY.md`.

Arguments: $ARGUMENTS
