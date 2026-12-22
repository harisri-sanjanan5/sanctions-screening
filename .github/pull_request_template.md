## What and why

<!-- One or two sentences. Link the issue: "Closes #123". -->

Closes #

## Author

- [ ] Human
- [ ] AI agent (name/version):

## Change type

- [ ] Bug fix
- [ ] Feature / story
- [ ] Tests only
- [ ] Refactor (no behaviour change)
- [ ] Dependency / security remediation
- [ ] Documentation

## Screening impact

- [ ] No change to which names match, **or** the evaluation below shows the effect
- [ ] Threshold not lowered to make a test pass
- [ ] No real names, real sanctions-list data or client data in code, tests, commits or this description

### Evaluation (required if matching or normalisation changed)

| Set | Before | After |
|---|---|---|
| Watchlist names and variants matched (true positives) | | |
| Ordinary customer names held (false positives) | | |

## Checks

- [ ] `ruff check . && ruff format --check .`
- [ ] `pytest` passes; new behaviour has tests
