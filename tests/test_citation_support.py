import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.citation_support import check_answer, check_rows, normalize  # noqa: E402


EVIDENCE = [
    "2026年3月14日，西浦硕士校园开放日将在太仓校园举行，报名截止时间为3月10日。",
    "二等奖学金的额度是每学年四分之一学费，名额共 120 个。",
]


class CitationSupportTests(unittest.TestCase):
    def test_exact_quote_supported(self):
        answer = "开放日在太仓校园举行，报名截止 3 月 10 日[1]。"
        # no quote -> unquoted
        self.assertEqual(check_answer(answer, EVIDENCE)["status"], "unquoted")

        answer = "「报名截止时间为3月10日」[1]。"
        result = check_answer(answer, EVIDENCE)
        self.assertEqual(result["status"], "supported")
        self.assertEqual(result["support_rate"], 1.0)
        self.assertEqual(result["quote_coverage"], 1.0)

    def test_punctuation_and_spacing_ignored(self):
        answer = "“2026 年 3 月 14 日 西浦硕士校园开放日” [1]"
        self.assertEqual(check_answer(answer, EVIDENCE)["status"], "supported")

    def test_quote_not_in_evidence(self):
        answer = "「报名截止时间为3月20日」[1]。"
        result = check_answer(answer, EVIDENCE)
        self.assertEqual(result["status"], "unsupported")
        self.assertIn("not found", result["citations"][0]["reason"])

    def test_out_of_range_citation(self):
        answer = "「报名截止时间为3月10日」[9]。"
        result = check_answer(answer, EVIDENCE)
        self.assertEqual(result["status"], "unsupported")
        self.assertEqual(result["citations"][0]["reason"], "citation index out of range")

    def test_ellipsis_segments(self):
        answer = "「开放日将在太仓校园举行……报名截止时间为3月10日」[1]。"
        self.assertEqual(check_answer(answer, EVIDENCE)["status"], "supported")
        answer = "「开放日将在太仓校园举行……报名截止时间为3月20日」[1]。"
        self.assertEqual(check_answer(answer, EVIDENCE)["status"], "unsupported")

    def test_partial_support(self):
        answer = "「报名截止时间为3月10日」[1]「名额共 200 个」[2]。"
        result = check_answer(answer, EVIDENCE)
        self.assertEqual(result["status"], "partially_supported")
        self.assertEqual(result["support_rate"], 0.5)

    def test_informational_citation_is_not_a_failure(self):
        answer = "开放日在太仓举行[1]。「二等奖学金的额度是每学年四分之一学费」[2]。"
        result = check_answer(answer, EVIDENCE)
        self.assertEqual(result["informational_count"], 1)
        self.assertEqual(result["support_rate"], 1.0)
        self.assertEqual(result["status"], "partially_supported")

    def test_quote_before_previous_citation_is_not_reused(self):
        answer = "「报名截止时间为3月10日」[1]。另见[2]。"
        result = check_answer(answer, EVIDENCE)
        self.assertEqual(result["informational_count"], 1)
        self.assertEqual(result["citation_count"], 2)

    def test_short_quote_rejected(self):
        answer = "「太仓」[1]。"
        self.assertEqual(check_answer(answer, EVIDENCE)["status"], "unsupported")

    def test_no_citations(self):
        self.assertEqual(check_answer("开放日在太仓。", EVIDENCE)["status"], "no_citations")

    def test_check_rows_aggregation(self):
        rows = [
            {"qid": "a", "type": "factual", "answer": "「报名截止时间为3月10日」[1]。",
             "evidence": [{"text": EVIDENCE[0]}]},
            {"qid": "b", "type": "factual", "answer": "「报名截止时间为3月20日」[1]。",
             "evidence": [{"text": EVIDENCE[0]}]},
        ]
        result = check_rows(rows)
        self.assertEqual(result["answers"], 2)
        self.assertEqual(result["answers_with_citations"], 2)
        self.assertEqual(result["answers_fully_supported"], 1)
        self.assertEqual(result["citation_support_rate"], 0.5)


if __name__ == "__main__":
    unittest.main()
