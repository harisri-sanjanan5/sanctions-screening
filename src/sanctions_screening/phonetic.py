"""American Soundex, used as a weak tie-breaker for names that sound alike but are spelt differently."""

_CODES = {
    **dict.fromkeys("bfpv", "1"),
    **dict.fromkeys("cgjkqsxz", "2"),
    **dict.fromkeys("dt", "3"),
    "l": "4",
    **dict.fromkeys("mn", "5"),
    "r": "6",
}


def soundex(word: str) -> str:
    """Four-character Soundex code, e.g. 'Robert' -> 'R163'. Non a-z characters are ignored."""
    letters = [ch for ch in word.lower() if "a" <= ch <= "z"]
    if not letters:
        return ""
    first = letters[0]
    result = [first.upper()]
    previous = _CODES.get(first, "")
    for ch in letters[1:]:
        code = _CODES.get(ch, "")
        if code and code != previous:
            result.append(code)
        if ch not in "hw":
            previous = code
        if len(result) == 4:
            break
    return "".join(result).ljust(4, "0")


def same_sound(tokens_a: list[str], tokens_b: list[str]) -> bool:
    """True when both token lists have identical Soundex codes in sorted order."""
    if not tokens_a or len(tokens_a) != len(tokens_b):
        return False
    return sorted(soundex(t) for t in tokens_a) == sorted(soundex(t) for t in tokens_b)
