import unittest

from av_claims_bench.schema import FIELDS, MAX_PASSAGE_WORDS, validate_row, validate_rows
from tests.helpers import control, row


class ValidRow(unittest.TestCase):
    def test_base_row_valid(self):
        self.assertEqual(validate_row(row()), [])

    def test_control_row_valid(self):
        self.assertEqual(validate_row(control()), [])

    def test_reserve_id_valid(self):
        self.assertEqual(validate_row(row(claim_id="AVCB-R001")), [])

    def test_web_reader_row_with_copy_date_valid(self):
        self.assertEqual(validate_row(row(read_path="this_build_web_reader", copy_date="2026-12-01")), [])


class FieldRules(unittest.TestCase):
    def assertProblem(self, r, fragment):
        probs = validate_row(r)
        self.assertTrue(any(fragment in p for p in probs), probs)

    def test_missing_column(self):
        r = row()
        del r["notes"]
        self.assertProblem(r, "missing column notes")

    def test_empty_required(self):
        self.assertProblem(row(source_passage=" "), "empty required field source_passage")

    def test_bad_id(self):
        self.assertProblem(row(claim_id="X-1"), "claim_id must look like")

    def test_bad_jurisdiction(self):
        self.assertProblem(row(jurisdiction="RU"), "unknown jurisdiction")

    def test_bad_trap(self):
        self.assertProblem(row(trap_type="VIBES"), "unknown trap_type")

    def test_bad_verdict(self):
        self.assertProblem(row(gold_verdict="TRUE"), "unknown gold_verdict")

    def test_bad_stage(self):
        self.assertProblem(row(gold_stage="maybe"), "unknown gold_stage")

    def test_bad_passage_kind(self):
        self.assertProblem(row(passage_kind="summary"), "unknown passage_kind")

    def test_bad_read_path(self):
        self.assertProblem(row(read_path="model_summary"), "unknown read_path")

    def test_bad_language(self):
        self.assertProblem(row(source_language="xx"), "unknown source_language")

    def test_source_kind_snake_case(self):
        self.assertProblem(row(source_kind="EU Directive"), "snake_case")

    def test_control_must_be_supported(self):
        self.assertProblem(control(gold_verdict="NOT_SUPPORTED"), "CONTROL rows must be SUPPORTED")

    def test_trap_must_not_be_supported(self):
        self.assertProblem(row(gold_verdict="SUPPORTED"), "CONTROL rows must be SUPPORTED")

    def test_http_url_rejected(self):
        self.assertProblem(row(source_url="http://example.org"), "https URL")

    def test_url_whitespace_rejected(self):
        self.assertProblem(row(source_url="https://example.org/a b"), "whitespace")

    def test_url_token_rejected(self):
        self.assertProblem(row(source_url="https://example.org/?token=abc"), "session or token")

    def test_conflicting_passage_needs_url(self):
        self.assertProblem(row(conflicting_passage="other text"), "without conflicting_source_url")

    def test_conflicting_url_not_same(self):
        self.assertProblem(row(conflicting_source_url="https://example.org/record"), "repeats source_url")

    def test_long_passage_rejected(self):
        self.assertProblem(row(source_passage="word " * (MAX_PASSAGE_WORDS + 1)), "longer than")

    def test_long_conflicting_passage_rejected(self):
        self.assertProblem(row(conflicting_source_url="https://example.org/other",
                               conflicting_passage="word " * (MAX_PASSAGE_WORDS + 1)), "conflicting_passage longer")

    def test_bad_date(self):
        self.assertProblem(row(date_read="18.12.2026"), "YYYY-MM-DD")

    def test_web_reader_needs_copy_date(self):
        self.assertProblem(row(read_path="this_build_web_reader"), "need copy_date")

    def test_copy_after_read_rejected(self):
        self.assertProblem(row(read_path="this_build_web_reader", copy_date="2026-12-19"), "later than date_read")

    def test_answer_not_copy_of_claim(self):
        self.assertProblem(row(gold_answer="Example claim about a directive."), "repeats claim_text")


class PersonalData(unittest.TestCase):
    def assertFlag(self, text, label):
        probs = validate_row(row(notes=text))
        self.assertTrue(any(label in p for p in probs), probs)

    def test_email(self):
        self.assertFlag("contact someone@example.org", "email")

    def test_phone(self):
        self.assertFlag("call +358 40 123 4567", "phone")

    def test_finnish_identity_code(self):
        self.assertFlag("131052-308T", "Finnish personal identity code")

    def test_latvian_personal_code(self):
        self.assertFlag("010190-12345", "Latvian")

    def test_estonian_personal_code(self):
        self.assertFlag("38001085718", "Estonian")

    def test_cyrillic(self):
        probs = validate_row(row(notes="Фильм"))
        self.assertTrue(any("Cyrillic" in p for p in probs), probs)

    def test_statute_numbers_not_flagged(self):
        r = row(notes="Act 1230/2026, SFS 2026:1903, akt 117042026007, L 159, 1133/Lm14")
        self.assertEqual(validate_row(r), [])


class CrossRow(unittest.TestCase):
    def test_duplicate_id(self):
        probs = validate_rows([row(), row(claim_text="Another claim.")])
        self.assertTrue(any("duplicate claim_id" in p for p in probs), probs)

    def test_duplicate_text_case_insensitive(self):
        probs = validate_rows([row(), row(claim_id="AVCB-0002", claim_text="EXAMPLE claim about a directive.")])
        self.assertTrue(any("duplicate claim_text" in p for p in probs), probs)

    def test_clean_pair(self):
        self.assertEqual(validate_rows([row(), row(claim_id="AVCB-0002", claim_text="Another claim.")]), [])

    def test_fields_order_stable(self):
        self.assertEqual(FIELDS[0], "claim_id")
        self.assertEqual(len(FIELDS), len(set(FIELDS)))


if __name__ == "__main__":
    unittest.main()
