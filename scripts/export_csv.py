"""Write flat CSV copies of the dataset to data/ for spreadsheet users.

Run from the repository root:  python scripts/export_csv.py
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "ayurhdi" / "data"
OUT = ROOT / "data"


def load(name):
    return json.loads((SRC / name).read_text(encoding="utf-8"))


def main():
    OUT.mkdir(exist_ok=True)
    herbs = {h["id"]: h for h in load("herbs.json")}
    sources = load("sources.json")
    classes = load("drug_classes.json")

    with open(OUT / "interactions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "herb_sanskrit", "herb_english", "botanical", "target_type", "target",
                    "example_drugs", "effect", "severity", "evidence_level", "basis", "summary",
                    "mechanism", "management", "pmids", "dois", "clinical_review"])
        for r in load("interactions.json"):
            h = herbs[r["herb"]]
            t = r["target"]
            examples = ", ".join(classes[t["name"]]["members"]) if t["type"] == "class" else t["name"]
            label = classes[t["name"]]["label"] if t["type"] == "class" else t["name"]
            pmids = [s.split(":", 1)[1] for s in r["source_ids"] if s.startswith("pmid:")]
            dois = [sources[s]["doi"] for s in r["source_ids"] if sources[s].get("doi")]
            w.writerow([r["id"], h["sanskrit"], h["english"], h["botanical"], t["type"], label,
                        examples, r["effect"], r["severity"], r["evidence_level"], r["basis"],
                        r["summary"], r["mechanism"], r["management"], "; ".join(pmids),
                        "; ".join(dois), r["clinical_review"]])

    with open(OUT / "herbs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "sanskrit", "english", "botanical", "part_used", "aliases", "safety_notes"])
        for h in herbs.values():
            notes = " | ".join(n["note"] for n in h["safety_notes"])
            w.writerow([h["id"], h["sanskrit"], h["english"], h["botanical"], h["part_used"],
                        "; ".join(h["aliases"]), notes])

    with open(OUT / "sources.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "first_author", "year", "title", "journal", "study_type", "doi"])
        for sid, s in sources.items():
            w.writerow([sid, s["first_author"] or "", s["year"], s["title"], s["journal"],
                        s["study_type"], s["doi"] or ""])
    print(f"Wrote CSV files to {OUT}")


if __name__ == "__main__":
    main()
