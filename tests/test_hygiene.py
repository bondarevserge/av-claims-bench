"""Release hygiene: standard library only, no licence file, author line."""
import ast
import codecs
import os
import sys
import unittest

import av_claims_bench

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "av_claims_bench")
# Terms kept out of the code and data; stored encoded so this scan does not match itself.
BANNED = [codecs.decode(t, "rot13") for t in ("bofreingbel", "boi.pbr.vag", "zreyva.boi", "rnb.")]
LOCAL = [codecs.decode(t, "rot13") for t in ("/ubzr/", "/zag/", "/ebbg/", "P:\\Hfref")]
STDLIB = set(getattr(sys, "stdlib_module_names", ())) or {
    "argparse", "csv", "json", "os", "re", "sys", "collections", "unicodedata", "subprocess",
    "tempfile", "unittest", "ast", "codecs", "copy"}


def py_files(base):
    for d, _, fs in os.walk(base):
        for f in fs:
            if f.endswith(".py"):
                yield os.path.join(d, f)


class Hygiene(unittest.TestCase):
    def test_licence_files_present(self):
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "LICENSE")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "LICENSE-DATA")))

    def test_licence_status_stated(self):
        self.assertEqual(av_claims_bench.LICENSE_STATUS, "License: MIT (code) and CC-BY-4.0 (benchmark data and documentation)")
        with open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8") as f:
            self.assertIn('license = { text = "MIT AND CC-BY-4.0" }', f.read())

    def test_author_line(self):
        self.assertIn("Business ID 3560780-6", av_claims_bench.AUTHOR)
        self.assertIn("https://orcid.org/0009-0001-6912-7216", av_claims_bench.AUTHOR)

    def test_version(self):
        self.assertEqual(av_claims_bench.__version__, "0.1.0")
        with open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8") as f:
            self.assertIn('version = "0.1.0"', f.read())

    def test_stdlib_only(self):
        for path in list(py_files(PKG)) + list(py_files(os.path.join(ROOT, "tests"))):
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module]
                for n in names:
                    top = n.split(".")[0]
                    self.assertTrue(top in STDLIB or top in ("av_claims_bench", "tests"), (path, n))

    def test_banned_terms_absent(self):
        for d, _, fs in os.walk(ROOT):
            if "__pycache__" in d:
                continue
            for f in fs:
                if f.endswith((".py", ".csv", ".txt", ".toml", ".md", ".cff")):
                    with open(os.path.join(d, f), encoding="utf-8") as h:
                        text = h.read().lower()
                    for t in BANNED:
                        self.assertNotIn(t, text, os.path.join(d, f))

    def test_no_local_paths(self):
        for d, _, fs in os.walk(ROOT):
            if "__pycache__" in d:
                continue
            for f in fs:
                if f.endswith((".py", ".csv", ".txt", ".toml", ".md", ".cff")):
                    with open(os.path.join(d, f), encoding="utf-8") as h:
                        text = h.read()
                    for t in LOCAL:
                        self.assertNotIn(t, text, os.path.join(d, f))


if __name__ == "__main__":
    unittest.main()
