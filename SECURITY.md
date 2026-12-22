# Security policy

`sanctions-screening` is a demonstration service for a fictional bank and holds only invented data.

## Reporting a vulnerability

Use **Security → Report a vulnerability** on this repository (private vulnerability reporting).
Do not open a public issue. Include the endpoint, a reproduction with invented names, and the impact.

## Controls in this repository

| Control | Where |
|---|---|
| CodeQL on every PR and weekly | `.github/workflows/codeql.yml` |
| Dependabot version and security updates | `.github/dependabot.yml` |
| Secret scanning and push protection | Repository settings |
| Protected `main`: PR, passing checks, CODEOWNER review | Repository rulesets |
| Every screening decision audited with the list version | `audit.py` |
| Container runs as a non-root user | `Dockerfile` |

## Known limitations (tracked as issues)

- The list-reload endpoint is not authenticated yet.
