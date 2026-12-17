# Rico

Before any work, read `README.md`, then the pages of `docs/` it links to: commands, ways of working, AI tools, CLI, layout. The user writes in French; answer in French. Sources stay in English.

After any change to `rico`, `rico_cli/`, `config/` or `src/`, run `python3 scripts/validate.py` (every static check, then the tests; `--fast` for the checks only; `python3 tests/run.py` for the tests alone, `python3 tests/run.py mcp` for one file; standard library only, throwaway HOME). A file the agents share is declared in `contracts/files.json`.

Test only in a sandbox: `T=$(mktemp -d); mkdir -p $T/h/repo; git -C $T/h/repo init -q; HOME=$T/h RICO_HOME=$T/h/.rico ./rico install $T/h/repo --yes`.
