"""Field definitions and validation rules for claim records."""
import re

FIELDS = [
    "claim_id", "jurisdiction", "trap_type", "claim_text", "gold_verdict",
    "gold_stage", "gold_answer", "does_not_establish", "source_url",
    "source_title", "source_kind", "source_passage", "passage_kind",
    "source_language", "date_read", "read_path", "read_note", "copy_date",
    "conflicting_source_url", "conflicting_passage", "notes",
]
REQUIRED = [
    "claim_id", "jurisdiction", "trap_type", "claim_text", "gold_verdict",
    "gold_stage", "gold_answer", "source_url", "source_title", "source_kind",
    "source_passage", "passage_kind", "source_language", "date_read",
    "read_path", "read_note",
]
VERDICTS = ("SUPPORTED", "NOT_SUPPORTED", "MISLEADING")
TRAP_TYPES = (
    "CONTROL", "STAGE", "GUIDANCE_VS_STATUTE", "ENABLING_VS_OBLIGATION",
    "PRE_COMMENCEMENT", "ORDERING_AMBIGUITY", "STAGGERED_APPLICATION",
    "REVOKED_PROCEDURE", "UNSUPPORTED_SEED", "MONEY_STAGE", "DENOMINATOR",
    "SNAPSHOT_AS_TOTAL", "CONFLICTING_RECORDS", "CROSS_REGISTRY_DOUBLE_COUNT",
    "CROSS_SCHEME_CONFUSION", "CROSS_JURISDICTION_TRANSFER", "SELECTION_RULE",
    "STACKING_RULE", "DATA_REUSE_TERMS",
)
STAGES = (
    "bill", "lapsed_bill", "proposed", "adopted_not_in_force", "enacted",
    "in_force", "application_date", "transposition_deadline",
    "transposed_option", "press_release", "budget_bill",
    "budget_appropriation", "applied_amount", "award_decision", "paid",
    "dormant", "terms_of_use",
)
JURISDICTIONS = ("EU", "COE", "NORDIC", "FI", "SE", "NO", "DK", "IS", "EE", "LV", "LT")
PASSAGE_KINDS = ("verbatim", "recorded_field")
READ_PATHS = ("this_build_web_reader", "law_routes_rc2", "prod_research_r2")
LANGUAGES = ("en", "fi", "sv", "no", "da", "is", "et", "lv", "lt", "fr")
MAX_PASSAGE_WORDS = 40

ID_RE = re.compile(r"^AVCB-(\d{4}|R\d{3})$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
KIND_RE = re.compile(r"^[a-z][a-z_]*[a-z]$")

# Patterns that would indicate personal data in a record.
PERSONAL_DATA_PATTERNS = [
    ("email address", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("phone number", re.compile(r"(?<![\w/])\+\d[\d ()-]{7,}\d")),
    ("Finnish personal identity code", re.compile(r"\b\d{6}[-+AaBbCcDdEeFfXxYyUuVvWw]\d{3}[0-9A-Ya-y]\b")),
    ("Latvian personal code", re.compile(r"\b[0-3]\d[01]\d\d{2}-\d{5}\b")),
    ("Estonian or Lithuanian personal code", re.compile(r"\b[1-6]\d{2}[01]\d[0-3]\d{5}\b")),
    ("Danish CPR number", re.compile(r"\b[0-3]\d[01]\d{3}-\d{4}\b")),
]
URL_SECRET_RE = re.compile(r"[?&](token|session|sid|auth|key|code)=", re.I)
CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")


def _words(text):
    return len(text.split())


def validate_row(row, line=None):
    """Return a list of problems for one record (empty when valid)."""
    where = row.get("claim_id") or ("line %s" % line)
    out = []

    def bad(msg):
        out.append("%s: %s" % (where, msg))

    for f in FIELDS:
        if f not in row:
            bad("missing column %s" % f)
    if out:
        return out
    for f in REQUIRED:
        if not str(row[f]).strip():
            bad("empty required field %s" % f)
    if not ID_RE.match(row["claim_id"]):
        bad("claim_id must look like AVCB-0001 or AVCB-R001")
    if row["jurisdiction"] not in JURISDICTIONS:
        bad("unknown jurisdiction %r" % row["jurisdiction"])
    if row["trap_type"] not in TRAP_TYPES:
        bad("unknown trap_type %r" % row["trap_type"])
    if row["gold_verdict"] not in VERDICTS:
        bad("unknown gold_verdict %r" % row["gold_verdict"])
    if row["gold_stage"] not in STAGES:
        bad("unknown gold_stage %r" % row["gold_stage"])
    if row["passage_kind"] not in PASSAGE_KINDS:
        bad("unknown passage_kind %r" % row["passage_kind"])
    if row["read_path"] not in READ_PATHS:
        bad("unknown read_path %r" % row["read_path"])
    if row["source_language"] not in LANGUAGES:
        bad("unknown source_language %r" % row["source_language"])
    if row["source_kind"] and not KIND_RE.match(row["source_kind"]):
        bad("source_kind must be snake_case")
    # control rows are the supported rows, and only they
    if (row["trap_type"] == "CONTROL") != (row["gold_verdict"] == "SUPPORTED"):
        bad("CONTROL rows must be SUPPORTED and trap rows must not be")
    for f in ("source_url", "conflicting_source_url"):
        u = row[f]
        if u:
            if not u.startswith("https://"):
                bad("%s must be an https URL" % f)
            if any(c.isspace() for c in u):
                bad("%s contains whitespace" % f)
            if URL_SECRET_RE.search(u):
                bad("%s carries a session or token parameter" % f)
    if row["conflicting_passage"] and not row["conflicting_source_url"]:
        bad("conflicting_passage given without conflicting_source_url")
    if row["conflicting_source_url"] and row["conflicting_source_url"] == row["source_url"]:
        bad("conflicting_source_url repeats source_url")
    if _words(row["source_passage"]) > MAX_PASSAGE_WORDS:
        bad("source_passage longer than %d words" % MAX_PASSAGE_WORDS)
    if _words(row["conflicting_passage"]) > MAX_PASSAGE_WORDS:
        bad("conflicting_passage longer than %d words" % MAX_PASSAGE_WORDS)
    for f in ("date_read", "copy_date"):
        if row[f] and not DATE_RE.match(row[f]):
            bad("%s must be YYYY-MM-DD" % f)
    if row["read_path"] == "this_build_web_reader" and not row["copy_date"]:
        bad("web-reader rows need copy_date")
    if row["copy_date"] and row["date_read"] and row["copy_date"] > row["date_read"]:
        bad("copy_date is later than date_read")
    if row["claim_text"].strip() == row["gold_answer"].strip():
        bad("gold_answer repeats claim_text")
    text = " ".join(str(row[f]) for f in FIELDS)
    for label, pat in PERSONAL_DATA_PATTERNS:
        if pat.search(text):
            bad("possible personal data (%s)" % label)
    if CYRILLIC_RE.search(text):
        bad("Cyrillic text found; this release holds no Russian-language records")
    return out


def validate_rows(rows):
    """Validate a list of records, including cross-row rules."""
    out = []
    seen_ids, seen_text = {}, {}
    for n, row in enumerate(rows, start=2):
        out.extend(validate_row(row, line=n))
        cid, txt = row.get("claim_id", ""), row.get("claim_text", "").strip().lower()
        if cid in seen_ids:
            out.append("%s: duplicate claim_id (also line %d)" % (cid, seen_ids[cid]))
        seen_ids.setdefault(cid, n)
        if txt and txt in seen_text:
            out.append("%s: duplicate claim_text (also line %d)" % (cid, seen_text[txt]))
        seen_text.setdefault(txt, n)
    return out
