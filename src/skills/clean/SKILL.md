---
name: clean
description: Cleans the ticket folders of the project — lists the tickets, says which are merged and which have had their retro, proposes the retro of each merged ticket before anything is deleted, then deletes the folders the user chooses with `rico clean`. Use when the user runs /clean, asks to clean, tidy or delete old tickets, or asks which tickets can go.
argument-hint: "[TICKET-KEY ...]   (nothing: the merged tickets)"
---

# Clean

A ticket folder (`.rico/tickets/<KEY>/`) holds the analysis, the plan, the trace and the locked tests of one ticket. The retro reads it: once the folder is gone, the lessons can no longer be drawn from it. So the retro comes first, and the deletion is the CLI's, never yours.

Nothing is deleted by this skill itself: only `rico clean`, and only after the user's "Validate".

## 1. List

Run `rico tickets` and show its output as it is. Group it for the user in three lines: the tickets that are merged and have had their retro (ready to delete), the merged ones with no retro yet, and the others (in progress, no plan, merge unknown).

A ticket the CLI cannot see as merged may still be: a squash merge leaves no trace of its commits. Never decide for the user that one is merged: ask.

Arguments given: work on these tickets only. Nothing to clean: say so and stop.

## 2. Retro first

For each merged ticket with no retro, one question per ticket "Run the retro of `<KEY>` before deleting it?":

- "Validate": run the `retro` command on `<KEY>` here, in full, with its own stops. It writes `RETRO.md` in the ticket folder when it ends.
- "Skip the retro": the ticket will be deleted with `--no-retro`. Say that the lessons of this ticket are lost.
- "Stop": nothing else is asked, nothing is deleted.

## 3. Delete

Show the list of the folders to delete (the tickets the user chose, with their state), then ask "Delete these ticket folders? This cannot be undone.": "Validate", "Correct" (the user removes or adds tickets), "Stop".

After "Validate", run `rico clean <KEY>... --yes`, adding `--no-retro` for the tickets whose retro was skipped, and `--force` only for a ticket the user said is merged although the CLI does not see it. Show what it printed.

The memory, the rules, the agents, and the folders `.rico/pr/` and `.rico/qa/` are never touched. Say it once at the end, with what was deleted.
