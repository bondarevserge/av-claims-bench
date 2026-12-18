import json
import os
import tempfile
import unittest

from av_claims_bench import baseline as bl
from av_claims_bench import export as ex
from av_claims_bench.io import load_claims, load_prompt, read_jsonl, write_jsonl
from av_claims_bench.score import score
from tests.helpers import control, row

CLAIMS = load_claims()


class Baselines(unittest.TestCase):
    def test_names(self):
        self.assertEqual(bl.NAMES, ("always_supported", "always_not_supported", "majority", "keyword"))

    def test_each_covers_all(self):
        for n in bl.NAMES:
            self.assertEqual(len(bl.run(n, CLAIMS)), len(CLAIMS))

    def test_deterministic(self):
        for n in bl.NAMES:
            self.assertEqual(bl.run(n, CLAIMS), bl.run(n, CLAIMS))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            bl.run("oracle", CLAIMS)

    def test_majority_tie_stable(self):
        rows = [row(claim_id="AVCB-0001", claim_text="a"), control(claim_id="AVCB-0002", claim_text="b")]
        self.assertEqual(bl.majority_label(rows), "NOT_SUPPORTED")

    def test_always_supported_false_support_is_total(self):
        r = score(CLAIMS, bl.run("always_supported", CLAIMS))
        self.assertEqual(r["false_support_rate"], 1.0)

    def test_no_baseline_reaches_half_macro_f1(self):
        for n in bl.NAMES:
            self.assertLess(score(CLAIMS, bl.run(n, CLAIMS))["macro_f1"], 0.5, n)

    def test_keyword_rules(self):
        rows = [row(claim_id="AVCB-0001", claim_text="It is a flat 2% rate."),
                row(claim_id="AVCB-0002", claim_text="The agency paid EUR 1 million."),
                row(claim_id="AVCB-0003", claim_text="The act enters into force in 2027.")]
        self.assertEqual([p["verdict"] for p in bl.keyword(rows)], ["NOT_SUPPORTED", "MISLEADING", "SUPPORTED"])


class Export(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_open_items_have_passage_no_gold(self):
        items, gold = ex.export(CLAIMS, self.tmp.name, mode="open")
        objs = read_jsonl(items)
        self.assertEqual(len(objs), 75)
        for o in objs:
            self.assertIn("source_passage", o)
            for k in ("gold_verdict", "verdict", "gold_answer", "trap_type", "gold_stage"):
                self.assertNotIn(k, o)

    def test_closed_items_have_no_source(self):
        items, _ = ex.export(CLAIMS, self.tmp.name, mode="closed")
        for o in read_jsonl(items):
            self.assertNotIn("source_passage", o)
            self.assertNotIn("source_url", o)

    def test_gold_scores_perfectly(self):
        _, gold = ex.export(CLAIMS, self.tmp.name)
        r = score(CLAIMS, read_jsonl(gold))
        self.assertEqual((r["accuracy"], r["stage_accuracy"]), (1.0, 1.0))

    def test_with_prompt(self):
        items, _ = ex.export(CLAIMS[:3], self.tmp.name, with_prompt=True)
        for o in read_jsonl(items):
            self.assertIn(o["claim_id"], o["prompt"])
            self.assertIn("NOT_SUPPORTED", o["prompt"])
            self.assertNotIn("{", o["prompt"].split("Reply with")[0])

    def test_closed_prompt_says_no_record(self):
        o = ex.item(CLAIMS[0], "closed", load_prompt())
        self.assertIn("No record is given", o["prompt"])

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            ex.export(CLAIMS, self.tmp.name, mode="half")

    def test_jsonl_round_trip_unicode(self):
        p = os.path.join(self.tmp.name, "x.jsonl")
        write_jsonl(p, [{"claim_id": "AVCB-0001", "t": "Kópavogur ĮV-892 § 2-22"}])
        self.assertEqual(read_jsonl(p)[0]["t"], "Kópavogur ĮV-892 § 2-22")

    def test_jsonl_one_object_per_line(self):
        items, _ = ex.export(CLAIMS, self.tmp.name)
        with open(items, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(len(lines), 75)
        self.assertTrue(all(isinstance(json.loads(l), dict) for l in lines))


if __name__ == "__main__":
    unittest.main()
