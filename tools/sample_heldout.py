"""Draft held-out candidates: sample articles and extract a factual sentence."""

from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
from pathlib import Path

FACT = re.compile(r"[^。！？!?]{0,40}(20\d{2}年|\d+月\d+日|\d+个|\d+名|\d+%|第[一二三四五六七八九十]+)[^。！？!?]{0,60}[。！？!?]")


def load_excluded(paths: list[Path]) -> set[str]:
    excluded: set[str] = set()
    for path in paths:
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            excluded.update(item.get("evidence_article_ids") or [])
    return excluded


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("data/corpus.db"))
    parser.add_argument("--exclude", type=Path, action="append", default=[])
    parser.add_argument("--n", type=int, default=30)
    parser.add_argument("--seed", type=int, default=407)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    excluded = load_excluded(args.exclude)
    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    rows = con.execute("""
        SELECT a.id, a.title, a.date, c.id AS chunk_id, c.text
        FROM articles a JOIN chunks c ON c.article_id = a.id AND c.ordinal = 0
        WHERE a.date >= '2024-01-01' AND a.url <> ''
        ORDER BY a.id
    """).fetchall()
    random.Random(args.seed).shuffle(rows)
    picked, seen_titles = [], set()
    for row in rows:
        if row["id"] in excluded:
            continue
        title = (row["title"] or "").strip()
        if not title or title in seen_titles:
            continue
        match = FACT.search(row["text"] or "")
        if not match:
            continue
        seen_titles.add(title)
        picked.append({
            "qid": f"heldout-{len(picked) + 1:03d}",
            "type": "",
            "question": "",
            "question_en": "",
            "reference_answer": match.group(0).strip(),
            "evidence_article_ids": [row["id"]],
            "evidence_chunk_ids": [row["chunk_id"]],
            "expected_action": "answered",
            "should_abstain": False,
            "status": "draft",
            "source_title": title,
            "source_date": row["date"],
        })
        if len(picked) >= args.n:
            break
    con.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(json.dumps(item, ensure_ascii=False) for item in picked) + "\n",
                        encoding="utf-8")
    print(f"drafted {len(picked)} candidates -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
