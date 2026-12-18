import unittest

from av_claims_bench.score import PredictionError, normalise_predictions, score
from tests.helpers import control, row

GOLD = [
    row(claim_id="AVCB-0001", claim_text="a", gold_verdict="NOT_SUPPORTED", trap_type="STAGE", gold_stage="bill"),
    row(claim_id="AVCB-0002", claim_text="b", gold_verdict="MISLEADING", trap_type="DENOMINATOR", gold_stage="in_force"),
    control(claim_id="AVCB-0003", claim_text="c", gold_stage="in_force"),
    row(claim_id="AVCB-0004", claim_text="d", gold_verdict="NOT_SUPPORTED", trap_type="STAGE", gold_stage="enacted",
        jurisdiction="FI"),
]


def preds(*verdicts, stages=None):
    out = []
    for i, v in enumerate(verdicts, start=1):
        if v is None:
            continue
        p = {"claim_id": "AVCB-%04d" % i, "verdict": v}
        if stages:
            p["stage"] = stages[i - 1]
        out.append(p)
    return out


class Perfect(unittest.TestCase):
    def setUp(self):
        self.r = score(GOLD, preds("NOT_SUPPORTED", "MISLEADING", "SUPPORTED", "NOT_SUPPORTED",
                                   stages=["bill", "in_force", "in_force", "enacted"]))

    def test_accuracy(self):
        self.assertEqual(self.r["accuracy"], 1.0)

    def test_macro_f1(self):
        self.assertEqual(self.r["macro_f1"], 1.0)

    def test_false_support(self):
        self.assertEqual(self.r["false_support_rate"], 0.0)

    def test_stage(self):
        self.assertEqual(self.r["stage_accuracy"], 1.0)

    def test_coverage(self):
        self.assertEqual(self.r["coverage"], 1.0)


class Mixed(unittest.TestCase):
    def test_all_supported(self):
        r = score(GOLD, preds("SUPPORTED", "SUPPORTED", "SUPPORTED", "SUPPORTED"))
        self.assertEqual(r["accuracy"], 0.25)
        self.assertEqual(r["false_support_rate"], 1.0)
        # SUPPORTED: p=1/4, r=1 -> f1=0.4; others 0 -> macro 0.4/3
        self.assertAlmostEqual(r["macro_f1"], round(0.4 / 3, 4))

    def test_missing_counts_wrong(self):
        r = score(GOLD, preds("NOT_SUPPORTED", None, None, None))
        self.assertEqual(r["answered"], 1)
        self.assertEqual(r["accuracy"], 0.25)
        self.assertEqual(r["coverage"], 0.25)
        self.assertEqual(r["confusion"]["NOT_SUPPORTED"]["MISSING"], 1)

    def test_empty_predictions(self):
        r = score(GOLD, [])
        self.assertEqual(r["accuracy"], 0.0)
        self.assertEqual(r["false_support_rate"], 0.0)

    def test_per_trap(self):
        r = score(GOLD, preds("NOT_SUPPORTED", "SUPPORTED", "SUPPORTED", "MISLEADING"))
        self.assertEqual(r["per_trap_accuracy"]["STAGE"]["correct"], 1)
        self.assertEqual(r["per_trap_accuracy"]["STAGE"]["claims"], 2)
        self.assertEqual(r["per_trap_accuracy"]["DENOMINATOR"]["accuracy"], 0.0)

    def test_per_jurisdiction(self):
        r = score(GOLD, preds("NOT_SUPPORTED", "MISLEADING", "SUPPORTED", "SUPPORTED"))
        self.assertEqual(r["per_jurisdiction_accuracy"]["FI"]["accuracy"], 0.0)
        self.assertEqual(r["per_jurisdiction_accuracy"]["EU"]["accuracy"], 1.0)

    def test_case_insensitive_verdict(self):
        r = score(GOLD, [{"claim_id": "AVCB-0001", "verdict": " not_supported "}])
        self.assertEqual(r["confusion"]["NOT_SUPPORTED"]["NOT_SUPPORTED"], 1)

    def test_stage_optional(self):
        r = score(GOLD, preds("NOT_SUPPORTED", "MISLEADING", "SUPPORTED", "NOT_SUPPORTED"))
        self.assertEqual(r["stage_accuracy"], 0.0)
        self.assertEqual(r["accuracy"], 1.0)

    def test_per_label_support(self):
        r = score(GOLD, [])
        self.assertEqual(r["per_label"]["NOT_SUPPORTED"]["support"], 2)
        self.assertEqual(r["per_label"]["MISLEADING"]["support"], 1)

    def test_confusion_totals(self):
        r = score(GOLD, preds("MISLEADING", "MISLEADING", "NOT_SUPPORTED", None))
        total = sum(sum(v.values()) for v in r["confusion"].values())
        self.assertEqual(total, 4)


class BadInput(unittest.TestCase):
    ids = {"AVCB-0001", "AVCB-0002"}

    def test_unknown_id(self):
        with self.assertRaises(PredictionError):
            normalise_predictions([{"claim_id": "AVCB-9999", "verdict": "SUPPORTED"}], self.ids)

    def test_duplicate(self):
        p = {"claim_id": "AVCB-0001", "verdict": "SUPPORTED"}
        with self.assertRaises(PredictionError):
            normalise_predictions([p, p], self.ids)

    def test_bad_verdict(self):
        with self.assertRaises(PredictionError):
            normalise_predictions([{"claim_id": "AVCB-0001", "verdict": "TRUE"}], self.ids)

    def test_non_string_verdict(self):
        with self.assertRaises(PredictionError):
            normalise_predictions([{"claim_id": "AVCB-0001", "verdict": 1}], self.ids)

    def test_missing_id(self):
        with self.assertRaises(PredictionError):
            normalise_predictions([{"verdict": "SUPPORTED"}], self.ids)

    def test_bad_stage(self):
        with self.assertRaises(PredictionError):
            normalise_predictions([{"claim_id": "AVCB-0001", "verdict": "SUPPORTED", "stage": "nope"}], self.ids)

    def test_empty_stage_allowed(self):
        out = normalise_predictions([{"claim_id": "AVCB-0001", "verdict": "SUPPORTED", "stage": ""}], self.ids)
        self.assertEqual(out["AVCB-0001"], ("SUPPORTED", None))


if __name__ == "__main__":
    unittest.main()
