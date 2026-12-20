---
name: pr
description: Everything around a pull request / merge request, with the publisher agent — chooses the path from the state of the PR, or from the instruction given — no PR yet, drafts title and description, then pushes and creates it; the user's own PR with open threads, handles the feedback (analyst proposes a fix or a comment, the dev agent applies, never resolving a thread); someone else's PR, does the review or follows it. Each public step only on the user's approval. Use when the user runs /pr, accepts the PR proposed by /build or /quick, or asks to prepare, push or create a PR or an MR, to handle review comments, or to review someone else's PR.
argument-hint: "[description | feedback | review | follow] [<KEY> | PR/MR number]"
---

# PR

Everything happens in the main session, which passes the work from one agent to another and asks the questions one at a time. Keep each agent's session ID and rerun **the same** one at each phase, telling it which one, with the user's decision. Agents do not ask questions: the session asks them. Nothing is pushed, published, approved or resolved without "Validate".

Each question offers "Validate", "Correct", "Stop", at most one specific option, and a free "Other" field.

**The thread belongs to the reviewer**: they are the one who validates and resolves it. As author, never resolve a thread. As reviewer, the user can resolve the threads they opened, only when they validate it.

## 0. Which path

PR/MR: the number given, otherwise the one of the current branch, if any. Look it up read-only (`gh pr view` / `glab mr view`): its author, its open threads, and whether the logged-in user (`gh api user` / `glab api user`) already reviewed it.

| Instruction given | Otherwise, when | Path |
|---|---|---|
| `description` | no PR open for the branch | **D. Draft and open the PR** |
| `feedback` | the user's own PR, with open threads | **A. Handle the feedback on my PR** |
| `review` | someone else's PR, not reviewed by the user yet | **B. Review someone else's PR** |
| `follow` | someone else's PR, already reviewed by the user | **C. Follow my review** |

The user's own PR without open threads, and no instruction: path **D**, to update its description.

Announce the chosen path with its reason, in one line; the user can choose another one through "Other". From `/build` or `/quick`, the path is **D**.

## D. Draft and open the PR

Ticket key: the one given, or taken from the branch name. From `/build`, also pass the `reviewer` output and the path of the acceptance testing report.

### D1. Conventions (on the project's first use)

If the `.rico/templates/PR.md` template is not yet validated, run `publisher` in "conventions" phase. Show what it found, each convention with its source, and its proposals for the rest.

Question: "Validate", "Correct" (the user says what), "Stop", plus "Start from an existing PR" (the user gives one, the same agent derives the conventions from it). An empty answer keeps the proposal, and say so.

Then rerun `publisher`: "conventions validated by the user: <list>" → it saves them. They will not be asked again for this project.

### D2. Drafting

Rerun `publisher` in "drafting" phase. Show the title and the description in full, then the `To complete`.

Question "Is the description OK?": "Validate", "Correct" (it revises), "Stop", plus "Fill in the To complete" (ask the questions, then rerun it with the answers).

**Save for the next PRs**: if the corrections touched the structure or a convention (section, order, title, language, labels, reviewers, target branch, tone), or if `publisher` proposed a change to the template, show the template diff. Question "Shall I save this template for the next PRs?": "Validate" (rerun it: "save the template, validated by the user"), "Stop", plus "Only for this PR".

### D3. Push

Rerun `publisher` in "pre-push check" phase and show: branch, remote, target, commits that would go out, lag behind the target, history rewrite, PR already open. If there is uncommitted work or if the branch is the target or protected: say so and stop.

Question "Shall I push the branch?": "Validate", "Stop" (nothing is pushed; the text stays in `.rico/pr/<KEY>.md`), plus "Update from the target first" (ask rebase or merge). On "Validate", rerun `publisher` in "push, validated by the user" phase (with `--force-with-lease` only if it announced it). Conflict or failing hook: show and stop.

### D4. PR/MR creation

Show exactly what will be sent: title, source and target branch, labels, reviewers, draft, creation or update of an existing PR.

Question "Shall I create the PR?": "Validate", "Stop" (the branch stays pushed; return the command or the link to create it later), plus "As draft". On "Validate", rerun `publisher` in "creation, validated by the user" phase.

Check the returned link before announcing it. Propose to follow the CI if it starts, without waiting for it automatically.

Return: the PR/MR link, what was pushed, or what remains to be done with the matching command.

## A. Handle the feedback on my PR

### A1. Survey — `publisher`

Run `publisher` in "feedback survey" phase on the PR/MR of step 0. Ticket key: taken from the branch or the PR.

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
