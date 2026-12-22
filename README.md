# sanctions-screening

[![CI](https://github.com/harisri-sanjanan5/sanctions-screening/actions/workflows/ci.yml/badge.svg)](https://github.com/harisri-sanjanan5/sanctions-screening/actions/workflows/ci.yml)
[![CodeQL](https://github.com/harisri-sanjanan5/sanctions-screening/actions/workflows/codeql.yml/badge.svg)](https://github.com/harisri-sanjanan5/sanctions-screening/actions/workflows/codeql.yml)

**Aurenor Bank's sanctions screening service.** It scores a person, company or vessel name against the
bank's watchlist and reports potential matches, with an audit line for every decision. `payments-hub` calls
it for the debtor and creditor of every payment; onboarding and trade finance use the same API.

> Aurenor Bank is fictional. The watchlist in `data/` is entirely invented: no real people, entities,
> vessels or sanctions programmes. This estate is built and maintained with AI coding agents under human review.

```mermaid
flowchart LR
    PH[payments-hub] -->|POST /api/v1/screen| API
    KYC[corporate-onboarding-kyc] -->|POST /api/v1/screen/batch| API
    subgraph Service[sanctions-screening]
        API[FastAPI] --> N[Normalise<br/>case, diacritics,<br/>punctuation, order]
        N --> M[Score against every<br/>name and alias]
        M --> D{score >= threshold?}
        D --> A[(Audit line<br/>with list version)]
    end
    F[Nightly feed] -->|downloader| L[(watchlist.csv)]
    L -->|reload| M
```

## How matching works

1. **Normalise** both sides: case-fold, strip diacritics (`José` → `jose`), drop punctuation and honorifics,
   and sort tokens so word order does not matter (`KESTRIN, Borislav` = `Borislav Kestrin`).
2. **Score** against the primary name and every alias: the better of a token-sort ratio and a token-set
   ratio, plus a small bonus when every token sounds alike (Soundex).
3. **Decide**: a score at or above the threshold is a potential match. The service never clears or blocks a
   payment itself. It reports, and a human analyst decides.
4. **Audit**: every decision is logged with the request ID, caller, score and **list version** (a content
   hash), so any decision can be reproduced against the exact list in force at the time.

## Run it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt && pip install --no-deps -e .
uvicorn sanctions_screening.api:app --port 8091
# or
docker build -t sanctions-screening . && docker run -p 8091:8091 sanctions-screening
```

```bash
curl -s localhost:8091/api/v1/screen -H 'Content-Type: application/json' -d '{"name":"KESTRIN, Borislav"}'
```

API docs: <http://localhost:8091/docs>

| Endpoint | Purpose |
|---|---|
| `POST /api/v1/screen` | Screen one name (payments-hub contract) |
| `POST /api/v1/screen/batch` | Screen up to 1,000 names |
| `GET /api/v1/lists` | Active list version, size and load time |
| `POST /api/v1/lists/reload` | Reload the list from disk after a feed update |
| `GET /health` | Liveness |

To point payments-hub at this service, set `aurenor.payments.screening-mode=remote` and
`aurenor.payments.screening-service-url=http://localhost:8091`.

## Working with agents

[AGENTS.md](AGENTS.md) sets the rules. Because this is a control, any change to matching must show its effect
on true and false positives in the PR, and the threshold is never lowered to make a test pass.

## Part of the Aurenor Bank estate

`payments-hub` · `core-ledger` · **`sanctions-screening`** · `digital-banking-portal` · and more.
See the [payments-hub README](https://github.com/harisri-sanjanan5/payments-hub#part-of-the-aurenor-bank-estate).

## License

Demo use only; all rights reserved. See [LICENSE](LICENSE).
