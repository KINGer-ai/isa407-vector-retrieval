"""Score an answer run: answer correctness, citation support, refusal behavior."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path

from tools.citation_support import check_answer, normalize

PUNCT = re.compile(r"[\s\u3000,，.。;；:：!！?？、·\-—_()（）\[\]【】\"'“”‘’「」『』…]+")


def bigrams(text: str) -> set[str]:
    cleaned = PUNCT.sub("", normalize(text))
    if len(cleaned) < 2:
        return {cleaned} if cleaned else set()
    return {cleaned[i:i + 2] for i in range(len(cleaned) - 1)}


def answer_f1(prediction: str, reference: str) -> float:
    pred, ref = bigrams(prediction), bigrams(reference)
    if not pred or not ref:
        return 0.0
    overlap = len(pred & ref)
    if overlap == 0:
        return 0.0
    precision = overlap / len(pred)
    recall = overlap / len(ref)
    return 2 * precision * recall / (precision + recall)


def score_row(row: dict) -> dict:
    evidence = ["\n".join(item.get("passages") or []) or item.get("text", "")
                for item in row.get("evidence") or []]
    support = check_answer(row.get("answer") or "", evidence)
    reference = row.get("reference_answer") or ""
    f1 = answer_f1(row.get("answer") or "", reference) if reference else None
    expected = row.get("expected_action")
    action = row.get("action") or row.get("status")
    return {
        "qid": row.get("qid"),
        "type": row.get("type"),
        "action": action,
        "expected_action": expected,
        "action_ok": None if not expected else action == expected,
        "should_abstain": row.get("should_abstain"),
        "answer_f1": None if f1 is None else round(f1, 4),
        "citation_status": support["status"],
        "citation_support_rate": support["support_rate"],
        "citation_count": support["citation_count"],
        "quoted_count": support["quoted_count"],
    }


def summarize(scored: list[dict]) -> dict:
    def mean(values):
        values = [v for v in values if v is not None]
        return round(sum(values) / len(values), 4) if values else None

    answerable = [row for row in scored if row["answer_f1"] is not None]
    with_citations = [row for row in scored if row["citation_count"]]
    actions = [row["action_ok"] for row in scored if row["action_ok"] is not None]
    unanswerable = [row for row in scored if row.get("should_abstain")]
    return {
        "answers": len(scored),
        "answerable": len(answerable),
        "answer_f1": mean([row["answer_f1"] for row in answerable]),
        "citation_support_rate": mean([row["citation_support_rate"] for row in with_citations]),
        "answers_with_citations": len(with_citations),
        "answers_fully_supported": sum(1 for row in scored if row["citation_status"] == "supported"),
        "answers_unquoted": sum(1 for row in scored if row["citation_status"] == "unquoted"),
        "action_accuracy": mean(actions),
        "refusal_questions": len(unanswerable),
        "refusal_rate": mean([1.0 if (row["action"] or "").startswith("abstain") else 0.0
                              for row in unanswerable]),
    }


def per_type(scored: list[dict]) -> dict:
    result = {}
    for question_type in sorted({row["type"] for row in scored if row["type"]}):
        subset = [row for row in scored if row["type"] == question_type]
        result[question_type] = summarize(subset)
    return result


def load_run(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data["rows"] if isinstance(data, dict) and "rows" in data else data
    if not isinstance(rows, list) or not rows:
        raise ValueError("Run file must contain a non-empty rows list")
    return rows


def write_human_template(path: Path, scored: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["qid", "type", "answer_correct_1_5", "citation_supported_yes_no",
                         "notes", "reviewer", "date"])
        for row in scored:
            writer.writerow([row["qid"], row["type"], "", "", "", "", ""])


def render_markdown(payload: dict) -> str:
    summary = payload["summary"]
    lines = [
        "# ISA407 答案级评测",
        "",
        f"- 运行文件：{payload['meta']['run']}",
        f"- 题数：{summary['answers']}（可答 {summary['answerable']}）",
        "",
        "| 指标 | 值 |",
        "| --- | --- |",
        f"| 答案字符二元组 F1（代理指标） | {summary['answer_f1']} |",
        f"| 引用支撑率（引文可在证据中找到） | {summary['citation_support_rate']} |",
        f"| 完全支撑的答案数 | {summary['answers_fully_supported']} |",
        f"| 无引文的答案数 | {summary['answers_unquoted']} |",
        f"| 动作准确率 | {summary['action_accuracy']} |",
        f"| 应拒答题的拒答率 | {summary['refusal_rate']} |",
        "",
        "## 分题型",
        "",
        "| 类型 | 题数 | F1 | 引用支撑率 | 动作准确率 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, item in payload["per_type"].items():
        lines.append(f"| {name} | {item['answers']} | {item['answer_f1']} | "
                     f"{item['citation_support_rate']} | {item['action_accuracy']} |")
    lines.extend([
        "",
        "## 说明",
        "",
        "- F1 是字符二元组重叠度，只作自动代理；正式正确率需人工按 1–5 分或 LLM judge 评分。",
        "- 引用支撑率是确定性检查：答案里 [n] 旁的引文必须能在第 n 条证据原文中找到。",
        "- 拒答率只在 should_abstain=true 的题上计算。",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--md", type=Path)
    parser.add_argument("--human-template", type=Path)
    args = parser.parse_args()
    rows = load_run(args.run)
    scored = [score_row(row) for row in rows]
    payload = {
        "meta": {"run": str(args.run), "rows": len(rows)},
        "summary": summarize(scored),
        "per_type": per_type(scored),
        "rows": scored,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.md:
        args.md.write_text(render_markdown(payload), encoding="utf-8")
    if args.human_template:
        write_human_template(args.human_template, scored)
    print(json.dumps(payload["summary"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
