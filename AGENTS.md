# Rico

Before any work, read `docs/session/HANDOFF.md`: goal, user rules, layout, workflow, state and to-do. The user writes in French; answer in French. Sources stay in English.

Test only in a sandbox: `T=$(mktemp -d); mkdir -p $T/h/repo; git -C $T/h/repo init -q; HOME=$T/h RICO_HOME=$T/h/.rico ./rico init $T/h/repo --yes`.
