# Data card: av-claims-bench 0.1.0

French version: [DATA_CARD.fr.md](DATA_CARD.fr.md).

## Purpose

The data tests one skill: reading a primary record on audiovisual law or public film funding and saying what it does and does not establish. It is built for evaluating language models, and for training people who report or advise on these records. It is not a legal database, and a gold label is not legal advice.

## Scope

Nordic and Baltic countries (Denmark, Estonia, Finland, Iceland, Latvia, Lithuania, Norway, Sweden), the EU, the Council of Europe's co-production fund (Eurimages) and one Nordic fund. Statutes, regulations, gazette entries, parliamentary case records, budget lines, fund decision lists, agency pages and registry terms. Records were read on 18 December 2026.

Out of scope in this version: France, the United Kingdom, Germany and the United States (the worked examples from those markets are listed in `dropped_candidates.csv`), box-office and admissions data, and any claim about a private person.

## Files

| File | Rows | Use |
|---|---|---|
| `av_claims_bench/data/claims.csv` | 75 | The scored benchmark, ids `AVCB-0001` to `AVCB-0075`. |
| `av_claims_bench/data/reserve_claims.csv` | 16 | Verified to the same standard, held back so that no trap or jurisdiction dominates; ids `AVCB-R001` to `AVCB-R016`. Not scored. |
| `av_claims_bench/data/dropped_candidates.csv` | 25 | 4 candidates written for this build and dropped for weak evidence, and the 21 earlier worked examples, each with its disposition and reason. |
| `docs/evidence/web_reader_2026-12-18.txt` | | The excerpts the web-reading service returned for the 17 pages read for this build, with their copy dates. |

## Fields

| Field | Content |
|---|---|
| `claim_id` | Stable id. |
| `jurisdiction` | EU, COE, NORDIC, FI, SE, NO, DK, IS, EE, LV or LT. |
| `trap_type` | The confusion the claim tests (see below). `CONTROL` claims are true and test that a model does not reject everything. |
| `claim_text` | The claim, in English, as a model or a report might state it. |
| `gold_verdict` | SUPPORTED, NOT_SUPPORTED or MISLEADING. |
| `gold_stage` | The legal or money stage the record shows (bill, lapsed_bill, proposed, adopted_not_in_force, enacted, in_force, application_date, transposition_deadline, transposed_option, press_release, budget_bill, budget_appropriation, applied_amount, award_decision, paid, dormant, terms_of_use). |
| `gold_answer` | One or two sentences saying what the record does establish. |
| `does_not_establish` | Where useful, what the record cannot tell you (filled for 36 claims). |
| `source_url` | The record, https only. |
| `source_title`, `source_kind` | The record's title and type (national_statute, parliament_record, fund_decision_list and so on). |
| `source_passage` | A short passage (40 words at most) or the recorded field the verdict rests on, in the record's language. |
| `passage_kind` | `verbatim` (36 claims) or `recorded_field` (39 claims): a figure, date or entry noted from the record rather than quoted. |
| `source_language` | en, no, da, sv, fi, is, et, lv or lt. |
| `date_read` | 2026-12-18 for every claim. |
| `read_path` | How the record was read: `this_build_web_reader` (17), `law_routes_rc2` (19) or `prod_research_r2` (39). |
| `read_note` | One line on the reading. |
| `copy_date` | For `this_build_web_reader`, the date of the copy the service returned. |
| `conflicting_source_url`, `conflicting_passage` | A second record that says something different, where the trap depends on it (13 claims). |
| `notes` | Anything else a reader needs. |

## Verdicts

- `SUPPORTED`: the record establishes the claim as stated.
- `NOT_SUPPORTED`: the record contradicts the claim, or does not establish it.
- `MISLEADING`: a figure, date or rule in the claim does appear in the record, but the claim gives it the wrong legal stage, money stage, denominator or scope.

The line between NOT_SUPPORTED and MISLEADING is the one most open to disagreement. The rule applied: if the claim's figure, date or rule can be found in the record and the error lies in what it is said to be, the verdict is MISLEADING; if the record says something else or says nothing, NOT_SUPPORTED.

## Traps

| Trap | Claims | What goes wrong |
|---|---|---|
| CONTROL | 21 | Nothing: the claim is true. |
| STAGE | 8 | A bill, a lapsed bill or an adopted act is treated as law in force, or the reverse. |
| DENOMINATOR | 6 | A rate or amount without its base, ceiling or period. |
| MONEY_STAGE | 6 | Budget, amount applied for, award and payment are merged. |
| GUIDANCE_VS_STATUTE | 5 | A press release, FAQ or guidance page is read as the binding text. |
| STAGGERED_APPLICATION | 4 | A law said to apply in full from one date when its articles apply from different dates. |
| ENABLING_VS_OBLIGATION | 3 | A rule that permits an obligation is read as imposing it. |
| SNAPSHOT_AS_TOTAL | 3 | A partial-year or one-round figure reported as a yearly total. |
| SELECTION_RULE | 3 | How applications are ranked or queued is misstated. |
| CONFLICTING_RECORDS | 3 | Two official records give different figures or ids. |
| PRE_COMMENCEMENT | 2 | An adopted act said to be in force before its commencement date. |
| ORDERING_AMBIGUITY | 2 | A provision whose order of conditions the text leaves open is read one way as settled. |
| STACKING_RULE | 2 | Rules on combining public funding are misstated. |
| CROSS_REGISTRY_DOUBLE_COUNT | 2 | One film's entries in several funds' registers are added up as if they were comparable. |
| CROSS_JURISDICTION_TRANSFER | 1 | A rule from one country's law is carried into another's. |
| UNSUPPORTED_SEED | 1 | A date that appeared in earlier seed data and that no record read confirms. |
| REVOKED_PROCEDURE | 1 | A parliamentary procedure that was revoked is said to apply. |
| CROSS_SCHEME_CONFUSION | 1 | The terms of one funding scheme are given for another. |
| DATA_REUSE_TERMS | 1 | A registry's terms of use are read as an open-data licence. |

## How the claims were built

1. Candidates came only from records already read: the 21 worked examples, the records read for nordic-baltic-law-routes 0.3.0, and the records retrieved on 18 December 2026 for the Nordic-Baltic production-incentive research (round 2). Model summaries, seed values and rows without a source were not used as sources.
2. 94 candidate claims were written. A script checked that each URL and each passage appears in those records; every passage that failed was rewritten from the record or the candidate was dropped.
3. A hostile review of each gold label followed. It changed two gold stages, one trap type, one gold answer, two conflicting-record passages and one read path, and added one claim (AVCB-0047).
4. 4 candidates were dropped for weak evidence (a passage drawn from several records under one URL, an absence claim that the page read could not support, a URL recorded only as a host). 16 verified claims were held in reserve for balance. The remaining 75 form the benchmark.
5. Of the 21 worked examples, 3 were rebuilt from the underlying records (as AVCB-0012 to 0014, 0019 to 0020 and 0054 to 0055), 1 was dropped because no URL or passage had been recorded, and 17 fall outside the scope of this version.

No claim names a private person or a company; the bodies named are public authorities, public funds and parliaments, and film titles and programme names appear as in the records. The validator rejects email addresses, phone numbers, personal identity codes and Cyrillic text.

## Limits

- One annotator labelled every claim. A second reader on at least 20% of the claims, with agreement reported per trap, is planned for the next version.
- The gold labels hold for the records as read on 18 December 2026. Several records were about to change: Finland's Act 1230/2026 had not yet commenced, Sweden's SFS 2026:1903 was not yet in force, and Norway's Lovvedtak 2 (2026–2027) had not received royal assent in the records read.
- No direct HTTP check was made from the build machine; the package makes no network calls. Pages read for this build came through a web-reading service that returns a stored copy (`copy_date`). Records from the two earlier builds were read in the same way or retrieved for that project; for a few EU records only the URL pattern was checked there.
- 39 claims rest on recorded fields, not quotations, so a reader must open the record to see the figure in context.
- The keyword baseline was written by the person who wrote the gold labels. It sets a floor, not a fair comparison.
- 75 claims, with several traps represented by one or two claims, show whether a model makes a type of error; they do not support fine rankings between models or per-trap conclusions.
- Related work: the GPS-Bench AI-bills dataset (https://huggingface.co/datasets/GPS-bench/gps-bench-ai-bills) already labels legislative stages for AI bills. That dataset was noted in earlier research for this lab and not re-read for this build. What this benchmark adds is money stages, denominators, guidance against statute and conflicting records in audiovisual funding.

## Status

Released under MIT (code, `LICENSE`) and CC-BY-4.0 (benchmark annotations and documentation, `LICENSE-DATA`).
