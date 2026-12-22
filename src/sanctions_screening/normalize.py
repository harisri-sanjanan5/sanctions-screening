"""Name normalisation applied identically to watchlist entries and screened names.

Screening quality depends more on normalisation than on the similarity metric: two spellings
that normalise to the same string always match, whatever the threshold.
"""

import re
import unicodedata

# Letters that Unicode NFKD does not decompose into a base letter plus a combining mark.
_SPECIAL_LETTERS = {
    "ß": "ss",
    "æ": "ae",
    "œ": "oe",
    "þ": "th",
}

# Titles and honorifics carry no identifying information.
HONORIFICS = frozenset({"mr", "mrs", "ms", "miss", "dr", "prof", "sir", "sheikh", "haji", "gen", "col"})

_NON_WORD = re.compile(r"[^\w\s]")
_WHITESPACE = re.compile(r"\s+")


def fold(text: str) -> str:
    """Case-fold and strip diacritics: 'José' -> 'jose', 'Straße' -> 'strasse'."""
    folded = text.casefold()
    folded = "".join(_SPECIAL_LETTERS.get(ch, ch) for ch in folded)
    decomposed = unicodedata.normalize("NFKD", folded)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def tokens(name: str) -> list[str]:
    """Folded name tokens with punctuation and honorifics removed."""
    cleaned = _NON_WORD.sub(" ", fold(name))
    return [t for t in _WHITESPACE.split(cleaned.strip()) if t and t not in HONORIFICS]


def normalise(name: str) -> str:
    """Canonical form: folded tokens in sorted order, so word order does not matter."""
    return " ".join(sorted(tokens(name)))
