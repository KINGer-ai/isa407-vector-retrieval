"""LLM judge: score answer correctness against the frozen reference answer."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.qa import _json_object, deepseek  # noqa: E402

SYSTEM = (
    "You grade a retrieval-augmented answer against a reference answer. "
    "Return JSON only: {\"verdict\": \"correct|partial|incorrect\", \"score\": 1|0.5|0, \"reason\": \"short\"}. "
    "correct = all requested facts match the reference (wording may differ). "
    "partial = some facts match but key facts are missing or imprecise. "
    "incorrect = contradicts the reference, answers a different question, or invents facts. "
    "Use only the reference; do not use outside knowledge."
)


def judge(row: dict) -> dict:
    payload = {
        "question": row.get("question"),
        "reference_answer": row.get("reference_answer"),
        "candidate_answer": row.get("answer"),
    }
    response = deepseek([
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
    ], "deepseek-chat", 200)
    content = response["choices"][0]["message"]["content"]
    try:
        verdict = _json_object(content)
    except (ValueError, KeyError):
        return {"verdict": "unknown", "score": None, "reason": content[:200]}
    score = verdict.get("score")
    if score not in (1, 0.5, 0):
        score = {"correct": 1, "partial": 0.5, "incorrect": 0}.get(str(verdict.get("verdict")))
    return {"verdict": verdict.get("verdict"), "score": score,
            "reason": str(verdict.get("reason") or "")[:200]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--md", type=Path)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()

    data = json.loads(args.run.read_text(encoding="utf-8"))
    rows = data["rows"] if isinstance(data, dict) and "rows" in data else data
    judged, skipped = [], 0
    for row in rows:
        if not row.get("reference_answer") or not row.get("answer"):
            skipped += 1
            continue
        if args.limit and len(judged) >= args.limit:
            break
        result = judge(row)
        judged.append({"qid": row.get("qid"), "type": row.get("type"),
                       "question": row.get("question"), **result,
                       "answer": row.get("answer")})
        print(row.get("qid"), result["verdict"], result["score"], flush=True)

    scored = [item for item in judged if item["score"] is not None]
    accuracy = sum(item["score"] for item in scored) / len(scored) if scored else None
    per_type = {}
    for item in scored:
        per_type.setdefault(item["type"], []).append(item["score"])
    summary = {
        "judged": len(judged),
        "skipped": skipped,
        "accuracy": round(accuracy, 3) if accuracy is not None else None,
        "per_type": {name: {"n": len(v), "accuracy": round(sum(v) / len(v), 3)} for name, v in per_type.items()},
        "counts": {k: sum(1 for item in judged if item["verdict"] == k) for k in ("correct", "partial", "incorrect", "unknown")},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"summary": summary, "rows": judged}, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    if args.md:
        lines = ["# LLM 答案正确性评分", "",
                 f"- 运行：{args.run}", f"- 判分题数：{summary['judged']}（跳过无参考答案 {summary['skipped']}）",
                 f"- 准确率（correct=1, partial=0.5）：**{summary['accuracy']}**", "",
                 "| 类型 | n | 准确率 |", "| --- | --- | --- |"]
        for name, item in summary["per_type"].items():
            lines.append(f"| {name} | {item['n']} | {item['accuracy']} |")
        lines += ["", "| 判定 | 数量 |", "| --- | --- |"]
        for name, count in summary["counts"].items():
            lines.append(f"| {name} | {count} |")
        args.md.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
