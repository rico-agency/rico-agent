# Commands, in detail

Every command you type in your AI tool, the agents it runs and where it stops to ask you. `⏸` marks a stop: nothing goes further without your answer. Names are shown bare; with the default prefix they are `/rico-build`, `/rico-plan`…

![The roles](../assets/roles.svg)

```
/discover <idea>             optional, before any ticket or spec, same in both ways of working
  1. pm (problem)        → BRIEF.md: problem, outcome wanted, facts and assumptions ⏸
  2. exploration with you, in the session: five whys, how might we, inversion, pre-mortem
  3. pm (options)        → three to five options, sized by the analyst, recommendation ⏸ your choice
  4. pm (decision)       → scope in and out, success signals, handover ⏸
  5. next: /spec with the brief (Spec Driven Development), or ticket drafts then /refinement or /build
/design <topic|KEY> [journeys|mockup|review]   optional, same in both ways of working → UX.md
  journeys : designer → user journeys, screens, states, content, formats ⏸
  mockup   : designer reads the mockup with your design tool (Figma or any other) → inventory, values for the code, gaps ⏸
  review   : designer looks at what was built against the mockup and the design system → findings ⏸ → /do
/epics <topic>               optional, before the refinement, for a subject bigger than a ticket (a brief, an initiative)
  pm (epic framing) → analyst (order, size, risks) → pm (epics) → EPICS.md ⏸ → po (first slicing into stories) → STORIES.md ⏸
  you create the epics, then each one is refined below
/refinement (or /slice)
  1. po (framing)        → FRAMING.md: need, criteria, requests to the analyst
  2. analyst             → REFINEMENT-ANALYSIS.md: code, risks, blind spots, complexity
  3. po (slicing)        → REFINEMENT.md: functional/technical, async/sequential, questions
/build <KEY> [step|auto|me]  (if unspecified: asked at launch)
  1. analyst → ANALYSIS.md + PLAN.md + TRACE.md (+ blind spots) ⏸ validation → baseline_revision
  2. step : step → zone agent (else dev) → check → ⏸ commit validated
     auto : steps chained, local commits, stop at first blocker, never push
     me   : dev-assistant guides you → you code → check of your diff → ⏸ commit
  3. automatic reviewer on baseline..HEAD (3 lenses + blind spots)
     → fixes → reviewer re-review of the fixes (until no more findings)
     → guided file-by-file walkthrough offered (step and auto)
     → acceptance testing offered (/acceptance-testing, qa agent)
     → PR offered (/pr, publisher agent) → finishing steps
  4. summary
/acceptance-testing → qa             proposals → who plays (qa / you with the test cases / both)
                                      → REPORT.md, evidence, TEST-CASES.md
/architecture → architect            establish (at init) or revise a decision D-n, validated by you
/pr → publisher                      follows templates/PR.md → title + description
                                      → push? (checks, never --force) → create/update the PR?
                                      structure corrections → "save as template?"
/feedback  author:   publisher collects → analyst proposes per thread: fix, or comment only if needed
                                      → Validate / Correct (instruction) / Stop / Skip
                                      → zone dev fixes → commit → publisher pushes (+ useful comments), no "Done", thread never resolved
           reviewer: reviewer reviews → one simple comment per finding, validated one by one → verdict
                      → publisher publishes the review; follow-up: re-review, resolve / ping / wait
/quick <KEY | fix>                   short path for a small ticket: analyst confirms it is small → short plan ⏸ → code in one go → reviewer → ⏸ commit → PR
                                      back to /build as soon as it grows (file outside the plan, second zone, behavior not described…)
/plan <KEY> → analyst                ANALYSIS.md + PLAN.md + TRACE.md, validated plan, nothing coded
/do <KEY> [step|auto|me]             codes the validated plan, resumes at the first step not done
/retro → retro                        validated memory notes
/status [KEY | topic]                 where it stands, what blocks, the next command; reads only, runs no agent
```

## Traceability: `TRACE.md`

`TRACE.md` is the traceability table of a ticket, in both ways of working: one line per business rule or criterion (`C-n`), or per requirement (`R-n`) in Spec Driven Development, followed from its plan step to its code, its test, the review verdict and the acceptance result. The analyst creates it, the code agent, the review and the acceptance testing each fill their column, and the PR description reports what is not covered.

## The gate before coding

Before the first step is coded, `/do` passes a readiness gate: no open question a step depends on, every rule or requirement has a plan step, every step has its files, tests and completion criterion, blind spots are routed, and in Spec Driven Development the spec is validated and unchanged since the plan. A failed check codes nothing but proposes a fix per gap: "Validate" applies the proposals, "Correct" changes them, "Stop", or "Code anyway" (gaps recorded in the plan and repeated in the PR).

## A change along the way

A behavior nobody described that shows up while coding is a change along the way: nothing is coded for it, `/do` proposes the rule or requirement to add, and on "Validate" only that item is amended (spec or analysis, then plan and `TRACE.md`) before the build resumes. "Out of scope" records it and moves on.

---

Back to the [README](../README.md).
