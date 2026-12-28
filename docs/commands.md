# Commands, in detail

You type these commands in your AI tool, in the repository where you ran `rico install`.

Three things are true for all of them:

- **A command stops and asks.** At each stop you get "Validate", "Correct" or "Stop", and you can always type your own answer.
- **Nothing is public without your yes.** No push, pull request or comment happens on its own, and no commit either, except the local commits of [`auto`](#let-it-run-alone-auto), which you ask for. `rico guard` makes the AI tool itself ask before a push or a pull request, where it has such a rule ([details](cli.md#ask-before-a-push)).
- **You can leave and come back.** The work is saved in files. `/rico-status` tells you where you are.

Lost? `/rico-help` says what to do now and lists the commands. Ask it a question too: `/rico-help how do I review a pull request?`.

A `<ticket>` is a key from your ticket tool (`PROJ-123`) or a sentence.

## Do a ticket

### `/rico-build <ticket>`

The full path, from the ticket to the pull request. The agents write, the `rico` command checks, you decide:

<p align="center"><img src="../assets/workflow.svg" alt="You, the agents and the rico command, from the plan to the pull request" width="720"></p>

0. **Estimate.** Before any agent runs, Rico sizes the ticket from its text and a quick look at what it touches, then proposes a path (`/rico-quick` for a small one, the full plan, or a refinement first for a big or vague one) and the effort the agents will work with. **Stop: you choose.**
1. **Analysis and plan.** The analyst reads the ticket and the code, then writes the plan: small steps, one commit each. The reviewer, who did not write it, checks it point by point: every rule has a step, the order holds, the architecture decisions are respected, the tests are planned, and, if the ticket went through `/rico-refinement`, every criterion and every answer of the refinement is in the plan or has a reason not to be. `rico trace check` then checks, without an agent, that each rule has its step ([details](cli.md#check-the-follow-up-of-a-ticket)). **Stop: you validate the plan, with that verdict in front of you.**
2. **Expected tests, if you want them.** Before any code, and before any test, the qa agent writes the scenarios that say what the code must do, grouped by criterion, each in three short lines: given a cart of 200 €, when I check out, then I pay 180 €. It also asks what a right screen does not show: what must be saved, and who must not have access. The reviewer checks that no rule, limit or error case is missing. **Stop: you validate the scenarios**, by their number ("fix 2: it is 5.90 €"), while they are still sentences: nothing is written in the code yet. They are kept in a file you can reopen later, `.rico/tickets/<ticket>/SCENARIOS.md`. Only then does the qa agent write the tests, one per validated scenario and none more, and the reviewer checks that each test says what its scenario says and fails without the code. **Stop: you validate the commit.** Rico commits the tests and locks them with `rico expect lock`: the files become read-only, and the AI tools that have a rule for it refuse to edit them. While coding, `rico expect check` runs before each commit: if a locked test changed, Rico stops and shows you the diff, and only you can accept it. After the review, the qa agent writes plausible mistakes and `rico expect selftest` puts each one in the code: a mistake the tests let through is a missing test, which you can add.
3. **Code.** You choose how:
   - `step`: one step at a time. **Stop after each step: you validate the commit.**
   - `auto`: all the steps in a row, with local commits, then the rest without a question, up to the pull request ready to send ([details](#let-it-run-alone-auto)). It stops at the first problem and never pushes.
   - `me`: you write the code and an assistant guides you and checks your diff.
4. **Review.** The reviewer reads everything that changed. Problems are fixed, then reviewed again, until nothing is left. It also sorts the files by risk: at most five to read yourself, because a mistake there costs much and does not show on the screen (money, data saved, access, what leaves, what cannot be undone), each with the question to ask while reading. The guided walk through the files starts with them.
5. **Then, each one offered:** a guided walk through the changed files, acceptance testing, the pull request.

If part of the work is already done (a refinement, a validated plan), `/rico-build` starts from there.

### `/rico-quick <ticket or sentence>`

The short path, for a small fix.

1. If you are on the main branch, Rico proposes the branch of the ticket and creates it on your yes. Nothing is pushed.
2. The analyst checks that it really is small and writes a short plan. **Stop: you validate.**
3. The code is written in one go, then reviewed.
4. **Stop: you validate the commit**, with the sensitive files to read yourself, if any. The pull request is offered.

If the fix grows (a file outside the plan, a second part of the code, a behavior nobody described), Rico says so and sends you to `/rico-build`.

### Let it run alone: `auto`

Add `auto` at the end of either command: `/rico-build PROJ-42 auto`, `/rico-quick PROJ-42 auto`.

- **You decide at the start.** The path, the plan and, in `/rico-build`, the scenarios of the expected tests.
- **Then Rico goes on without a question.** The code with its local commits, the review, the fixes that have one clear answer (two rounds at most), the mutants, the draft of the pull request.
- **It stops for a problem only.** A test still red after a fix, a locked test that changed, a file outside the plan, a behavior nobody described. You answer, and it goes on.
- **You decide at the end.** Rico shows what was done, what is left, what was not checked and the files to read yourself. Nothing is pushed before your yes.

What it never does alone: unlock a test, choose a business rule, push. The guided walk and the acceptance testing are not run: they are offered at the end. What the review could not fix on its own, and the mutants the tests missed, are listed there too, not hidden.

Your AI tool may still ask its own permission questions, to run a command or to edit a file: they come from its settings, not from Rico.

### `/rico-plan <ticket>` and `/rico-do <ticket>`

The two halves of `/rico-build`, when you want them apart.

- `/rico-plan` writes the analysis and the plan, and has the plan checked by the reviewer. Then it offers the expected tests, locked once you validate them. Nothing is coded.
- `/rico-do` codes a validated plan, and resumes at the first step that is not done. Without a plan, it offers to make one. On the main branch, it proposes the branch of the ticket first. Once every step is done, if the ticket has locked tests, it runs the mutants: the qa agent writes plausible mistakes and `rico expect selftest` checks that the tests catch each one.
- **Step by step**, each step ends with a stop: the diff summary and the checks. Rico then asks whether you want to review the step's files one by one. If yes, you see a table of the files, then each file with what was done and why, its diff and what deserves your eye, and you validate, correct or stop after each one. If no, you go straight to the commit question.

## Before the code

### `/rico-discover <idea>`

For an idea that is not a ticket yet.

1. The pm writes down the problem and the outcome you want. **Stop.**
2. You explore it together, in the conversation.
3. The pm proposes three to five options, sized by the analyst, with a recommendation. **Stop: you choose.**
4. The pm writes the decision: what is in, what is out, how you will know it worked. **Stop.**

The result is a brief. From there: ticket drafts to refine or build.

### `/rico-design <topic or ticket>`

Three uses, all written in one file the other agents read:

- `journeys`: the designer describes user journeys, screens, states and texts. No mockup needed.
- `mockup`: the designer reads a mockup with your design tool (Figma or any other you connected) and lists what the code needs. You can give the link.
- `review`: the designer compares what was built with the mockup.

The designer never changes anything in your design tool.

### `/rico-epics <topic>`

For a subject bigger than one ticket.

1. The pm proposes epics, the analyst sizes and orders them, the pm decides. **Stop.**
2. The po cuts each epic into first stories. **Stop.**

You create the epics and stories in your ticket tool yourself. Each one is then refined or built.

### `/rico-refinement <ticket>`

For a ticket that is big or vague.

1. The po writes down the need and its criteria.
2. The analyst looks at the code: what is affected, the risks, what nobody thought of.
3. The po slices the ticket and lists the open questions.

`/rico-slice` runs the same steps on a need or an epic.

## Review and deliver

### `/rico-review`

Reviews a local diff, a branch or a pull request. The reviewer never modifies the code. After fixes, it reviews again.

- **Four lenses**, one after the other: edge cases, what no test would catch, the rules and architecture decisions of your project, and security on what the change touches.
- **It runs the checks**: the format check, the static analysis and the tests of the parts touched. What it could not run is written in the blind spots; it never says tests pass without having run them.
- **It challenges its own findings** before showing them. One it can prove wrong is dropped; each one kept says `confirmed` or `to check`. A problem that was already there before the change is listed apart.

### `/rico-acceptance-testing`

Tests what was built against the ticket. The qa proposes the cases, then you choose who plays them: the qa, you with written test cases, or both. You get a report with the evidence.

### `/rico-pr`

Everything around a pull request, with the publisher. Rico looks at the pull request of the branch and says which path it takes; an instruction chooses it instead: `/rico-pr description`, `/rico-pr feedback`, `/rico-pr review 123`, `/rico-pr follow 123`.

- **No pull request yet.** The publisher writes the title and the description, following your project's template. If you correct the structure of the description, Rico offers to save it as the template.
  - **Stop: push?** Checks run first. Never a forced push.
  - **Stop: create or update the pull request?**
- **Your pull request has comments.** For each comment, the analyst proposes a fix, or a reply when one is needed. You validate, correct, skip or stop. The fixes are coded, committed, then pushed. A thread belongs to the reviewer: Rico never resolves it and never answers "Done".
- **Someone else's pull request.** The reviewer reads the code and proposes one simple comment per finding. You validate them one by one, then the review is published. Run it again later to follow your review: what was fixed, what is still missing.

## Keep the project in shape

### `/rico-init`

Once per project. Later, `/rico-architecture verify` checks that what it wrote still matches the code. Rico reads the code and writes the project sheet, the rules of each part of the code and the architecture decisions. It can propose dev agents that know one part of your project.

### `/rico-architecture`

Records an architecture decision, or revises one. A replaced decision is marked, never deleted. You validate every change.

`/rico-architecture verify` checks that what Rico wrote at `/rico-init` still matches the code: each decision, the layers and flows, the project sheet (zones, commands, tools), the rules of each part, and the structural changes no document mentions, such as a new service or a replaced library. Run it when the code changed outside Rico, for example after work by colleagues. The architect writes nothing: it lists each difference with a correction, and you validate, correct or ignore them one by one. When the code breaks a decision, it is not changed here: that is a ticket.

### `/rico-retro`

After a ticket: what went well, what did not, what to remember. You choose what is kept. The next tickets read it.

- **It works on facts.** It compares the files the plan named with the files really changed, reads what the review and the tests caught, and drops what it cannot back with a line of the ticket, a commit or a thread.
- **It checks what was already written.** For each note, rule and decision that applied to the ticket: followed, not followed, or wrong. A note that did not prevent the problem is reworded or moved, not repeated.
- **Each lesson goes where it will be read.** A rule of one part of the code goes to the rules of that part, a habit of one agent to its extension, a fact of the project to the project sheet, a change of architecture to a decision, and the rest to a memory note that says when it applies.

### `/rico-clean`

Tidies the ticket folders once the tickets are merged. It lists them, says which are merged and which had their retro, offers the retro of each merged ticket (the lessons are drawn from the folder, so it comes first), then asks before it deletes. The deletion itself is [`rico clean`](cli.md#clean-the-tickets); nothing else is touched.

### `/rico-status`

Says where a ticket stands, what blocks it and which command to run next. It only reads: no agent runs, nothing changes.

### `/rico-help [question]`

Says what to do now: `/rico-init` if the project has not been scanned yet, the ticket in progress, or how to start one. Then it lists the commands by moment of the work. With a question, it answers with the command that does it. It only reads, like `/rico-status`, which it points to for the detail of a ticket.

## Three safeguards

**Traceability.** For each ticket, a table follows every rule the ticket states: the plan step that covers it, the code, the test, the review, the acceptance result. The pull request description says what is not covered.

**The gate before coding.** Before the first line of code, `/rico-do` checks that the plan is ready: no open question a step depends on, every rule has a step, every step has its files and tests. If something is missing, nothing is coded and Rico proposes a fix for each gap. You can apply them, change them, stop, or code anyway (the gaps are then written in the pull request).

**A change along the way.** If a behavior nobody described shows up while coding, nothing is coded for it. Rico proposes the rule to add. On your yes, only that rule is added to the plan and the work resumes. You can also set it aside as out of scope.

---

The files behind all this: [contracts](../contracts/README.md). Back to the [README](../README.md).
