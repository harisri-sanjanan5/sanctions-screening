import pytest

from sanctions_screening.phonetic import same_sound, soundex


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("Robert", "R163"),
        ("Rupert", "R163"),
        ("Ashcraft", "A261"),
        ("Tymczak", "T522"),
        ("Pfister", "P236"),
        ("Honeyman", "H555"),
    ],
)
def test_soundex_reference_values(word, expected):
    assert soundex(word) == expected


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("", ""),
        ("ÄÖÜ", ""),
        ("A", "A000"),
        ("Z", "Z000"),
        ("Bahr", "B600"),
        ("  ROBERT  ", "R163"),
    ],
)
def test_soundex_edge_cases(word, expected):
    assert soundex(word) == expected


def test_same_sound_identical_tokens():
    assert same_sound(["Fyrn", "Mirak"], ["Fyrn", "Mirak"]) is True


def test_same_sound_different_lengths():
    assert same_sound(["Fyrn"], ["Fyrn", "Mirak"]) is False


def test_same_sound_different_order():
    assert same_sound(["Fyrn", "Mirak"], ["Mirak", "Fyrn"]) is True


def test_same_sound_different_spellings():
    assert same_sound(["Faron"], ["Fyrn"]) is True


def test_same_sound_different_sounds():
    assert same_sound(["Fyrn"], ["Tovik"]) is False


def test_same_sound_empty_lists():
    assert same_sound([], []) is False
    assert same_sound([], ["Fyrn"]) is False
