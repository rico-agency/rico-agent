---
name: retro
description: "Review of a delivered ticket with the retro agent, on facts, then writing of the lessons the user chooses, each where the agent that needs it reads it."
agent: retro
---

Run the `retro` agent as a subagent on the given ticket. Show its review as it is, then its lessons, numbered, each with its fact, its target file and its text. Ask the user which ones to keep; nothing is written before the answer.

For each lesson kept, write exactly the text proposed, in its target:

- a line of `.rico/rules/<zone>.md` or of `.rico/PROJECT.md`: add it, or replace the old line;
- a line of an extension: add it to `.rico/extensions/<agents|skills>/<name>.md`, created if it does not exist (the global one only if the user says so);
- a memory note: write the file in `.rico/memory/` and its line in `.rico/memory/MEMORY.md`; a note to correct is replaced, a note to remove is deleted with its line;
- an architecture decision: route it through the `architecture` skill ("revise" mode), validated by the user.

Then write `.rico/tickets/<KEY>/RETRO.md`: the line `retro: <date>`, then one line per lesson kept (its target file), or `no lesson kept`. `rico clean` looks for this file before it deletes the ticket's folder. Write it even when nothing was kept.

End with the list of the files written. A file that git sees in the repository is said: the user commits it.

Arguments: $ARGUMENTS
