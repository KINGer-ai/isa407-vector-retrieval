# ISA 407 Option 2 — Source-grounded Q&A over XJTLU WeChat articles

This repository answers questions about the two supplied XJTLU WeChat archives
(40,770 articles, 225,544 passages) with evidence-grounded answers. Every factual
claim must carry a **verbatim quote** from the cited passage, and a deterministic
checker rejects answers whose quotes cannot be found in the evidence. When the
corpus does not support an answer the system refuses instead of guessing.

The project is evaluated on a **frozen 30-question held-out set** written after
the development questions were retired. All headline numbers below come from that
set, not from the development set.

## Results at a glance

### Final held-out v3 (2026-12-06)

Frozen `data/heldout_v3.jsonl` (SHA-256 `4a6e572c...d0d0`; see `data/HELDOUT_INTEGRITY.md`), 30 questions
(8 factual / 6 paraphrase / 6 multi-doc / 5 ambiguous / 5 unanswerable), same
corpus, bge index and DeepSeek model. Two final runs.

| System | Judge | Citation support | Fully supported | Action | Refusal | Tokens/q |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| V0 vector baseline (dense top5, single passage) | 0.450 | 0.888 | 13/30 | 0.667 | 0.00 | 2,545 |
| **V4 final (run 1)** | **0.750** | 0.865 | 15/30 | 0.800 | 0.80 | 12,993 |
| **V4 final (run 2)** | **0.750** | 0.889 | 15/30 | 0.767 | 0.60 | 12,642 |

Retrieval on v3 (article level): lexical **R@5 0.750** (R@10 0.800),
article hybrid 0.750, article dense 0.575. Chunk/window indexes remain worse
(R@5 0.20/0.15 on v2) and are not used by default.

Remaining failures are version conflicts (2025/2026 regulation dates), incomplete
multi-document merging, and clarification: all 5 ambiguous questions were
answered instead of asking back. Full report: `results/heldout_v3_final_2026-12-06.md`.

Manual verification (R1, author self-review, not independent): 20 answerable
items, mean 4.50/5, 16/20 (0.80) rated correct, exact category agreement with
the judge 14/20 (0.70). Ambiguous/refusal behaviour was rated appropriate 10/10;
note this differs from the automatic "explicit clarification 0/5" label. See
`results/human_review_summary_2026-12-06.md` for details and limitations.

### Development set v2 (30 questions) — not the final score

**Development evaluation:** frozen held-out v2, `data/heldout_v2.jsonl` (SHA-256
`8fab3292...19041`), 30 questions (8 factual / 6 paraphrase / 6 multi-doc /
5 ambiguous / 5 unanswerable). Two independent answer runs were scored with the
same judge; the range is reported instead of a single point.

### Retrieval (20 answerable, duplicate-aware recall)

| First stage | R@5 | R@10 | R@20 | MRR@5 | NDCG@5 | Median latency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| lexical (FTS5 trigram, BM25) | **0.675** | 0.700 | 0.800 | 0.517 | 0.540 | 745 ms |
| article dense (bge) | 0.400 | 0.525 | 0.625 | 0.264 | 0.290 | 1500 ms |
| article hybrid | 0.625 | 0.650 | 0.750 | 0.613 | 0.591 | 3360 ms |
| chunk dense | 0.200 | 0.425 | 0.500 | 0.089 | 0.116 | 133 ms |
| chunk hybrid | 0.625 | 0.650 | 0.725 | 0.447 | 0.478 | 1534 ms |
| window hybrid | 0.600 | 0.650 | 0.725 | 0.435 | 0.466 | 1537 ms |

Measured on the final frozen v2 set. Lexical remains the strongest first stage.

### Answers (DeepSeek, lexical retrieval; 20 answerable, 10 non-answerable)

| Metric | Run 1 | Run 2 | Mean (range) |
| --- | ---: | ---: | ---: |
| Judge accuracy | 0.875 | 0.825 | **0.850 (0.825–0.875)** |
| Citation support | 0.956 | 0.905 | 0.931 |
| Fully supported answers | 10/30 | 11/30 | 10.5/30 |
| Action accuracy | 0.767 | 0.767 | 0.767 |
| Refusal on unanswerable | 0.80 | 1.00 | 0.90 |

Judge accuracy is a DeepSeek judge against the frozen references (correct = 1,
partial = 0.5, incorrect = 0), over the 20 answerable questions. Citation
support is the share of quoted spans found verbatim in the cited evidence.

### Original MiniLM agent vs final system (same v2 questions)

The baseline is the original project at `E:\ISA407-check\project`: MiniLM
384-d article index, top_k 5, the pre-quote answer prompt, no span checker.
One run per configuration.

| System | Judge | Fully supported | Unquoted citations | Action accuracy | Refusal |
| --- | ---: | ---: | ---: | ---: | ---: |
| original MiniLM, lexical | 0.800 | 1/30 | 21 | 0.800 | 0.80 |
| original MiniLM, hybrid | 0.675 | 2/30 | 17 | 0.733 | 0.80 |
| **final (bge + steps 1–4)** | **0.850** | **10.5/30** | **2** | 0.767 | 0.90 |

The original agent's answers are often correct (lexical 0.80), but almost none of
their citations are verifiable: 21 of 30 answers cite without a verbatim quote,
so the deterministic checker cannot confirm them. The final system trades a small
amount of "answer everything" behaviour for quote-level verifiability and a
multi-document gain; its judge score is +0.05 over the lexical baseline and
+0.175 over the original hybrid configuration.

### Component ablation (v2 dev set, same corpus/model/questions)

| Config | Retrieval | Evidence | Planning | Versions | Judge | Fully supported | Tokens/q |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| V0 vector baseline | dense top5 | single 1200 | no | no | 0.500 | 8/30 | 2,709 |
| V1 + packing | dense top10 | packed 3000 | no | no | 0.675 | 6/30 | 11,417 |
| V2 + query planning | dense top10 | packed | yes | no | 0.825 | 2/30 | 14,503 |
| V3 + version aggregation | dense top10 | packed | yes | yes | **0.900** | 11/30 | 12,237 |
| V4 final (lexical) | lexical top10 | packed | yes | yes | 0.850 | 12/30 | 12,154 |

On the development set (v2), the basic vector baseline scores 0.500 and the full
agentic pipeline scores 0.900 (+0.40) at ~4.5× the token cost. These are
development numbers; the final held-out v3 score is 0.750. Evidence packing contributes the largest single
step (+0.175), then query planning (+0.150), then version aggregation (+0.075).
V3 and V4 differ by 0.05, which is within single-run judge noise. Full details in
`results/ablation_v2_2026-12-06.md`.

**Takeaways**

1. Keyword retrieval is still the strongest single retriever on this corpus;
   dense adds paraphrase coverage but does not replace BM25.
2. Every factual claim carries a verbatim quote, and a deterministic checker
   verifies it; citation support is 0.865–0.889 on the final v3 set.
3. The final v3 score is **0.750** (judge-weighted over the 20 answerable items),
   below the 0.850 reached on the v2 development set and the 0.900 peak during
   development. That gap is expected: v1 and v2 informed design choices, and v3
   was frozen afterwards.
4. The remaining failures are all version conflicts: the same notice reposted by
   several accounts with different dates or numbers (2024-05-11 vs 05-12,
   3月8日 vs 3月10日, 500 vs 300 points).

**Development history.** On held-out v1 (now the development set) the four steps
raised judge accuracy from 0.525 to 0.90 and citation support from 0.657 to
0.952: multi-passage evidence packing and the adjacency citation checker
(`results/step1_improvement_2026-12-06.md`), query rewriting and multi-entity
decomposition (`results/step3_query_planning_2026-12-06.md`), and version-aware
evidence plus a conflict prompt (`results/step4_version_conflicts_2026-12-06.md`).

Refusal calibration: sufficiency = 0.55 × span support + 0.25 × model support +
0.20 × has-quote. On v2 the risk–coverage curve recommends a conservative
threshold of 1.0 (coverage 10–20%, risk 0); at 0.57 coverage is 63% with 21%
error. The earlier 0.725 threshold was tuned on v1 and is kept as a development
reference only.

## Repository layout

| Path | Purpose |
| --- | --- |
| `src/corpus.py` | Markdown ingestion, SQLite schema, FTS5 trigram index, SDG labels |
| `src/retrieval.py` | lexical / dense / hybrid search, year constraint, same-story dedup |
| `src/vector_index.py` | bge embedding, index build/load, corpus-fingerprint checks |
| `src/qa.py` | agent decision, grounded answer, citation and span checks |
| `src/cli.py`, `vector_cli.py` | command-line entry points (full pipeline / retrieval only) |
| `src/web.py` | local web demo (search and answer, with evidence and sources) |
| `tools/citation_support.py` | deterministic "quote occurs in evidence" checker |
| `tools/eval_answers.py` | answer-level scoring, citation support, human-review CSV |
| `tools/refusal_calibration.py` | sufficiency score, risk–coverage curve |
| `tools/llm_judge_answers.py` | DeepSeek judge against frozen reference answers |
| `tools/eval_retrieval.py` | article/chunk/window × lexical/dense/hybrid retrieval matrix |
| `tools/heldout_report.py` | held-out metrics split by difficulty |
| `data/heldout_v1.jsonl`, `.sha256` | frozen held-out set and checksum |
| `docs/questionnaire_administered.md` | questionnaire as administered (closed 2026-12-07, 16 responses) |
| `docs/heldout_plan.md` | how the held-out set was written and frozen |
| `docs/literature_review.md`, `.docx` | English literature review (2021–2026, 30 references, Times New Roman) |
| `docs/questionnaire_analysis_plan_2026-12-06.md` | analysis plan for the 6-group questionnaire (RW0d8Q) |
| `docs/questionnaire_ab_mapping.csv` | researcher-only A/B-to-system mapping for the questionnaire |
| `results/` | evaluation outputs; see `results/README.md` for the index |

## Quick start

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 1. Build the corpus (needs the two supplied archives)
python -m src.cli ingest --articles "PATH_TO_RAW_ARTICLES" --sdg "PATH_TO_MARKDOWN_SDG" --db data/corpus.db

# 2. Build vector indexes (bge-small-zh-v1.5, 512-d)
python -m src.cli build-vectors --db data/corpus.db --out data/vectors --unit article
python -m src.cli build-vectors --db data/corpus.db --out data/chunk_vectors --unit chunk --backend usearch
python -m src.cli build-vectors --db data/corpus.db --out data/window_vectors --unit window --backend usearch --reuse-chunks data/chunk_vectors

# 3. Search or ask
python -m src.cli search --db data/corpus.db --query "西浦2026年硕士开放日什么时候举行？" --mode lexical
python -m src.cli ask --db data/corpus.db --vectors data/vectors --query "西浦2026年硕士开放日什么时候举行？" --mode hybrid

# 4. Web demo
python -m src.web --db data/corpus.db --vectors data/vectors --port 8074
```

Set `DEEPSEEK_API_KEY` (or `ISA407_KEY_FILE`) for `ask`. The corpus database and
the three indexes are **not** in the repository because they exceed GitHub's file
limit (1.36 GB + ~3.3 GB). `README` and `docs/` document how to rebuild them.

## How it works

1. **Ingest.** Articles are parsed into SQLite with an FTS5 trigram index
   (BM25 with `title` weighted 2× `body`), their SDG labels and a fingerprint of
   the source files. Re-ingesting changed files updates articles, chunks, labels
   and FTS rows together.
2. **Index.** `bge-small-zh-v1.5` embeds 40,770 article documents, 225,544
   passages and 288,864 token windows. Every index records model name, dimension
   and corpus fingerprint; a mismatched database is rejected at load time.
3. **Retrieve.** Lexical search adds a year constraint and merges same-story
   copies (`alternate_sources`). Hybrid search fuses lexical and dense rankings
   with RRF (`k = 60`, weights 2:1). Dense search is exact numpy scan or USearch.
4. **Answer.** The agent decides answer / search again / clarify / abstain. The
   answer prompt forces `「verbatim span」[n]` for every claim. A model check
   screens citation support; a deterministic checker verifies each quote occurs
   in that evidence item. Unsupported or partially supported answers are
   downgraded to `needs_review`. If no hit or no citation survives, the system
   abstains.
5. **Evaluate.** Retrieval matrix, answer scoring, refusal calibration, LLM
   judge, and a human-review CSV template.

## Evaluation protocol

- **Held-out integrity.** The 30 development questions (`test_locked.jsonl`) were
  used during development and are **not** reported as test scores. The held-out
  set was written afterwards, frozen (SHA-256 in `data/heldout_v1.sha256`) and
  is read-only for every evaluation script. Its evidence article IDs were checked
  to be disjoint from the development set.
- **Duplicate-aware recall.** Because the corpus contains the same story under
  several accounts and years, lexical search merges copies; a hit on any merged
  source counts as a hit. Strict article-ID recall is also stored in the JSON.
- **Answer metrics.** Character-bigram F1 is a proxy only. Correctness is scored
  by a DeepSeek judge against reference answers; citation support is the
  deterministic quote check; action accuracy compares answer/refusal with the
  expected action.
- **Risk–coverage.** The sufficiency score is thresholded to produce the
  coverage/error curve used to choose the abstention threshold.
- **Human review.** `results/heldout_v1_human_review.csv` is the template for
  1–5 correctness and citation-support scores. No human scores have been
  collected yet; they are reported as pending, never fabricated.

## What was tried and rejected (all measured)

| Experiment | Result | Decision |
| --- | --- | --- |
| MiniLM multilingual (384-d) → bge-small-zh (512-d) | article R@5 0.167 → 0.278 on dev | adopted |
| bge query instruction prefix | R@5 unchanged, R@20 0.500 → 0.444 | rejected |
| `bge-reranker-base` cross-encoder on top-100 | strict R@5 0.278 → 0.278, MRR 0.176 → 0.155 | rejected |
| article + window rank fusion (RRF) | held-out R@5 0.483 vs article dense 0.417, still below lexical 0.683 | kept as option only |
| pre-ranking title dedup | hurt recall | rejected |
| chunk / window as default dense unit | 0.458 / 0.500 R@5 vs 0.683 lexical | not default |

Development-set diagnostics for these experiments are in
`results/ISA407_检索评测报告_2026-12-03.md` and
`results/ISA407_向量检索优化测评报告_2026-12-04.md`, with raw data in
`results/retrieval_matrix_bge.{json,md}`.

## Known failure modes (adversarial questions)

| Case | Expected | Observed |
| --- | --- | --- |
| 90 vs 93 countries in two notices | mention both figures | only 93, conflict not disclosed |
| 35万 vs 35.2万 in near-duplicate notices | reconcile or flag | claimed consistent, reported 35.2万 |
| scholarship amount without a year | ask which year | answered a specific year directly |
| multiple alumni events | clarify which one | answered one without clarification |
| false premise (campus closed) | reject the premise | correct refusal |
| question absent from corpus | refuse | correct refusal |

These six cases are the concrete agenda for future work: conflict detection,
year-aware clarification, and multi-document aggregation.

## Contributions

The project was completed by three members with equal overall contributions
(one third each): **王子谦 (2684921)**, **何思穆 (2686299)**, and
**陶明建 (2686252)**.

| Work | Responsible member(s) |
| --- | --- |
| Vector index construction; questionnaire design | 王子谦 |
| Held-out test set construction; questionnaire results analysis | 何思穆 |
| Manual answer and citation review (R1) | 陶明建 |
| Corpus ingestion and organisation; literature review | All three members |
| Retrieval and agent design; evaluation harness development | 何思穆 and 陶明建 |

## Limitations

- Answer correctness is 0.750 on the held-out v3 set (judge-weighted, correct = 1,
  partial = 0.5, over the 20 answerable items: 11 correct, 8 partial, 1 incorrect).
  Multi-document and ambiguous questions remain the weak spots.
- The judge is the same model family as the generator (`deepseek-chat`), scores only
  the 20 answerable items, and is calibrated against a 20-item author self-review
  (14/20 exact category agreement), which is not independent. The questionnaire closed on 2026-12-07 with 16 complete
  responses (96 ratings): mean V4 advantage +0.31 on a -2 to +2 scale, 95% CI
  0.00-0.59; exact Wilcoxon p = 0.049, i.e. borderline (`results/questionnaire_analysis_2026-12-07.md`).
- The corpus is a static snapshot; images/OCR are not extracted, so articles
  whose content is only in images are under-covered.
- Vector indexes are not updated incrementally: re-ingest requires a rebuild.
- Latency is single-query, single-machine; hybrid costs ~3× lexical.
- The corpus is used under the course's research permission; do not redistribute
  article text.

## Data availability

The article corpus and passage text are not redistributed. The SQLite database and
vector indexes are distributed through the cloud link in `DATA_LINK.md` (see
`data/DATA_MANIFEST.md` for sizes and SHA-256), and in `results/*answers*.json` each evidence passage is
replaced by `text_sha256` / `text_chars` (and `passages_sha256` for packed
passages). Answers keep their short verbatim quotes, which is what the citation
checker verifies. The frozen question files and their hashes are tracked in `data/`.

## Reproduction

```powershell
# Verify the frozen held-out files against their sidecar hashes
python -m tools.verify_heldout

# Retrieval matrix on the frozen held-out set
python -m tools.eval_retrieval --db data/corpus.db --questions data/heldout_v1.jsonl \
  --indexes article,chunk,window --modes lexical,dense,hybrid --ks 5,10,20

# Answer run + scoring + calibration
python -m src.cli evaluate-answers --db data/corpus.db --vectors data/vectors \
  --questions data/heldout_v1.jsonl --mode hybrid --out results/heldout_v1_answers_hybrid_v2.json
python -m tools.eval_answers --run results/heldout_v1_answers_hybrid_v2.json \
  --out results/heldout_v1_answers_v2_scored.json --md results/heldout_v1_answers_v2_scored.md
python -m tools.refusal_calibration --run results/heldout_v1_answers_hybrid_v2.json \
  --out results/refusal_calibration_v2.json --md results/refusal_calibration_v2.md
python -m tools.llm_judge_answers --run results/heldout_v1_answers_hybrid_v2.json \
  --out results/heldout_v1_judge_hybrid.json --md results/heldout_v1_judge_hybrid.md
```

`prompts.md` records the runtime prompts. `docs/heldout_plan.md` records how the
frozen questions were written. `data/evaluation_protocol.md` is the original
course protocol; where it differs from this README, the README describes what was
actually run.
