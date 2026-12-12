"""Checks that keep the dataset consistent as contributors add records."""

import json
from importlib import resources
from pathlib import Path

import jsonschema
import pytest

SCHEMA = json.loads(
    (Path(__file__).parent.parent / "schema" / "interaction.schema.json").read_text()
)


def load(name):
    return json.loads(resources.files("ayurhdi").joinpath("data", name).read_text(encoding="utf-8"))


HERBS = load("herbs.json")
INTERACTIONS = load("interactions.json")
SOURCES = load("sources.json")
CLASSES = load("drug_classes.json")
HERB_IDS = {h["id"] for h in HERBS}


@pytest.mark.parametrize("record", INTERACTIONS, ids=lambda r: r["id"])
def test_interaction_matches_schema(record):
    jsonschema.validate(record, SCHEMA)


@pytest.mark.parametrize("record", INTERACTIONS, ids=lambda r: r["id"])
def test_interaction_references_resolve(record):
    assert record["herb"] in HERB_IDS
    if record["target"]["type"] == "class":
        assert record["target"]["name"] in CLASSES
    for sid in record["source_ids"]:
        assert sid in SOURCES, f"{sid} missing from sources.json"


@pytest.mark.parametrize("record", INTERACTIONS, ids=lambda r: r["id"])
def test_id_matches_herb_and_target(record):
    assert record["id"] == f"{record['herb']}-{record['target']['name']}"


def test_interaction_ids_unique():
    ids = [r["id"] for r in INTERACTIONS]
    assert len(ids) == len(set(ids))


def test_aliases_do_not_point_to_two_herbs():
    seen = {}
    for herb in HERBS:
        for alias in {herb["id"], *herb["aliases"]}:
            key = alias.lower()
            assert seen.setdefault(key, herb["id"]) == herb["id"], f"alias {alias!r} used twice"


def test_safety_note_sources_exist():
    for herb in HERBS:
        for note in herb["safety_notes"]:
            for sid in note["source_ids"]:
                assert sid in SOURCES


def test_every_source_is_used():
    used = {s for r in INTERACTIONS for s in r["source_ids"]}
    used |= {s for h in HERBS for n in h["safety_notes"] for s in n["source_ids"]}
    assert set(SOURCES) == used, f"unused sources: {set(SOURCES) - used}"


def test_inferred_records_are_not_labelled_as_direct_studies():
    for r in INTERACTIONS:
        if r["basis"] == "inferred_from_herb_effect":
            assert r["evidence_level"] != "human_interaction_study", r["id"]
