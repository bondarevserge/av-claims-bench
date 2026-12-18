import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args):
    return subprocess.run([sys.executable, "-m", "av_claims_bench"] + list(args), cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8")


class Cli(unittest.TestCase):
    def test_validate_ok(self):
        p = run("validate")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("OK: 75 claims valid", p.stdout)

    def test_validate_bad_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "bad.csv")
            with open(ROOT + "/av_claims_bench/data/claims.csv", encoding="utf-8") as f:
                text = f.read().replace("AVCB-0002,", "AVCB-0001,", 1)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            p = run("validate", "--data", path)
            self.assertEqual(p.returncode, 1)
            self.assertIn("duplicate claim_id", p.stdout)

    def test_validate_missing_file(self):
        p = run("validate", "--data", "/nonexistent/claims.csv")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("cannot read claims", p.stderr)

    def test_stats_json(self):
        p = run("stats", "--json")
        self.assertEqual(p.returncode, 0)
        self.assertEqual(json.loads(p.stdout)["claims"], 75)

    def test_stats_text(self):
        self.assertIn("trap_type:", run("stats").stdout)

    def test_baseline_table(self):
        p = run("baseline")
        self.assertEqual(p.returncode, 0)
        for n in ("always_supported", "majority", "keyword"):
            self.assertIn(n, p.stdout)

    def test_baseline_out_needs_name(self):
        p = run("baseline", "--out", "x.jsonl")
        self.assertEqual(p.returncode, 2)

    def test_baseline_then_score(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "p.jsonl")
            self.assertEqual(run("baseline", "--name", "keyword", "--out", out).returncode, 0)
            p = run("score", out, "--json")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(json.loads(p.stdout)["coverage"], 1.0)

    def test_score_text(self):
        with tempfile.TemporaryDirectory() as d:
            run("export-jsonl", "--out", d)
            p = run("score", os.path.join(d, "gold.jsonl"))
            self.assertIn("accuracy: 100.0%", p.stdout)

    def test_score_bad_predictions(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"claim_id": "AVCB-9999", "verdict": "SUPPORTED"}\n')
            p = run("score", path)
            self.assertEqual(p.returncode, 2)
            self.assertIn("unknown claim_id", p.stderr)

    def test_score_not_json(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.jsonl")
            with open(path, "w", encoding="utf-8") as f:
                f.write("not json\n")
            self.assertEqual(run("score", path).returncode, 2)

    def test_export_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p = run("export-jsonl", "--out", d, "--mode", "closed", "--with-prompt")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue(os.path.exists(os.path.join(d, "items_closed.jsonl")))

    def test_version(self):
        p = run("--version")
        self.assertIn("0.1.0", p.stdout)

    def test_help_shows_author_and_licence_status(self):
        out = run("--help").stdout
        self.assertIn("ORCID https://orcid.org/0009-0001-6912-7216", " ".join(out.split()))
        self.assertIn("License: MIT (code) and CC-BY-4.0 (benchmark data and documentation)", " ".join(out.split()))

    def test_no_command(self):
        self.assertNotEqual(run().returncode, 0)


if __name__ == "__main__":
    unittest.main()
