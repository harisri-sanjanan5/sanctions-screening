# Contributing

Humans and AI agents follow the same workflow; agents also follow [AGENTS.md](AGENTS.md).

1. Start from an issue with acceptance criteria.
2. Branch from `main`: `fix/<n>-slug`, `feat/<n>-slug`, or `agent/<n>-slug`.
3. `ruff check . && ruff format --check . && pytest` must pass.
4. If you change matching or normalisation, fill in the evaluation table in the PR template.
5. CI, CodeQL and a CODEOWNER approval are required to merge. Squash-merge with a Conventional Commit title.

## Test data

Use only invented names. Add new watchlist entries with the `AWL-` prefix and a `DEMO-` programme code.
