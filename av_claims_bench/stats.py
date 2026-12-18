"""Counts over a claim file."""
from collections import Counter, OrderedDict

KEYS = ("gold_verdict", "trap_type", "jurisdiction", "gold_stage", "read_path",
        "passage_kind", "source_language", "source_kind")


def stats(rows):
    out = OrderedDict()
    out["claims"] = len(rows)
    for k in KEYS:
        c = Counter(r[k] for r in rows)
        out[k] = OrderedDict(sorted(c.items(), key=lambda t: (-t[1], t[0])))
    out["with_conflicting_record"] = sum(1 for r in rows if r.get("conflicting_source_url"))
    out["distinct_source_urls"] = len({r["source_url"] for r in rows})
    out["trap_claims"] = sum(1 for r in rows if r["trap_type"] != "CONTROL")
    return out


def render(st):
    lines = ["claims: %d" % st["claims"],
             "trap claims: %d" % st["trap_claims"],
             "claims with a conflicting record: %d" % st["with_conflicting_record"],
             "distinct source URLs: %d" % st["distinct_source_urls"]]
    for k in KEYS:
        lines.append("")
        lines.append("%s:" % k)
        for name, n in st[k].items():
            lines.append("  %-30s %3d" % (name, n))
    return "\n".join(lines)
