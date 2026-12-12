import pytest

import ayurhdi
from ayurhdi.cli import main


def test_find_herb_by_any_name():
    for name in ("Ashwagandha", "withania somnifera", "Indian ginseng"):
        assert ayurhdi.find_herb(name).id == "ashwagandha"
    assert ayurhdi.find_herb("giloy").id == "guduchi"
    assert ayurhdi.find_herb("Mulethi").id == "yashtimadhu"
    assert ayurhdi.find_herb("not a herb") is None


def test_check_direct_drug():
    hits = ayurhdi.check("pippali", "phenytoin")
    assert [h.id for h in hits] == ["pippali-phenytoin"]
    assert hits[0].severity == "major"


def test_check_resolves_drug_to_class():
    hits = ayurhdi.check("ashwagandha", "Levothyroxine")
    assert [h.id for h in hits] == ["ashwagandha-thyroid_hormones"]
    assert hits[0].target_label == "Thyroid hormone replacement"


def test_check_returns_empty_when_nothing_recorded():
    assert ayurhdi.check("tulsi", "phenytoin") == []


def test_unknown_herb_raises():
    with pytest.raises(LookupError):
        ayurhdi.check("unicorn root", "warfarin")


def test_drug_lookup_sorted_by_severity():
    hits = ayurhdi.interactions_for_drug("warfarin")
    severities = [h.severity for h in hits]
    assert severities == sorted(severities, key=ayurhdi.SEVERITIES.index)
    assert {h.herb.id for h in hits} >= {"haridra", "methika", "lashuna", "shunthi", "brahmi"}


def test_sources_have_links():
    for hit in ayurhdi.all_interactions():
        for src in hit.sources:
            assert src.url.startswith("https://")


def test_cli_check(capsys):
    assert main(["check", "garlic", "saquinavir"]) == 0
    out = capsys.readouterr().out
    assert "[MAJOR]" in out and "pubmed.ncbi.nlm.nih.gov/11740713" in out


def test_cli_herb_shows_safety_note(capsys):
    assert main(["herb", "guduchi"]) == 0
    assert "hepatitis" in capsys.readouterr().out


def test_cli_unknown_herb(capsys):
    assert main(["check", "unicorn root", "warfarin"]) == 2
