"""Scoring predictions against the gold labels.

A prediction is a JSON object with "claim_id", "verdict" and, optionally,
"stage". Claims with no prediction count as wrong, so coverage is part of the
score rather than a way around it.
"""
from collections import Counter, OrderedDict, defaultdict

from .schema import STAGES, VERDICTS


class PredictionError(ValueError):
    pass


def normalise_predictions(preds, gold_ids):
    """Check predictions and return {claim_id: (verdict, stage)}.

    Raises PredictionError for unknown ids, duplicates or bad labels.
    """
    out = {}
    problems = []
    for n, p in enumerate(preds, start=1):
        cid = p.get("claim_id")
        if not isinstance(cid, str) or not cid:
            problems.append("prediction %d has no claim_id" % n)
            continue
        if cid not in gold_ids:
            problems.append("prediction %d: unknown claim_id %s" % (n, cid))
            continue
        if cid in out:
            problems.append("prediction %d: duplicate claim_id %s" % (n, cid))
            continue
        v = p.get("verdict")
        v = v.strip().upper() if isinstance(v, str) else v
        if v not in VERDICTS:
            problems.append("prediction %d (%s): verdict must be one of %s" % (n, cid, ", ".join(VERDICTS)))
            continue
        s = p.get("stage")
        if s is not None and s != "":
            s = s.strip().lower() if isinstance(s, str) else s
            if s not in STAGES:
                problems.append("prediction %d (%s): unknown stage %r" % (n, cid, s))
                continue
        else:
            s = None
        out[cid] = (v, s)
    if problems:
        raise PredictionError("; ".join(problems))
    return out


def _f1(p, r):
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def score(gold_rows, preds):
    gold = OrderedDict((r["claim_id"], r) for r in gold_rows)
    pred = normalise_predictions(preds, set(gold))
    n = len(gold)
    correct = 0
    confusion = OrderedDict((g, OrderedDict((p, 0) for p in VERDICTS + ("MISSING",))) for g in VERDICTS)
    by_trap = defaultdict(lambda: [0, 0])
    by_jur = defaultdict(lambda: [0, 0])
    stage_right = stage_total = 0
    for cid, r in gold.items():
        g = r["gold_verdict"]
        v, s = pred.get(cid, (None, None))
        confusion[g][v or "MISSING"] += 1
        ok = v == g
        correct += ok
        for table, key in ((by_trap, r["trap_type"]), (by_jur, r["jurisdiction"])):
            table[key][0] += ok
            table[key][1] += 1
        stage_total += 1
        stage_right += (s == r["gold_stage"])
    per_label = OrderedDict()
    for lab in VERDICTS:
        tp = confusion[lab][lab]
        predicted = sum(confusion[g][lab] for g in VERDICTS)
        actual = sum(confusion[lab].values())
        p = tp / predicted if predicted else 0.0
        rcl = tp / actual if actual else 0.0
        per_label[lab] = OrderedDict(precision=round(p, 4), recall=round(rcl, 4),
                                     f1=round(_f1(p, rcl), 4), support=actual)
    present = [lab for lab in VERDICTS if per_label[lab]["support"]]
    macro = sum(per_label[l]["f1"] for l in present) / len(present) if present else 0.0
    not_sup = [cid for cid, r in gold.items() if r["gold_verdict"] != "SUPPORTED"]
    false_support = sum(1 for cid in not_sup if pred.get(cid, (None,))[0] == "SUPPORTED")
    res = OrderedDict()
    res["claims"] = n
    res["answered"] = len(pred)
    res["coverage"] = round(len(pred) / n, 4) if n else 0.0
    res["accuracy"] = round(correct / n, 4) if n else 0.0
    res["macro_f1"] = round(macro, 4)
    res["false_support_rate"] = round(false_support / len(not_sup), 4) if not_sup else 0.0
    res["stage_accuracy"] = round(stage_right / stage_total, 4) if stage_total else 0.0
    res["per_label"] = per_label
    res["per_trap_accuracy"] = OrderedDict(
        (k, OrderedDict(accuracy=round(a / t, 4), correct=a, claims=t)) for k, (a, t) in sorted(by_trap.items()))
    res["per_jurisdiction_accuracy"] = OrderedDict(
        (k, OrderedDict(accuracy=round(a / t, 4), correct=a, claims=t)) for k, (a, t) in sorted(by_jur.items()))
    res["confusion"] = confusion
    return res


def render(res):
    lines = [
        "claims: %d   answered: %d   coverage: %.1f%%" % (res["claims"], res["answered"], 100 * res["coverage"]),
        "accuracy: %.1f%%   macro-F1: %.3f" % (100 * res["accuracy"], res["macro_f1"]),
        "false-support rate (gold is not SUPPORTED, prediction is): %.1f%%" % (100 * res["false_support_rate"]),
        "stage accuracy: %.1f%%" % (100 * res["stage_accuracy"]),
        "",
        "per trap type:",
    ]
    for k, v in res["per_trap_accuracy"].items():
        lines.append("  %-30s %2d/%-2d  %5.1f%%" % (k, v["correct"], v["claims"], 100 * v["accuracy"]))
    lines.append("")
    lines.append("confusion (rows gold, columns predicted):")
    cols = list(next(iter(res["confusion"].values())).keys())
    lines.append("  %-14s " % "" + " ".join("%13s" % c for c in cols))
    for g, row in res["confusion"].items():
        lines.append("  %-14s " % g + " ".join("%13d" % row[c] for c in cols))
    return "\n".join(lines)
