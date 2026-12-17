# Rico

Before any work, read `README.md`, then the pages of `docs/` it links to: commands, ways of working, AI tools, CLI, layout. The user writes in French; answer in French. Sources stay in English.

After any change to `rico`, `rico_cli/`, `config/` or `src/`, run `python3 tests/test_rico.py` (standard library only, throwaway HOME).

Test only in a sandbox: `T=$(mktemp -d); mkdir -p $T/h/repo; git -C $T/h/repo init -q; HOME=$T/h RICO_HOME=$T/h/.rico ./rico init $T/h/repo --yes`.
