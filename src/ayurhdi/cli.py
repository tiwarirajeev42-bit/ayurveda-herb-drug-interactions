"""Command line: `ayurhdi check <herb> <drug>`, `ayurhdi herb <herb>`, `ayurhdi drug <drug>`."""

from __future__ import annotations

import argparse
import sys
import textwrap

from . import check, find_herb, interactions_for_drug, interactions_for_herb

DISCLAIMER = (
    "Reference only, not medical advice. No result does not mean a combination is safe."
)


def _print_hit(hit) -> None:
    print(f"\n[{hit.severity.upper()}] {hit.herb.sanskrit} + {hit.target_label}")
    for line in textwrap.wrap(hit.summary, 78):
        print(f"  {line}")
    print(f"  Evidence: {hit.evidence_level.replace('_', ' ')}"
          + (" (inferred from the herb's own effect)" if hit.basis != "direct" else ""))
    print(f"  Advice:   {hit.management}")
    for src in hit.sources:
        print(f"  Source:   {src.url}  ({src.study_type}, {src.year})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ayurhdi", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check", help="check one herb against one drug")
    c.add_argument("herb")
    c.add_argument("drug")
    h = sub.add_parser("herb", help="list everything recorded for a herb")
    h.add_argument("herb")
    d = sub.add_parser("drug", help="list herbs recorded for a drug")
    d.add_argument("drug")
    args = parser.parse_args(argv)

    try:
        if args.command == "check":
            hits = check(args.herb, args.drug)
        elif args.command == "herb":
            hits = interactions_for_herb(args.herb)
            herb = find_herb(args.herb)
            for note in herb.safety_notes:
                print(f"\nSafety note for {herb.sanskrit}: {note['note']}")
        else:
            hits = interactions_for_drug(args.drug)
    except LookupError as err:
        print(f"{err}. Try the Sanskrit, Hindi, English or botanical name.", file=sys.stderr)
        return 2

    if not hits:
        print("No interaction recorded in this dataset.")
    for hit in hits:
        _print_hit(hit)
    print(f"\n{DISCLAIMER}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
