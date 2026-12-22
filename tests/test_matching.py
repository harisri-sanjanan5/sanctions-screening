import pytest

from sanctions_screening.matching import THRESHOLD, screen


@pytest.mark.parametrize(
    "name",
    [
        "Borislav Kestrin",
        "KESTRIN, Borislav",
        "Borislav Kestrinn",
        "Oryx Meridian Maritme Holdings",
        "Jose Ilarramendi Vega",
        "Mirela Zdravkovic Tanasic",
    ],
)
def test_variants_of_listed_names_are_potential_matches(entries, name):
    outcome = screen(name, entries)
    assert outcome.potential_match
    assert outcome.best.score >= THRESHOLD


def test_alias_match_reports_primary_entry(entries):
    outcome = screen("Boris Kestrin", entries)
    assert outcome.potential_match
    assert outcome.best.entry.name == "Borislav Kestrin"
    assert outcome.best.matched_name == "Boris Kestrin"
    assert outcome.best.is_alias


def test_vessel_alias_with_prefix(entries):
    outcome = screen("MV Grey Petrel", entries)
    assert outcome.potential_match
    assert outcome.best.entry.entity_type == "vessel"


@pytest.mark.parametrize(
    "name",
    ["Lindqvist Irrigation Services", "Brightwater Orchard Supply Co", "Kestrel Ridge Freight LLC", "Maria Garcia"],
)
def test_ordinary_customers_are_clear(entries, name):
    assert not screen(name, entries).potential_match


def test_candidates_are_sorted_and_capped(entries):
    outcome = screen("Ostrova", entries)
    scores = [c.score for c in outcome.candidates]
    assert scores == sorted(scores, reverse=True)
    assert len(scores) <= 5


def test_exact_match_scores_one(entries):
    assert screen("Tavros Petrochem Trading FZE", entries).best.score == 1.0
