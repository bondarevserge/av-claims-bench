import copy

from av_claims_bench.schema import FIELDS

BASE = {
    "claim_id": "AVCB-0001", "jurisdiction": "EU", "trap_type": "STAGE",
    "claim_text": "Example claim about a directive.", "gold_verdict": "NOT_SUPPORTED",
    "gold_stage": "transposition_deadline", "gold_answer": "The date is a deadline, not entry into force.",
    "does_not_establish": "", "source_url": "https://example.org/record",
    "source_title": "Example record", "source_kind": "eu_directive",
    "source_passage": "Member States shall comply by 1 January 2020.", "passage_kind": "verbatim",
    "source_language": "en", "date_read": "2026-12-18", "read_path": "law_routes_rc2",
    "read_note": "Read for a test.", "copy_date": "", "conflicting_source_url": "",
    "conflicting_passage": "", "notes": "",
}
assert set(BASE) == set(FIELDS)


def row(**kw):
    r = copy.deepcopy(BASE)
    r.update(kw)
    return r


def control(**kw):
    kw.setdefault("trap_type", "CONTROL")
    kw.setdefault("gold_verdict", "SUPPORTED")
    return row(**kw)
