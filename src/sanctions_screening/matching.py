"""Fuzzy matching of a name against every watchlist entry and alias."""

from dataclasses import dataclass

from rapidfuzz import fuzz

from .normalize import normalise, tokens
from .phonetic import same_sound
from .watchlist import WatchlistEntry

THRESHOLD = 0.92
PHONETIC_BONUS = 0.02
MAX_CANDIDATES = 5


@dataclass(frozen=True)
class Candidate:
    entry: WatchlistEntry
    matched_name: str
    score: float

    @property
    def is_alias(self) -> bool:
        return self.matched_name != self.entry.name


@dataclass(frozen=True)
class Outcome:
    screened_name: str
    potential_match: bool
    candidates: tuple[Candidate, ...]

    @property
    def best(self) -> Candidate | None:
        return self.candidates[0] if self.candidates else None


def score(
    query_normalised: str, query_tokens: list[str], entry_normalised: str, entry_tokens: tuple[str, ...]
) -> float:
    """Similarity in [0, 1]: the better of token-sort and token-set ratios, plus a small phonetic bonus."""
    base = (
        max(
            fuzz.ratio(query_normalised, entry_normalised),
            fuzz.token_set_ratio(query_normalised, entry_normalised),
        )
        / 100.0
    )
    if base < 1.0 and same_sound(query_tokens, list(entry_tokens)):
        base = min(1.0, base + PHONETIC_BONUS)
    return round(base, 4)


def screen(name: str, entries: list[WatchlistEntry]) -> Outcome:
    query_normalised = normalise(name)
    query_tokens = tokens(name)
    candidates = []
    for entry in entries:
        best_score, best_index = 0.0, 0
        for index, (entry_normalised, entry_tokens) in enumerate(
            zip(entry.normalised_names, entry.name_tokens, strict=True)
        ):
            s = score(query_normalised, query_tokens, entry_normalised, entry_tokens)
            if s > best_score:
                best_score, best_index = s, index
        if best_score >= THRESHOLD * 0.8:
            candidates.append(Candidate(entry, entry.display_name(best_index), best_score))
    candidates.sort(key=lambda c: c.score, reverse=True)
    top = tuple(candidates[:MAX_CANDIDATES])
    return Outcome(name, bool(top) and top[0].score >= THRESHOLD, top)
