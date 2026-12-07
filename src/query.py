"""Query planning: rewrite the question and decompose multi-entity questions."""

from __future__ import annotations

import json

from .qa import _json_object, deepseek

RRF_K = 60
MAX_QUERIES = 4

SYSTEM = (
    "You plan search queries for a Chinese university WeChat article archive. "
    "Return JSON only: {\"queries\": [\"...\"], \"multi\": true|false, \"reason\": \"short\"}. "
    "Set multi=true only when you write one sub-query per entity, region, year or document; "
    "otherwise multi=false. "
    "Rules: write short keyword queries (3-8 words) in the wording a news headline "
    "would use, not long natural sentences; keep years and numbers. "
    "Add one query with the most likely synonym of the key noun "
    "(国际学生/国际新生, 开学典礼/开学, 招生简章/招生). "
    "For when/which-day questions add a query of the form 年份 + 事件名词, "
    "e.g. 2026 开学典礼. "
    "When the question names an organisation or a document, add one query with the "
    "full official name, e.g. 2026西交利物浦大学硕士研究生招生简章. "
    "When the question asks about several entities, regions, years or documents, "
    "add one short query per item containing only that item and the key noun, "
    "e.g. 浙江校友联络处 迎新送新. At most 5 queries.\n"
    "Examples:\n"
    "Q: 2026年硕士招生简章（全校版）比2025年版晚多少天发布？\n"
    "{\"queries\": [\"2026西交利物浦大学硕士研究生招生简章\", "
    "\"2025西交利物浦大学硕士研究生招生简章\"]}\n"
    "Q: 2026年8月22日，浙江、福建、四川三地的校友迎新活动分别在哪座城市举行？\n"
    "{\"queries\": [\"浙江校友联络处 迎新送新\", \"福建校友联络处 迎新送新\", "
    "\"四川校友联络处 迎新送新\"]}"
)


def _clean(value) -> list[str]:
    if not isinstance(value, list):
        return []
    result: list[str] = []
    for item in value:
        text = str(item or "").strip()
        if text and text not in result:
            result.append(text[:120])
    return result[:MAX_QUERIES]


def plan(question: str, model: str = "deepseek-chat",
         usage: list | None = None) -> tuple[list[str], bool]:
    """Ask the model for search queries; always fall back to the raw question."""
    fallback = ([question], False)
    try:
        response = deepseek([
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": question},
        ], model, 220)
    except Exception:
        return fallback
    if usage is not None:
        usage.append(response.get("usage", {}))
    try:
        payload = _json_object(response["choices"][0]["message"]["content"])
        queries = _clean(payload.get("queries"))
        multi = payload.get("multi") is True
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return fallback
    if not queries:
        return fallback
    if question not in queries:
        queries.insert(0, question)
    return queries[:MAX_QUERIES], multi


def merge(hit_lists: list[list[dict]], top_k: int) -> list[dict]:
    """Union sub-query results, ordered by the best rank in any list.

    Rank fusion alone lets the first two results of every list crowd out the
    third province of a multi-document question, so the best rank wins instead.
    """
    best_rank: dict[str, int] = {}
    best_hit: dict[str, dict] = {}
    support: dict[str, int] = {}
    for hits in hit_lists:
        seen: set[str] = set()
        rank = 0
        for hit in hits:
            article_id = hit["article_id"]
            if article_id in seen:
                continue
            seen.add(article_id)
            rank += 1
            support[article_id] = support.get(article_id, 0) + 1
            if article_id not in best_rank or rank < best_rank[article_id]:
                best_rank[article_id] = rank
                best_hit[article_id] = hit
    ordered = sorted(best_rank, key=lambda aid: (best_rank[aid], -support[aid], aid))[:top_k]
    return [dict(best_hit[article_id], score=1 / (RRF_K + best_rank[article_id]))
            for article_id in ordered]
