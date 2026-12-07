"""Summarise a held-out evaluation by difficulty and question type."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def load_questions(path: Path) -> dict[str, str]:
    mapping = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        mapping[item["qid"]] = item.get("difficulty", "normal")
    return mapping


def mean(values):
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 3) if values else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--questions", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    difficulty = load_questions(args.questions)
    payload = json.loads(args.results.read_text(encoding="utf-8"))
    lines = ["# 留出集 v1 检索结果（按难度拆分）", "",
             "| 配置 | 总体 R@5 | 常规 | 难题 | 对抗 |", "| --- | --- | --- | --- | --- |"]
    for config in payload["configs"]:
        if config["k"] != 5:
            continue
        groups = defaultdict(list)
        for row in config["rows"]:
            if not row["answerable"]:
                continue
            groups[difficulty.get(row["qid"], "normal")].append(row["recall_at_k"])
        name = f"{config['index'] or '-'} / {config['mode']}"
        lines.append(f"| {name} | {mean([r['recall_at_k'] for r in config['rows'] if r['answerable']])} | "
                     f"{mean(groups['normal'])} | {mean(groups['hard'])} | {mean(groups['adversarial'])} |")
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
