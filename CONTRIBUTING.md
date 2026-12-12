# Contributing

Thank you for helping. Accuracy matters more than size here: one well-sourced record is worth more than ten guesses.

## Ways to help

- **Report an error:** open an issue with the record `id` and what is wrong, plus a source if you have one.
- **Add an interaction:** open a pull request that adds a record to `src/ayurhdi/data/interactions.json` and any new paper to `src/ayurhdi/data/sources.json`.
- **Add a herb:** add it to `src/ayurhdi/data/herbs.json` with its Sanskrit, Hindi, English and botanical names.
- **Clinical review:** if you are a qualified clinician or pharmacologist, review `pending` records and comment on severity and advice.

## Rules for records

1. **Every record needs a published source**, ideally on PubMed. Blogs, product labels and "traditionally known" are not enough.
2. **Write the summary in your own words.** Do not copy sentences from the paper.
3. **Be honest about evidence.** If you are inferring a risk from what the herb does by itself, set `basis` to `inferred_from_herb_effect`, not `direct`.
4. **Keep negative results.** If a good study found no interaction, record it with `effect: no_significant_effect`.
5. **New records start as `clinical_review: pending`.**
6. The record `id` is `<herb id>-<drug or class name>`.

## Before you open a pull request

```bash
pip install -e ".[test]"
pytest
```

The tests check the schema, that every source exists, and that ids are unique. You don't need to edit the CSV files in `data/`; they are regenerated automatically when changes reach `main`.

## Code of conduct

Be respectful and assume good intent. Criticise records, not people.
