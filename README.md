**English** · [Français](README.fr.md)

# av-claims-bench v0.1.0

A small, reproducible benchmark that tests whether a language model can tell what a primary record actually establishes about audiovisual law and public film funding in the Nordic and Baltic countries and at EU and Council of Europe level.

Each of the 75 claims is checked against one primary record (a statute, a gazette entry, a parliamentary record, a budget line, a fund's decision list or an agency's own page) that was read for this build or for the two earlier builds it draws on. The record's URL, the date it was read and the passage or recorded field are given for every claim.

Author: Sergei Bondarev · Kulturell Fredsstrategi Bondarev Nordic Lab (Helsinki, Finland · Business ID 3560780-6 · ORCID https://orcid.org/0009-0001-6912-7216)

License: MIT for code ([LICENSE](LICENSE)) and Creative Commons Attribution 4.0 International (`CC-BY-4.0`) for benchmark claims and documentation ([LICENSE-DATA](LICENSE-DATA)).

French version: [README.fr.md](README.fr.md). Data card: [docs/DATA_CARD.md](docs/DATA_CARD.md).

## What it tests

Models answer questions about film-funding law fluently and often wrongly. The errors are not random. The same few confusions recur, and each one changes what a producer, a broadcaster, a ministry or a journalist would do next:

- a bill, an adopted act and a law in force are treated as the same thing;
- a ministry press release or an agency FAQ is taken for the statute it describes;
- a rule that enables something (a constitutional amendment, a budget line) is read as an obligation;
- a law with staggered application dates is said to apply "in full" from one date;
- a budget, an amount applied for, an award and a payment are merged into one figure;
- a rate is quoted without its denominator or ceiling;
- a year-to-date snapshot is reported as a yearly total;
- the same film is counted once in each fund's register, so the support adds up twice.

The benchmark names eighteen active traps (`trap_type`) and gives each claim a gold verdict, a gold stage and a short gold answer citing the record.

## Verdicts

- `SUPPORTED`: the record establishes the claim as stated. Every `CONTROL` claim is `SUPPORTED`, and only `CONTROL` claims are.
- `NOT_SUPPORTED`: the record contradicts the claim, or does not establish it.
- `MISLEADING`: a figure, date or rule in the claim does appear in the record, but the claim gives it the wrong legal stage, money stage, denominator or scope.

## Contents of v0.1.0

| | |
|---|---|
| Claims | 75 (`av_claims_bench/data/claims.csv`) |
| Verdicts | 36 NOT_SUPPORTED, 21 SUPPORTED, 18 MISLEADING |
| Jurisdictions | NO 12, EU 10, DK 9, FI 8, SE 8, IS 7, EE 6, LV 5, COE 5, LT 4, NORDIC 1 |
| Distinct source URLs | 45 |
| Claims with a second, conflicting record | 13 |
| Verified reserve claims, not scored | 16 (`reserve_claims.csv`) |
| Candidates dropped, with reasons | 25 (`dropped_candidates.csv`) |

Trap counts: CONTROL 21, STAGE 9, DENOMINATOR 6, MONEY_STAGE 6, GUIDANCE_VS_STATUTE 5, STAGGERED_APPLICATION 4, ENABLING_VS_OBLIGATION 3, SNAPSHOT_AS_TOTAL 3, SELECTION_RULE 3, CONFLICTING_RECORDS 3, PRE_COMMENCEMENT 2, ORDERING_AMBIGUITY 2, STACKING_RULE 2, CROSS_REGISTRY_DOUBLE_COUNT 2, CROSS_JURISDICTION_TRANSFER 1, REVOKED_PROCEDURE 1, CROSS_SCHEME_CONFUSION 1, DATA_REUSE_TERMS 1.

The target was 75 claims. 94 candidates were written; 4 were dropped because their evidence was too weak, and 16 verified claims were held back as a reserve so that no single trap or jurisdiction dominates the scored set. None of the 75 was written to fill a quota.

Some examples:

- `AVCB-0001` (EU, STAGGERED_APPLICATION, MISLEADING): "The European Media Freedom Act applies in full from 8 August 2025." Article 29 sets that general date but lists earlier and later dates, Article 20 applying only from 8 May 2027.
- `AVCB-0031` (DK, STAGE, NOT_SUPPORTED): "Bill L 70 (2023–24) became Denmark's cultural contribution law for streaming services." L 70 lapsed without becoming law; the Act (no. 615 of 11 June 2024) came from bill L 159.
- `AVCB-0019` (NO, GUIDANCE_VS_STATUTE, NOT_SUPPORTED): the ministry's release says investment above the obligation can be deducted in "the following year"; § 2-22 of the law (LOV-2025-02-28-2) lets it count in one or both of the two following financial years.
- `AVCB-0040` (SE, ENABLING_VS_OBLIGATION, NOT_SUPPORTED): "SFS 2026:1903 imposes an investment obligation on streaming services in Sweden." SFS 2026:1903 amends chapter 3 § 2 of the Freedom of Expression Act (YGL); it is a constitutional enabling rule, not itself a duty.
- `AVCB-0071` (COE, CROSS_REGISTRY_DOUBLE_COUNT, MISLEADING): a film's Danish Film Institute award and its Eurimages award are added into one total. The sum leaves out the Icelandic Film Centre's awards, mixes support to one partner with support to the whole co-production, and adds decisions, not payments.

## Requirements

Python 3.10 to 3.14. Standard library only: nothing to install.

## Use

Run from the folder that contains `av_claims_bench/`:

```
python3 -m av_claims_bench validate
python3 -m av_claims_bench stats
python3 -m av_claims_bench baseline
python3 -m av_claims_bench export-jsonl --out out/ --mode open --with-prompt
python3 -m av_claims_bench score predictions.jsonl
```

`validate` checks the claims file: required fields, allowed values, https URLs, dates, passage length (40 words at most), the CONTROL rule, duplicate claims, and patterns that would indicate personal data. Every command takes `--data` to point at another CSV with the same columns, and `--json` for machine-readable output.

`export-jsonl` writes `items_open.jsonl` or `items_closed.jsonl` (no gold labels) and `gold.jsonl`. In `open` mode each item carries the record's title, URL and passage, so the model judges the claim against the record. In `closed` mode it gets the claim alone. `--with-prompt` adds the filled prompt from `av_claims_bench/prompts/v1.txt`.

A prediction file is JSONL with one object per claim:

```
{"claim_id": "AVCB-0001", "verdict": "MISLEADING", "stage": "application_date"}
```

`score` reports accuracy, macro-F1, the false-support rate (share of claims that are not `SUPPORTED` but were predicted `SUPPORTED`), stage accuracy, and results by trap and by jurisdiction. A claim with no prediction counts as wrong. Unknown claim ids, duplicates and unknown verdict or stage labels are rejected with exit code 2.

## Baselines

| Baseline | Accuracy | Macro-F1 | False-support rate |
|---|---|---|---|
| always_supported | 28.0% | 0.146 | 100.0% |
| always_not_supported | 48.0% | 0.216 | 0.0% |
| majority | 48.0% | 0.216 | 0.0% |
| keyword | 45.3% | 0.408 | 53.7% |

The keyword baseline is a handful of regular expressions written by the dataset's author, who knew the gold labels. It is a floor to beat, not a blind result.

## Tests

```
python3 -m unittest discover -s tests -t .
```

130 tests: synthetic rows for the schema, scorer, baselines, export and command line; real-record checks on the shipped data (75 rows, sequential ids, each named trap present, evidence excerpts matching the claims that cite them); and hygiene checks (no LICENSE file, standard library only, no local paths).

## Limits

- One annotator. A second reader on at least 20% of claims is planned and has not been done.
- The records were read once, on 18 December 2026. Laws, budgets and fund pages change; a claim's gold label holds for the record as read on that date.
- The package makes no network calls, and no direct HTTP check of the URLs was made from the build machine. The 17 pages read for this build came through a web-reading service that returns a stored copy; `copy_date` gives its date (the oldest is 28 November 2026). The other 58 claims rest on records read for the two earlier builds, as `read_path` and `read_note` say.
- 39 claims rest on a recorded field (a figure or date noted from the record), not a verbatim quotation. `passage_kind` says which.
- 75 claims are enough to show whether a model collapses legal and money stages; they are not enough to rank close models with confidence.

See [docs/DATA_CARD.md](docs/DATA_CARD.md) for sources, fields and the full list of limits.

## Citing

See [CITATION.cff](CITATION.cff).
