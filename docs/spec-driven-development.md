# Two ways of working

Rico works in one of two ways. You choose at `rico install`, right after the language, and you can change later:

```sh
rico mode sdd        # Spec Driven Development
rico mode agentic    # Agentic workflow
```

## Which one to choose

| | Agentic workflow | Spec Driven Development |
|---|---|---|
| The source of truth | the ticket | a written spec |
| What stays after delivery | the code and the tests | the code, the tests and the spec |
| Who writes the code | the agents, or you with a guide | the agents, always |
| What goes in your repository | nothing | the specs, the architecture and the rules, after your validation |
| A good fit when | tickets are clear and short-lived | a feature lives long and must stay documented |

The agents and most commands are the same in both. Spec Driven Development adds rules to each agent and one command, `/rico-spec`.

## Agentic workflow

The ticket says what to do. The usual path:

1. `/rico-refinement <ticket>` if the ticket is big or vague.
2. `/rico-build <ticket>`: plan, code, review, tests, pull request.

Plans and analyses are working files. They stay outside git and can be thrown away once the ticket is delivered.

## Spec Driven Development

The spec says what the feature must do, as numbered requirements (`R-1`, `R-2`…), each with criteria you can check without reading the code. Everything else follows from it:

1. `/rico-spec <feature>`: the po writes the spec, the analyst checks it, you validate it.
2. `/rico-plan <ticket>`: every step of the plan names the requirements it covers.
3. `/rico-do <ticket>`: the agents write all the code. You do not code and you are not asked at each step, unless you ask for it with `step`.
4. The review is done against the spec, the acceptance tests come from its criteria, and the pull request lists the requirements delivered.

### The history of a spec

Each spec ends with its history: one line per requirement added, changed or removed, with the date, the ticket and the reason. A changed requirement keeps its old wording there.

| Date | Ticket | What changed | Why |
|---|---|---|---|
| 2026-03-02 | SHOP-212 | R-4 changed (was: "a basket expires after 24 h") | Legal asked for 7 days |
| 2026-01-15 | SHOP-180 | created: R-1 to R-5 | First version |

A line is written only when you validate the change, and is never rewritten afterwards. Six months later, it answers "why does it work this way?" without digging in git.

### Small changes do not need the spec

Not everything goes through a spec. Ask one question: after this change, does the spec still say the truth without being edited?

| The change | What to run |
|---|---|
| A bug (the code does not do what the spec says), a refactor, a wording, a dependency, tests | `/rico-quick <ticket>`, or `/rico-plan` if it is not small. The spec is not touched. |
| What the feature must do changes, or nobody can tell | `/rico-spec <feature>` first. |

The review still protects you: a small change that turns out to change a behavior is blocked, and sent back to the spec.

### Where the specs, the architecture and the rules live

In your repository, in a team folder you choose at `rico install` (`_rico` by default). They are committed and pushed with the code, after your validation, so they follow your branches and reach your team.

The folder is created as soon as you choose this way of working, with the architecture and the rules of your project and an empty `specs/INDEX.md`: git sees them as new, and you commit them when you want. This folder is the one thing Rico writes in your repository. Tickets, plans and reports stay outside git.

```
_rico/
├── ARCHITECTURE.md           the decisions D-n the specs and the plans cite
├── DESIGN.md                 optional: the design system, with its rules U-n
├── rules/<zone>.md           the rules of each part of the code
└── specs/
    ├── INDEX.md              the list of specs and their status
    ├── PRODUCT.md            optional: what every feature shares
    └── <feature>/
        ├── SPEC.md           the requirements
        ├── UX.md             optional: journeys, screens and states of the feature
        └── SOURCES.md        only after an import: what existed before
```

The architecture and the rules move with the way of working: `rico mode sdd` takes them from your project folder to the repository, and `rico mode agentic` copies them back outside git, leaving the copy of the repository as it is. Rico never replaces a file that is already there. So after a round trip there can be two copies, and only one is read: when the two differ, `rico mode` says which one the agents read and which is the most recent, and leaves both for you to merge. The UX of a feature is written at `/rico-spec`, once the spec is validated, from the journeys and the mockup reading that `/rico-design` produced for the ticket: only what lasts is kept, each screen and state tied to its requirement. The design system is written by `/rico-design system`, from your design documents, your design tool and the theme of your code: it points to your documents instead of copying them, and the specs and the UX reviews cite its rules. Your agents, their models, your team rules file (`AGENTS.md`), the project sheet and the memory are never shared: they stay in your project folder.

### More with `/rico-spec`

| Command | Use it to |
|---|---|
| `/rico-spec <feature>` | Write a spec, or change one. Requirement numbers never change and are never reused. |
| `/rico-spec import [folder]` | Give a spec to a feature that already exists. Rico reads your documents and your code, shows where they agree and where they contradict each other, and you settle each contradiction. Your documents are never modified. |
| `/rico-spec audit [feature]` | Check that the code still does what the spec says, requirement by requirement. For each gap you decide: fix the code, change the spec, or later. |
| `/rico-spec product` | Write what all features share: users, vocabulary, and requirements such as speed or accessibility, each with a measure. |

---

Back to the [README](../README.md).
