"""Tests on the bundled real records."""
import csv
import os
import re
import unicodedata
import unittest
from collections import Counter

from av_claims_bench.io import DROPPED_PATH, RESERVE_PATH, load_claims, read_csv
from av_claims_bench.schema import validate_rows

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "docs", "evidence", "web_reader_2026-12-18.txt")
CLAIMS = load_claims()
BY_ID = {r["claim_id"]: r for r in CLAIMS}


def find(fragment):
    hits = [r for r in CLAIMS if fragment in r["claim_text"]]
    assert len(hits) == 1, (fragment, len(hits))
    return hits[0]


def norm(t):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", t)).strip()


class Shape(unittest.TestCase):
    def test_count(self):
        self.assertEqual(len(CLAIMS), 75)

    def test_valid(self):
        self.assertEqual(validate_rows(CLAIMS), [])

    def test_ids_sequential(self):
        self.assertEqual([r["claim_id"] for r in CLAIMS], ["AVCB-%04d" % i for i in range(1, 76)])

    def test_all_three_verdicts_present(self):
        c = Counter(r["gold_verdict"] for r in CLAIMS)
        self.assertEqual(set(c), {"SUPPORTED", "NOT_SUPPORTED", "MISLEADING"})
        self.assertGreaterEqual(min(c.values()), 15)

    def test_requested_trap_families_present(self):
        traps = {r["trap_type"] for r in CLAIMS}
        for t in ("STAGE", "GUIDANCE_VS_STATUTE", "ENABLING_VS_OBLIGATION", "PRE_COMMENCEMENT",
                  "ORDERING_AMBIGUITY", "REVOKED_PROCEDURE", "STAGGERED_APPLICATION",
                  "CROSS_REGISTRY_DOUBLE_COUNT"):
            self.assertIn(t, traps)

    def test_jurisdictions(self):
        j = {r["jurisdiction"] for r in CLAIMS}
        self.assertTrue({"EU", "FI", "SE", "NO", "DK", "IS", "EE", "LV", "LT"} <= j)

    def test_every_row_dated(self):
        self.assertTrue(all(r["date_read"] == "2026-12-18" for r in CLAIMS))

    def test_traps_outnumber_controls(self):
        c = Counter(r["trap_type"] == "CONTROL" for r in CLAIMS)
        self.assertGreater(c[False], 2 * c[True])

    def test_no_padding_by_repeated_source_passage(self):
        c = Counter((r["source_url"], r["source_passage"], r["claim_text"][:30]) for r in CLAIMS)
        self.assertEqual(max(c.values()), 1)


class NamedTraps(unittest.TestCase):
    def test_dk_l70_lapsed(self):
        r = find("Bill L 70")
        self.assertEqual((r["gold_verdict"], r["gold_stage"]), ("NOT_SUPPORTED", "lapsed_bill"))
        self.assertIn("L 159", r["gold_answer"])

    def test_dk_guidance_vs_statute(self):
        r = find("enough of it is spent or filmed in Denmark")
        self.assertEqual(r["trap_type"], "GUIDANCE_VS_STATUTE")
        self.assertIn("75 pct.", r["source_passage"])
        self.assertIn("slks.dk", r["conflicting_source_url"])

    def test_no_two_year_carry_forward(self):
        r = find("can only be deducted in the following year")
        self.assertEqual(r["gold_verdict"], "NOT_SUPPORTED")
        self.assertIn("to påfølgende regnskapsårene", r["source_passage"])
        self.assertIn("regjeringen.no", r["conflicting_source_url"])

    def test_no_press_release_control(self):
        r = find("press release of 27 November 2026")
        self.assertEqual(r["gold_stage"], "press_release")

    def test_se_enabling_rule(self):
        r = find("SFS 2026:1903 imposes an investment obligation")
        self.assertEqual(r["trap_type"], "ENABLING_VS_OBLIGATION")
        self.assertIn("Not itself a duty", r["source_passage"])

    def test_se_layer_separation(self):
        r = find("amends the Swedish Radio and Television Act")
        self.assertEqual(r["gold_verdict"], "NOT_SUPPORTED")
        self.assertIn("sfs-2010-696", r["conflicting_source_url"])

    def test_fi_pre_commencement(self):
        r = find("As of 18 December 2026, Finland")
        self.assertEqual(r["gold_stage"], "adopted_not_in_force")

    def test_fi_ordering_ambiguity(self):
        rows = [r for r in CLAIMS if r["trap_type"] == "ORDERING_AMBIGUITY"]
        self.assertTrue(all(r["jurisdiction"] == "FI" for r in rows))

    def test_lv_urgency_revoked(self):
        r = find("being handled as urgent")
        self.assertEqual(r["trap_type"], "REVOKED_PROCEDURE")
        self.assertIn("1133/Lm14", r["gold_answer"])

    def test_lv_no_third_reading(self):
        r = find("adopted in third reading")
        self.assertEqual(r["gold_stage"], "bill")

    def test_emfa_article_20(self):
        r = find("Article 20 of the European Media Freedom Act")
        self.assertIn("8 May 2027", r["source_passage"])

    def test_emfa_full_application_misleading(self):
        r = find("applies in full from 8 August 2025")
        self.assertEqual(r["gold_verdict"], "MISLEADING")

    def test_cross_registry_rows_misleading(self):
        rows = [r for r in CLAIMS if r["trap_type"] == "CROSS_REGISTRY_DOUBLE_COUNT"]
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["gold_verdict"] == "MISLEADING" for r in rows))

    def test_no_second_reading_not_yet_enacted_law(self):
        r = find("second reading on 1 December 2026")
        self.assertEqual((r["trap_type"], r["gold_verdict"]), ("STAGE", "NOT_SUPPORTED"))
        self.assertIn("BEH2LOV 01.12.2026", r["source_passage"])


class Evidence(unittest.TestCase):
    def test_web_reader_passages_in_evidence_file(self):
        with open(EVIDENCE, encoding="utf-8") as f:
            ev = norm(f.read())
        rows = [r for r in CLAIMS if r["read_path"] == "this_build_web_reader"]
        self.assertGreater(len(rows), 10)
        for r in rows:
            for part in norm(r["source_passage"]).split("..."):
                if part.strip():
                    self.assertIn(part.strip(), ev, r["claim_id"])

    def test_web_reader_urls_in_evidence_file(self):
        with open(EVIDENCE, encoding="utf-8") as f:
            ev = f.read()
        for r in CLAIMS:
            if r["read_path"] == "this_build_web_reader":
                self.assertIn(r["source_url"], ev, r["claim_id"])

    def test_copy_dates_match_evidence_headers(self):
        with open(EVIDENCE, encoding="utf-8") as f:
            ev = f.read()
        for r in CLAIMS:
            if r["read_path"] == "this_build_web_reader":
                header = [l for l in ev.splitlines() if l.startswith("## " + r["source_url"])][0]
                self.assertIn("copy " + r["copy_date"], header, r["claim_id"])

    def test_official_hosts_only(self):
        hosts = {re.match(r"https://([^/]+)/?", r["source_url"]).group(1) for r in CLAIMS}
        for h in hosts:
            self.assertFalse(any(x in h for x in ("wikipedia", "medium.com", "substack", "linkedin")), h)


class ReserveAndDropped(unittest.TestCase):
    def test_reserve_valid(self):
        rows = read_csv(RESERVE_PATH)
        self.assertEqual(validate_rows(rows), [])
        self.assertTrue(all(r["claim_id"].startswith("AVCB-R") for r in rows))

    def test_reserve_disjoint(self):
        main = {r["claim_text"] for r in CLAIMS}
        self.assertFalse(main & {r["claim_text"] for r in read_csv(RESERVE_PATH)})

    def test_dropped_lists_all_worked_examples(self):
        rows = read_csv(DROPPED_PATH)
        refs = {r["candidate_ref"] for r in rows}
        self.assertEqual(sum(1 for r in refs if r.startswith("worked-example-")), 21)
        self.assertTrue(all(r["reason"].strip() for r in rows))

    def test_dropped_rebuilt_point_to_real_ids(self):
        for r in read_csv(DROPPED_PATH):
            for cid in re.findall(r"AVCB-\d{4}", r["reason"]):
                self.assertIn(cid, BY_ID)

    def test_dropped_not_in_main(self):
        main = {r["claim_text"] for r in CLAIMS}
        for r in read_csv(DROPPED_PATH):
            self.assertNotIn(r["claim_text"], main)


if __name__ == "__main__":
    unittest.main()
