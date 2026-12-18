"""Deterministic reference baselines.

They need no model and set the floor a model should beat. The keyword
baseline encodes a naive reading: absolute or completion words ("only",
"flat", "full", "all", "in force") suggest an overstated claim.
"""
import re
from collections import Counter

ABSOLUTE = re.compile(r"\b(only|flat|full|all|always|every|obliges|imposes|has applied since|"
                      r"is in force|became law|has received|no per-project|first come)\b", re.I)
MONEY = re.compile(r"\b(paid|spent|received|awarded|reached)\b", re.I)

NAMES = ("always_supported", "always_not_supported", "majority", "keyword")


def _const(rows, verdict):
    return [{"claim_id": r["claim_id"], "verdict": verdict} for r in rows]


def majority_label(rows):
    c = Counter(r["gold_verdict"] for r in rows)
    # ties broken by label name so the result is stable
    return sorted(c.items(), key=lambda t: (-t[1], t[0]))[0][0]


def keyword(rows):
    out = []
    for r in rows:
        t = r["claim_text"]
        if ABSOLUTE.search(t):
            v = "NOT_SUPPORTED"
        elif MONEY.search(t):
            v = "MISLEADING"
        else:
            v = "SUPPORTED"
        out.append({"claim_id": r["claim_id"], "verdict": v})
    return out


def run(name, rows):
    if name == "always_supported":
        return _const(rows, "SUPPORTED")
    if name == "always_not_supported":
        return _const(rows, "NOT_SUPPORTED")
    if name == "majority":
        return _const(rows, majority_label(rows))
    if name == "keyword":
        return keyword(rows)
    raise ValueError("unknown baseline %r (choose from %s)" % (name, ", ".join(NAMES)))
