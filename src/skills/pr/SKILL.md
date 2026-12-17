---
name: pr
description: Publishing for review — a single agent, publisher, establishes the project's PR conventions, drafts title and description from the template, checks the branch, pushes and creates or updates the PR / MR; each public step only on the user's approval. Use when the user runs /pr, accepts the PR proposed by /build, or asks to prepare, draft, push or create a PR or an MR.
argument-hint: "[<KEY> | PR/MR number]"
---

# PR

A single agent: `publisher`. Run it once, keep its session ID, and rerun **the same** one at each phase telling it which one, with the user's decision. It does not ask questions: the session asks them.

Each question offers "Validate", "Correct", "Stop", at most one specific option, and a free "Other" field.

Ticket key: argument, or taken from the branch name. From `/build`, also pass the `reviewer` output and the path of the acceptance testing report.

## 1. Conventions (on the project's first use)

If the `.rico/templates/PR.md` template is not yet validated, run `publisher` in "conventions" phase. Show what it found, each convention with its source, and its proposals for the rest.

Question: "Validate", "Correct" (the user says what), "Stop", plus "Start from an existing PR" (the user gives one, the same agent derives the conventions from it). An empty answer keeps the proposal, and say so.

Then rerun `publisher`: "conventions validated by the user: <list>" → it saves them. They will not be asked again for this project.

## 2. Drafting

Rerun `publisher` in "drafting" phase. Show the title and the description in full, then the `To complete`.

Question "Is the description OK?": "Validate", "Correct" (it revises), "Stop", plus "Fill in the To complete" (ask the questions, then rerun it with the answers).

**Save for the next PRs**: if the corrections touched the structure or a convention (section, order, title, language, labels, reviewers, target branch, tone), or if `publisher` proposed a change to the template, show the template diff. Question "Shall I save this template for the next PRs?": "Validate" (rerun it: "save the template, validated by the user"), "Stop", plus "Only for this PR".

## 3. Push

Rerun `publisher` in "pre-push check" phase and show: branch, remote, target, commits that would go out, lag behind the target, history rewrite, PR already open. If there is uncommitted work or if the branch is the target or protected: say so and stop.

Question "Shall I push the branch?": "Validate", "Stop" (nothing is pushed; the text stays in `.rico/pr/<KEY>.md`), plus "Update from the target first" (ask rebase or merge). On "Validate", rerun `publisher` in "push, validated by the user" phase (with `--force-with-lease` only if it announced it). Conflict or failing hook: show and stop.

## 4. PR/MR creation

Show exactly what will be sent: title, source and target branch, labels, reviewers, draft, creation or update of an existing PR.

Question "Shall I create the PR?": "Validate", "Stop" (the branch stays pushed; return the command or the link to create it later), plus "As draft". On "Validate", rerun `publisher` in "creation, validated by the user" phase.

Check the returned link before announcing it. Propose to follow the CI if it starts, without waiting for it automatically.

Return: the PR/MR link, what was pushed, or what remains to be done with the matching command.
