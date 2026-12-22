# AGENTS.md

Rules for AI coding agents working in `sanctions-screening`. This service is a financial-crime control:
a change that makes it miss a listed name can let a sanctioned payment through. Work accordingly.

## What an agent may do

- Pick up issues labelled `agent-ready`. One issue per branch (`agent/<issue>-<slug>`), one branch per PR.
- Change code, tests and docs needed for the issue, and open a PR with the template filled in.
- Add synthetic test names. Every name must be invented.

## What an agent must not do

- Merge, approve, or dismiss reviews. Merging needs a human CODEOWNER.
- Push to `main`, force-push, or rewrite shared history.
- Lower `THRESHOLD`, remove normalisation steps, or skip names to make a test pass. If a fix seems to need
  that, stop and comment on the issue.
- Add real people, real entities or real sanctions-list extracts to the repository, including in tests.
- Log or return anything beyond what the API already exposes (no request bodies in error messages).
- Modify `.github/workflows`, `CODEOWNERS` or this file unless the issue explicitly asks for it.

## Build and verify

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt && pip install --no-deps -e .
ruff check . && ruff format --check .
pytest                                    # unit + API tests with coverage
uvicorn sanctions_screening.api:app --port 8091
```

Any PR that changes `normalize.py` or `matching.py` must include the before/after evaluation table from the
PR template: how many listed-name variants match, and how many ordinary customer names are held.

## Code map

| Module | Responsibility |
|---|---|
| `normalize.py` | Case folding, diacritics, punctuation, honorifics, token order |
| `phonetic.py` | Soundex, used only as a small tie-breaker |
| `matching.py` | Scores a name against every entry and alias; threshold and candidate ranking |
| `watchlist.py` | Loads the CSV list, versions it by content hash, reloads it |
| `audit.py` | One JSON audit line per decision, with the list version |
| `api.py` | FastAPI endpoints; `POST /api/v1/screen` is the payments-hub contract |
| `downloader.py` | Nightly feed download |

## Contract with payments-hub

`POST /api/v1/screen` with `{"name", "country"}` returns at least `potentialMatch`, `matchedEntry` and
`score`. payments-hub fails closed on errors, so a 5xx holds payments: treat availability as a control too.
Do not rename or remove these fields.
