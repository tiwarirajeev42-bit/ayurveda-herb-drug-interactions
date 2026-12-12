"""Open, sourced data on interactions between Ayurvedic herbs and modern drugs.

Quick start::

    import ayurhdi

    for hit in ayurhdi.check("ashwagandha", "levothyroxine"):
        print(hit.severity, hit.summary)

This package is a reference for clinicians, researchers and developers.
It is not medical advice and does not replace clinical judgement.
"""

from .core import (
    EVIDENCE_LEVELS,
    SEVERITIES,
    Herb,
    Interaction,
    Source,
    all_herbs,
    all_interactions,
    check,
    drug_classes_for,
    find_herb,
    interactions_for_drug,
    interactions_for_herb,
)

__version__ = "0.1.0"

__all__ = [
    "EVIDENCE_LEVELS",
    "SEVERITIES",
    "Herb",
    "Interaction",
    "Source",
    "all_herbs",
    "all_interactions",
    "check",
    "drug_classes_for",
    "find_herb",
    "interactions_for_drug",
    "interactions_for_herb",
    "__version__",
]
