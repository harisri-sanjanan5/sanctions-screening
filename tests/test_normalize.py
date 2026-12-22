import pytest

from sanctions_screening.normalize import fold, normalise, tokens


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("José", "jose"),
        ("Ånund", "anund"),
        ("Straße", "strasse"),
        ("ÆSIR", "aesir"),
        ("Zdravković", "zdravkovic"),
        ("Brzezińska", "brzezinska"),
    ],
)
def test_fold_strips_case_and_diacritics(raw, expected):
    assert fold(raw) == expected


def test_tokens_drop_punctuation_and_honorifics():
    assert tokens("Dr. Ilse VARNHAGEN-Moritz") == ["ilse", "varnhagen", "moritz"]


def test_normalise_is_order_independent():
    assert normalise("KESTRIN, Borislav") == normalise("Borislav Kestrin") == "borislav kestrin"


def test_normalise_collapses_whitespace():
    assert normalise("  Oryx   Meridian\tMaritime ") == "maritime meridian oryx"


def test_empty_name_normalises_to_empty():
    assert normalise("  ,. ") == ""
