# Ayurvedic Herb–Drug Interactions

An open dataset and Python library of interactions between commonly used Ayurvedic herbs and modern drugs, with every record linked to its published source on PubMed.

Maintained by **Dr. Rajeev Shankar Tiwari, BAMS** (SDM College of Ayurveda & Hospital, Hassan).

> **Not medical advice.** This is a reference for clinicians, pharmacists, researchers and software developers. It does not replace clinical judgement. If nothing is recorded for a combination, that only means no evidence was found for this dataset, not that the combination is safe.

## Why this exists

Many patients in India take Ayurvedic herbs alongside prescription drugs, often without telling either doctor. Interaction information for Ayurvedic herbs is scattered across journals, and the open tools that exist mostly cover Western supplements. This project collects the published evidence in one place, in a form that both people and software can use, and is honest about how strong each piece of evidence is.

## What's in version 0.1

- **18 herbs**, searchable by Sanskrit, Hindi, English or botanical name (for example *Yashtimadhu*, *Mulethi*, *licorice*, *Glycyrrhiza glabra*)
- **32 interaction records** across drugs such as phenytoin, warfarin, levothyroxine, tacrolimus, prednisolone and diabetes medicines
- **Safety notes** for herbs with published liver-injury or toxicity reports (Ashwagandha, Guduchi, Yashtimadhu)
- **37 PubMed sources**, each with PMID and DOI where available

Herbs covered: Ashwagandha, Haridra, Guduchi, Guggulu, Yashtimadhu, Pippali/Maricha, Lashuna, Shunthi, Meshashringi (Gudmar), Karavellaka, Methika, Amalaki, Brahmi, Arjuna, Shankhapushpi, Triphala, Nimba, Tulasi.

## How evidence is graded

Every record says how we know, from strongest to weakest:

| `evidence_level` | Meaning |
|---|---|
| `human_interaction_study` | Herb and drug were given together to people and measured |
| `case_report` | Reported in individual patients |
| `human_effect_study` | The herb's own effect (for example lowering blood sugar) is shown in people; the interaction is inferred |
| `animal` | Animal studies only |
| `in_vitro` | Laboratory studies only |

`basis` is `direct` when a study looked at the combination, or `inferred_from_herb_effect` when the risk follows from what the herb does on its own.

`severity` is `major`, `moderate`, `minor`, or `unclear` (not enough evidence to grade). Records where a study found **no** significant interaction are kept too (`effect: no_significant_effect`), because that is useful to know.

Each record also has `clinical_review`. In version 0.1 all records are `pending` until clinically reviewed.

## Using the data

**Spreadsheet users:** open the CSV files in [`data/`](data/).

**Developers:** the JSON files are in [`src/ayurhdi/data/`](src/ayurhdi/data/), described by [`schema/interaction.schema.json`](schema/interaction.schema.json).

**Python:**

```bash
pip install git+https://github.com/tiwarirajeev42-bit/ayurveda-herb-drug-interactions
```

```python
import ayurhdi

for hit in ayurhdi.check("ashwagandha", "levothyroxine"):
    print(hit.severity, hit.summary)
    for source in hit.sources:
        print("  ", source.url)

ayurhdi.interactions_for_drug("warfarin")   # every herb recorded for warfarin
ayurhdi.interactions_for_herb("giloy")      # everything recorded for Guduchi
```

Drug names are matched to drug classes, so `check("gudmar", "metformin")` finds the record for blood-sugar-lowering drugs.

**Command line:**

```bash
ayurhdi check pippali phenytoin
ayurhdi herb guduchi
ayurhdi drug warfarin
```

## Contributing

Corrections and new records are welcome, especially from clinicians, pharmacologists and researchers. Every new record needs a published source. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citing

If you use this dataset in research, please cite it using [CITATION.cff](CITATION.cff) and cite the original studies for any specific interaction.

## Licence

- Code: [MIT](LICENSE)
- Data (everything in `src/ayurhdi/data/` and `data/`): [CC BY 4.0](LICENSE-DATA)

Summaries are written in our own words. Source metadata comes from PubMed (National Library of Medicine).
