"""Calibrate abstention: sufficiency score, thresholds and risk-coverage curve."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tools.citation_support import check_answer


def sufficiency(row: dict) -> float:
    """Blend deterministic citation support with the model's own check status."""
    answer = row.get("answer") or ""
    evidence = ["\n".join(item.get("passages") or []) or item.get("text", "")
                for item in row.get("evidence") or []]
    span = check_answer(answer, evidence)
    support = span["support_rate"] or 0.0
    quoted = 1.0 if span["quoted_count"] else 0.0
    check_status = (row.get("citation_check") or {}).get("status")
    model_ok = 1.0 if check_status == "model_supported" else 0.0
    if (row.get("action") or row.get("status") or "").startswith("abstain"):
        return 0.0
    return round(0.55 * support + 0.25 * model_ok + 0.20 * quoted, 4)


def acceptable(row: dict, span_support: float) -> bool:
    action = row.get("action") or row.get("status") or ""
    expected = row.get("expected_action")
    if expected == "abstained":
        return action.startswith("abstain")
    if expected == "clarify":
        return action == "clarification"
    return action == "answered" and (span_support or 0) >= 0.5


def refusal_type(row: dict, span_support: float) -> str:
    if (row.get("action") or "").startswith("abstain"):
        return "abstained"
    if not row.get("citations"):
        return "no_citation"
    if (span_support or 0) < 0.5:
        return "unsupported"
    return "supported"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--md", type=Path)
    parser.add_argument("--max-risk", type=float, default=0.2)
    args = parser.parse_args()

    data = json.loads(args.run.read_text(encoding="utf-8"))
    rows = data["rows"] if isinstance(data, dict) and "rows" in data else data
    scored = []
    for row in rows:
        evidence = ["\n".join(item.get("passages") or []) or item.get("text", "")
                    for item in row.get("evidence") or []]
        span = check_answer(row.get("answer") or "", evidence)
        support = span["support_rate"] or 0.0
        scored.append({
            "qid": row.get("qid"),
            "type": row.get("type"),
            "expected": row.get("expected_action"),
            "action": row.get("action") or row.get("status"),
            "score": sufficiency(row),
            "acceptable": acceptable(row, support),
            "span_support": support,
            "refusal_type": refusal_type(row, support),
        })

    thresholds = sorted({row["score"] for row in scored}, reverse=True)
    curve = []
    for threshold in thresholds:
        answered = [row for row in scored if row["score"] >= threshold]
        if not answered:
            continue
        errors = sum(1 for row in answered if not row["acceptable"])
        curve.append({
            "threshold": threshold,
            "coverage": round(len(answered) / len(scored), 3),
            "risk": round(errors / len(answered), 3),
        })
    eligible = [point for point in curve if point["risk"] <= args.max_risk]
    recommended = max(eligible, key=lambda p: p["coverage"]) if eligible else None

    by_type = {}
    for row in scored:
        by_type.setdefault(row["refusal_type"], []).append(row["qid"])

    payload = {
        "rows": scored,
        "curve": sorted(curve, key=lambda p: p["coverage"]),
        "recommended": recommended,
        "max_risk": args.max_risk,
        "refusal_types": {k: len(v) for k, v in by_type.items()},
        "examples": by_type,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.md:
        lines = ["# 拒答校准 / risk-coverage", "",
                 f"- 题数：{len(scored)}；目标风险 ≤ {args.max_risk}",
                 f"- 推荐阈值：{recommended['threshold'] if recommended else '无'}，"
                 f"覆盖：{recommended['coverage'] if recommended else '-'}，"
                 f"风险：{recommended['risk'] if recommended else '-'}", "",
                 "| 阈值 | 覆盖率 | 风险（错误率） |", "| --- | --- | --- |"]
        for point in sorted(curve, key=lambda p: -p["coverage"]):
            lines.append(f"| {point['threshold']} | {point['coverage']} | {point['risk']} |")
        lines += ["", "## 拒答类型计数", "", "| 类型 | 数量 |", "| --- | --- |"]
        for name, count in payload["refusal_types"].items():
            lines.append(f"| {name} | {count} |")
        args.md.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"recommended": recommended, "types": payload["refusal_types"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
