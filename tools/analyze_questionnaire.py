"""Descriptive analysis of the 6-group answer-quality questionnaire (Tally RW0d8Q).

Reads the raw Tally submissions JSON, reshapes to one row per participant x group,
maps A/B to V0/V4 with the researcher-only mapping, and writes an anonymised
long-format CSV plus a Markdown summary.

Usage:
    python -m tools.analyze_questionnaire --input raw.json \
        --mapping docs/questionnaire_ab_mapping.csv \
        --outdir results --date 2026-12-07
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

GROUPS = ["P1", "P2", "P3", "P4", "P5", "P6"]
Q1_CODES = {
    "1=A 明显更好": 1,
    "2=A 稍好": 2,
    "3=差不多": 3,
    "4=B 稍好": 4,
    "5=B 明显更好": 5,
}
REASONS = [
    "更贴合原文，信息更准确",
    "引用原句更能支撑答案",
    "回答更完整，覆盖了问题的各个部分",
    "不确定的地方说明得更清楚",
    "表述更清楚、更好读",
]


def load_mapping(path: Path) -> dict[str, dict]:
    out = {}
    with path.open(encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            out[row["form"].strip()] = {
                "qid": row["qid"].strip(),
                "A": row["A_system"].strip().upper(),
                "B": row["B_system"].strip().upper(),
            }
    return out


def parse_submission(sub: dict, titles: dict[str, str]) -> dict:
    answers = {titles.get(r["questionId"], ""): (r.get("answer") or []) for r in sub.get("responses", [])}
    return {"id": sub["id"], "submitted": sub["submittedAt"], "answers": answers}


def q1_score(value: str) -> int | None:
    return Q1_CODES.get(value.strip())


def system_of_choice(score: int, mapping: dict) -> str:
    if score <= 2:
        return mapping["A"]
    if score >= 4:
        return mapping["B"]
    return "tie"


def advantage_for_v4(score: int, mapping: dict) -> int:
    strength = 3 - score
    return strength if mapping["A"] == "V4" else -strength


def bootstrap_ci(values: list[float], n: int = 10000, seed: int = 7) -> tuple[float, float]:
    rng = random.Random(seed)
    means = []
    for _ in range(n):
        sample = [rng.choice(values) for _ in values]
        means.append(sum(sample) / len(sample))
    means.sort()
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--mapping", type=Path, required=True)
    ap.add_argument("--outdir", type=Path, required=True)
    ap.add_argument("--date", default="2026-12-07")
    args = ap.parse_args()

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    titles = {q["id"]: q["title"] for q in raw["questions"]}
    mapping = load_mapping(args.mapping)
    subs = [parse_submission(s, titles) for s in raw.get("submissions", [])]
    subs = [s for s in subs if s["answers"]]
    subs.sort(key=lambda s: s["submitted"])

    rows = []
    other_texts = []
    for idx, sub in enumerate(subs, start=1):
        pid = f"P{idx:02d}"
        for g in GROUPS:
            q1_raw = (sub["answers"].get(f"{g} · Q1｜整体哪份更好？") or [""])[0]
            q2_raw = (sub["answers"].get(f"{g} · Q2｜哪份引用更可核对？") or [""])[0]
            q3_raw = sub["answers"].get(f"{g} · Q3｜为什么？（可多选）") or []
            score = q1_score(q1_raw)
            if score is None:
                continue
            mp = mapping[g]
            if q2_raw == "A":
                q2_system = mp["A"]
            elif q2_raw == "B":
                q2_system = mp["B"]
            else:
                q2_system = "tie"
            rows.append({
                "participant": pid,
                "group": g,
                "qid": mp["qid"],
                "q1_text": q1_raw,
                "q1_score": score,
                "q2_text": q2_raw,
                "q2_system": q2_system,
                "v4_advantage": advantage_for_v4(score, mp),
                "a_system": mp["A"],
                "b_system": mp["B"],
                "q3": "|".join(q3_raw),
                "submitted_date": sub["submitted"][:10],
            })
            for item in q3_raw:
                if item not in REASONS:
                    other_texts.append((pid, g, item))

    args.outdir.mkdir(parents=True, exist_ok=True)
    csv_path = args.outdir / f"questionnaire_ratings_{args.date}.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    participants = sorted({r["participant"] for r in rows})
    per_participant = defaultdict(list)
    for r in rows:
        per_participant[r["participant"]].append(r["v4_advantage"])
    means = [sum(v) / len(v) for v in per_participant.values()]
    ci_lo, ci_hi = bootstrap_ci(means)
    positive = sum(1 for m in means if m > 0)
    negative = sum(1 for m in means if m < 0)
    neutral = sum(1 for m in means if m == 0)
    straight = sum(1 for v in per_participant.values() if len(set(v)) == 1)

    lines = []
    lines.append(f"# 问卷描述统计（{args.date}）\n")
    lines.append("数据：Tally 表单 RW0d8Q，6 组配对比较（V0 vs V4），每组一页。")
    lines.append(f"提交：**{len(subs)} 份**，全部完成；有效评分 **{len(rows)}** 条（每人 6 组）。")
    lines.append("A/B 与系统的对应来自 docs/questionnaire_ab_mapping.csv（研究者专用，参与者不可见）。\n")
    lines.append("## 每位参与者的 V4 优势（−2 … +2）\n")
    lines.append("| 指标 | 值 |")
    lines.append("| --- | ---: |")
    lines.append(f"| 参与者数 | {len(participants)} |")
    lines.append(f"| 均值 | {statistics.mean(means):.3f} |")
    lines.append(f"| 中位数 | {statistics.median(means):.3f} |")
    lines.append(f"| 95% bootstrap CI | [{ci_lo:.3f}, {ci_hi:.3f}] |")
    lines.append(f"| 偏 V4 / 偏 V0 / 持平 | {positive} / {negative} / {neutral} |")
    lines.append(f"| 六组同分（直线作答） | {straight} |")
    lines.append("")
    lines.append("> n < 20，区间很宽；这里只做描述，不做显著性结论。\n")
    lines.append("## 分题组\n")
    lines.append("| 组 | 题目 | A | B | Q1 中位数 (IQR) | V4 均优势 | Q2 偏 V4 / V0 / 持平 |")
    lines.append("| --- | --- | --- | --- | --- | ---: | --- |")
    for g in GROUPS:
        subset = [r for r in rows if r["group"] == g]
        scores = [r["q1_score"] for r in subset]
        adv = [r["v4_advantage"] for r in subset]
        q2c = Counter(r["q2_system"] for r in subset)
        q1v, q3v = statistics.quantiles(scores, n=4)[0], statistics.quantiles(scores, n=4)[2]
        mp = mapping[g]
        lines.append(f"| {g} | {mp['qid']} | {mp['A']} | {mp['B']} | {statistics.median(scores):.0f} ({q1v:.0f}–{q3v:.0f}) | {statistics.mean(adv):+.2f} | {q2c.get('V4',0)} / {q2c.get('V0',0)} / {q2c.get('tie',0)} |")
    lines.append("")
    lines.append("## Q1 分布（1 = A 明显更好 … 5 = B 明显更好）\n")
    lines.append("| 组 | 1 | 2 | 3 | 4 | 5 |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for g in GROUPS:
        c = Counter(r["q1_score"] for r in rows if r["group"] == g)
        lines.append(f"| {g} | " + " | ".join(str(c.get(i, 0)) for i in range(1, 6)) + " |")
    lines.append("")
    lines.append("## Q3 理由频次（可多选）\n")
    lines.append("| 理由 | 次数 |")
    lines.append("| --- | ---: |")
    for reason in REASONS:
        n = sum(1 for r in rows if reason in r["q3"].split("|"))
        lines.append(f"| {reason} | {n} |")
    lines.append("")
    if other_texts:
        lines.append("### 「其他」自由填写\n")
        for pid, g, text in other_texts:
            lines.append(f"- {pid} · {g}：{text}")
        lines.append("")

    md_path = args.outdir / f"questionnaire_descriptive_{args.date}.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps({
        "participants": len(participants),
        "ratings": len(rows),
        "mean_v4_advantage": round(statistics.mean(means), 3),
        "ci": [round(ci_lo, 3), round(ci_hi, 3)],
        "positive": positive, "negative": negative, "neutral": neutral,
        "straightlining": straight,
        "csv": str(csv_path), "md": str(md_path),
    }, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())