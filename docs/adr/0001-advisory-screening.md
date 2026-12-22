# ADR 0001: Screening is advisory; callers hold, humans decide

- Status: Accepted
- Date: 2026-04-14

## Context

Several systems need sanctions screening: payments, onboarding, trade finance. Each could embed its own
matching, or call one service. Separately, someone has to decide what happens to a payment when a name
looks like a listed party.

## Decision

1. One screening service, one watchlist, one matching algorithm, called over HTTP by every channel.
2. The service only **reports** potential matches with a score and candidates. It never blocks, holds or
   releases anything. Callers hold the transaction; a human analyst makes the final decision.
3. Every decision is audited with a content hash of the list version in force.
4. Callers fail closed: if the service is unavailable, transactions are held, not released.

## Consequences

- Matching can be tuned in one place, with one evaluation, for every channel.
- Availability becomes a control: an outage holds payments bank-wide, so the service must be simple and fast.
- Audit lines are only useful if the list version is always accurate.
