# Agent rules

Setup, tests and deployment are in [README.md](README.md). These rules apply to every coding agent.

## After writing code

- Run `deslop-please` to check for sloppy code structure. It reads the Python files here.
- There is no ready-made Windows build. Where it is not installed, do not install it; say so in the handoff report, and Chat runs it during review.
- Fix what it reports from first principles. Do not hide errors with mechanical moves, `--ignore` or an allow file.
  - `module-cycle` and `tangle`: decide which layer each module belongs to.
  - `field-leak` and `shallow-module`: ask why the field or function is public, then narrow the interface once for all uses.
  - `time-in-test`: wait for the event itself, or pass the clock in.
- For a structural fix, show the user a before and after diagram first.

Tool: https://github.com/deterministic-machines/deslop-please
