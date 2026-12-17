---
name: feedback
description: Review feedback on a PR / MR, both ways — if the user is the author, publisher surveys the threads, analyst proposes for each a fix or, only if needed, a comment, the dev agent applies, publisher pushes and comments, never resolving a thread; if the user reviews someone else's PR, reviewer reads it, each finding becomes a simple comment validated one by one, publisher publishes the review and its verdict, then follows the author's replies. Use when the user runs /feedback, or asks to handle the feedback on their PR, or to do, publish or follow the review of a PR.
argument-hint: "[PR/MR number, otherwise the one of the current branch]"
---

# Feedback

**The thread belongs to the reviewer**: they are the one who validates and resolves it. As author, never resolve a thread. As reviewer, the user can resolve the threads they opened, only when they validate it.

Everything happens in the main session, which passes the work from one agent to another and asks the questions one at a time. Keep each agent's session ID to rerun it. Nothing is published, pushed, approved or resolved without "Validate".

Each question offers "Validate", "Correct", "Stop", at most one specific option, and a free "Other" field.

## 0. Who is the user on this PR?

PR/MR: the argument, otherwise the one of the current branch. Compare its author to the logged-in user (`gh api user` / `glab api user`), and check whether they already reviewed the PR (threads opened by them, review already published).

- Author → **A. Handle the feedback on my PR**.
- Not author, no review from them yet → **B. Do the review**.
- Not author, review already published → **C. Follow my review**.

Announce the chosen case with its reason; the user can choose another one through "Other".

## A. Handle the feedback on my PR

### A1. Survey — `publisher`

Run `publisher` in "feedback survey" phase on the PR/MR (argument, otherwise the one of the current branch). Ticket key: taken from the branch or the PR.

### A2. Analysis — `analyst`, "feedback" mode

Run `analyst` in "feedback" mode with `.rico/pr/<KEY>-feedback.md`. Show the table of threads (no., author, `file:line`, feedback in one line, fix or reply), then move to the first thread.

### A3. One thread at a time

Show: `n/total · author · file:line` with the link; the full feedback and the replies already made; the current code; the opinion in two sentences; the proposal (diff, possibly with a comment if needed; or comment only).

Question "And for this thread?": "Validate" (the proposal is kept; the thread itself stays with the reviewer), "Correct" (the user gives an instruction: rerun the same `analyst` on this thread with the instruction, show, ask again), "Stop" (move to step A4 with what is validated), plus "Skip" (thread without action). Note the decision.

### A4. Apply and commit — zone's dev agent

For each zone with validated fixes, run its dev agent (zones table of the sheet; failing that `dev`) with the validated diffs to apply **exactly**, and nothing else. Check here: the diff contains only these fixes, analysis and tests pass.

Commit: message in the sheet's format, naming the handled feedback, and files. Question: "Validate" (commit, without `Co-Authored-By`), "Correct" (the message), "Stop".

### A5. Push — `publisher`

Rerun `publisher` in "pre-push check" phase, show branch and commits. Question "Shall I push?": "Validate" ("push, validated by the user" phase), "Stop" (the comments that go with a fix will not be published).

### A6. Comments — `publisher`

Do not reply "Done": a fixed thread has no message. If no comment is kept, skip this step. Otherwise, show the kept comments, thread by thread. Question "Shall I publish these comments?": "Validate" ("comments, validated by the user" phase, saying whether the push is done), "Correct" (a comment to revise: back to the `analyst` on this thread), "Stop" (nothing is published; the texts stay in `.rico/pr/<KEY>-feedback.md`). Never a resolved thread.

### A7. Wrap-up

Fixed threads (with the commit), commented threads, skipped threads, what was not checked. Propose a `reviewer` re-review of the fixes if they are significant, and `/retro` if some feedback comes up often. If a feedback reveals a habit to keep ("always check X"), propose one line for the extension of the agent concerned (`.rico/extensions/agents/<name>.md`); question "Validate" (append it), "Correct", "Stop".

## B. Review someone else's PR

Only the code counts: not the commit format, nor the description, nor the author's local state. Tone of the comments: simple, short, kind, understandable; for each, the problem, a concrete scenario that triggers it and a suggestion; a question rather than an order when unsure; no gratuitous matter-of-taste remark (prefix `nit:` if one is kept), no emoji.

### B1. Read

Read it without touching the user's checkout: worktree on the PR branch (`git fetch`, `git worktree add …`, `rico link <projet> <worktree>`), as the `review` skill says. Run `reviewer` on the PR (diff against its target, existing threads, ticket and mockup if linked). Keep its session ID.

### B2. One finding at a time

Show the table of findings (no., severity, `file:line`, one line). Then for each: the code concerned, the finding and its scenario, and the **proposed comment** as it will be published (with a code suggestion if short).

Question "Shall I keep this comment?": "Validate", "Correct" (instruction: rephrase, soften, turn into a question, remove the suggestion…; the same `reviewer` revises), "Stop" (move to the verdict with what is kept), plus "Skip" (finding not published).

The user can add their own remarks through "Other": rephrase them in the same tone and attach them to a `file:line`.

### B3. Verdict

Propose a verdict based on the kept findings, with a short overall message (what is good, what blocks): "Comment" (remarks without blocker), "Request changes" (at least one blocking finding), "Approve" (nothing blocking). Question: "Validate" (the proposed verdict), "Correct" (another verdict or another message), "Stop" (nothing is published; everything stays in `.rico/pr/<KEY or no.>-review.md`). Never approve if the user did not choose it.

### B4. Publish

Rerun `publisher` in "review, validated by the user" phase: one comment per line concerned and the overall message, in a single review with the verdict. Check the links, propose to delete the worktree.

## C. Follow my review

### C1. Survey

Rerun `publisher` in "review follow-up" phase: my open threads, the author's replies, the commits pushed since my review.

### C2. Re-review

Rerun `reviewer` (same session if possible) on the commits added since the review, with my threads: for each, fixed, partially, not fixed, or author reply to assess; then the new problems introduced.

### C3. One thread at a time

Propose: "Resolve" (fixed, or convincing reply), "Nudge" (short and simple comment: what is still missing), or "Wait". Question: "Validate" (the proposal), "Correct" (instruction), "Stop", plus "Skip".

### C4. Publish and verdict

Show what will be published (nudge comments, threads to resolve, possible new findings) and the updated verdict. Question: "Validate" (`publisher` in "follow-up, validated by the user" phase), "Correct", "Stop". Approve only if the user chooses it.
