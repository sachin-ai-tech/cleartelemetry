# Contributing to ClearTelemetry

Thanks for helping users see what their apps collect.

## Good contributions

- New telemetry signal patterns (with a fake example line that should match)
- Known-app folder guides: where an app keeps local data on macOS / Windows / Linux
- False-positive fixes: harmless text that should not be flagged
- Documentation and translation improvements

## Rules

1. **Privacy first.** No contribution may make the tool print file contents,
   secrets, tokens, usernames, or absolute paths — in text or JSON.
2. **No network calls.** Ever. No analytics, no update checks, no exceptions.
3. **Zero dependencies.** Python standard library only.
4. **Tests required.** Run `python3 -m unittest discover -s tests` — all tests
   must pass. Add a test for new patterns.
5. **Honest claims.** No "first", "only", or "best" claims without proof.

## Never paste into issues or PRs

Real secrets, tokens, API keys, personal paths, or private log contents.
Use fake examples that show the pattern, not your data.
