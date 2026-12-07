import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.query import merge, plan  # noqa: E402


def response(content: str) -> dict:
    return {"choices": [{"message": {"content": content}}],
            "usage": {"total_tokens": 5}}


class QueryPlanTests(unittest.TestCase):
    def test_plan_parses_and_keeps_question_first(self):
        with patch("src.query.deepseek",
                   return_value=response('{"queries":["rewrite","sub query"],"reason":"x"}')):
            self.assertEqual(plan("original"),
                             (["original", "rewrite", "sub query"], False))

    def test_plan_falls_back_on_bad_json(self):
        with patch("src.query.deepseek", return_value=response("not json")):
            self.assertEqual(plan("original"), (["original"], False))

    def test_plan_falls_back_on_api_error(self):
        with patch("src.query.deepseek", side_effect=RuntimeError("down")):
            self.assertEqual(plan("original"), (["original"], False))

    def test_merge_keeps_one_hit_per_article(self):
        a = {"article_id": "a", "text": "A"}
        b = {"article_id": "b", "text": "B"}
        merged = merge([[a], [b]], top_k=2)
        self.assertEqual({hit["article_id"] for hit in merged}, {"a", "b"})
        self.assertEqual(len(merge([[a], [a]], top_k=2)), 1)


if __name__ == "__main__":
    unittest.main()
