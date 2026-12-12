"""Loading and querying the herb-drug interaction dataset."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from functools import lru_cache
from importlib import resources

# Ordered from strongest to weakest evidence.
EVIDENCE_LEVELS = (
    "human_interaction_study",  # herb and drug given together in people
    "case_report",              # reported in individual patients
    "human_effect_study",       # herb's own effect shown in people; interaction inferred
    "animal",
    "in_vitro",
)

# Ordered from most to least serious. "unclear" means not enough evidence to grade.
SEVERITIES = ("major", "moderate", "minor", "unclear")


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    journal: str
    year: int
    study_type: str
    first_author: str | None = None
    doi: str | None = None

    @property
    def pmid(self) -> str | None:
        return self.id.split(":", 1)[1] if self.id.startswith("pmid:") else None

    @property
    def url(self) -> str:
        if self.pmid:
            return f"https://pubmed.ncbi.nlm.nih.gov/{self.pmid}/"
        return f"https://doi.org/{self.doi}" if self.doi else ""


@dataclass(frozen=True)
class Herb:
    id: str
    sanskrit: str
    english: str
    botanical: str
    part_used: str
    aliases: tuple[str, ...]
    safety_notes: tuple[dict, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class Interaction:
    id: str
    herb: Herb
    target_type: str          # "drug" or "class"
    target_name: str
    effect: str
    summary: str
    mechanism: str
    evidence_level: str
    basis: str                # "direct" or "inferred_from_herb_effect"
    severity: str
    management: str
    sources: tuple[Source, ...]
    clinical_review: str

    @property
    def target_label(self) -> str:
        if self.target_type == "class":
            return _data()["classes"][self.target_name]["label"]
        return self.target_name


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _load(name: str):
    path = resources.files("ayurhdi").joinpath("data", name)
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _data() -> dict:
    sources = {
        sid: Source(id=sid, **fields) for sid, fields in _load("sources.json").items()
    }
    herbs = {}
    alias_index = {}
    for raw in _load("herbs.json"):
        herb = Herb(
            id=raw["id"],
            sanskrit=raw["sanskrit"],
            english=raw["english"],
            botanical=raw["botanical"],
            part_used=raw["part_used"],
            aliases=tuple(raw["aliases"]),
            safety_notes=tuple(raw.get("safety_notes", [])),
        )
        herbs[herb.id] = herb
        for name in (herb.id, *herb.aliases):
            alias_index[_norm(name)] = herb.id
    classes = _load("drug_classes.json")
    interactions = []
    for raw in _load("interactions.json"):
        interactions.append(
            Interaction(
                id=raw["id"],
                herb=herbs[raw["herb"]],
                target_type=raw["target"]["type"],
                target_name=raw["target"]["name"],
                effect=raw["effect"],
                summary=raw["summary"],
                mechanism=raw["mechanism"],
                evidence_level=raw["evidence_level"],
                basis=raw["basis"],
                severity=raw["severity"],
                management=raw["management"],
                sources=tuple(sources[s] for s in raw["source_ids"]),
                clinical_review=raw["clinical_review"],
            )
        )
    return {
        "herbs": herbs,
        "aliases": alias_index,
        "classes": classes,
        "interactions": interactions,
        "sources": sources,
    }


def _sort_key(hit: Interaction):
    return (SEVERITIES.index(hit.severity), EVIDENCE_LEVELS.index(hit.evidence_level))


def all_herbs() -> list[Herb]:
    """Every herb in the dataset."""
    return list(_data()["herbs"].values())


def all_interactions() -> list[Interaction]:
    """Every interaction record, most serious first."""
    return sorted(_data()["interactions"], key=_sort_key)


def find_herb(name: str) -> Herb | None:
    """Find a herb by Sanskrit, Hindi, English or botanical name."""
    herb_id = _data()["aliases"].get(_norm(name))
    return _data()["herbs"][herb_id] if herb_id else None


def drug_classes_for(drug: str) -> list[str]:
    """Drug classes in the dataset that list this drug as a member."""
    wanted = _norm(drug)
    return [
        cid for cid, info in _data()["classes"].items()
        if wanted in (_norm(m) for m in info["members"])
    ]


def _matches_drug(hit: Interaction, drug: str, classes: list[str]) -> bool:
    if hit.target_type == "drug":
        return _norm(hit.target_name) == _norm(drug)
    return hit.target_name in classes or _norm(hit.target_name) == _norm(drug)


def interactions_for_herb(herb: str) -> list[Interaction]:
    """All interactions recorded for one herb."""
    found = find_herb(herb)
    if found is None:
        raise LookupError(f"Unknown herb: {herb!r}")
    return sorted((h for h in _data()["interactions"] if h.herb.id == found.id), key=_sort_key)


def interactions_for_drug(drug: str) -> list[Interaction]:
    """All herbs recorded as interacting with a drug or drug class."""
    classes = drug_classes_for(drug)
    return sorted(
        (h for h in _data()["interactions"] if _matches_drug(h, drug, classes)),
        key=_sort_key,
    )


def check(herb: str, drug: str) -> list[Interaction]:
    """Interactions between one herb and one drug (or drug class id).

    An empty list means nothing is recorded in this dataset. It does not
    mean the combination is safe.
    """
    found = find_herb(herb)
    if found is None:
        raise LookupError(f"Unknown herb: {herb!r}")
    classes = drug_classes_for(drug)
    return sorted(
        (h for h in _data()["interactions"]
         if h.herb.id == found.id and _matches_drug(h, drug, classes)),
        key=_sort_key,
    )
