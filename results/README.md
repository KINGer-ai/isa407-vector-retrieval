# results/ index

Note (2026-12-07): the corpus and passage text are not redistributed. In the
`*answers*.json` files each evidence item now carries `text_sha256` / `text_chars`
instead of the article text, so citation checks can still be re-run against the
local database without publishing article content.

Two kinds of artifacts live here. Only the **held-out v3** files are final
scores. The v1 and v2 reports are development-set evidence for design choices and
negative results; they are **not** test scores.

† Moved out of the repository on 2026-12-07 to `Desktop\_ISA407_废案_2026-12-07`
to keep the submission lean (raw answer dumps, ~22 MB, and blank templates).
Scores, judges and reports stay here; the reproduction commands regenerate the dumps.

## Final: held-out v3 (2026-12-06)

| File | What it is |
| --- | --- |
| `heldout_v3_answers_V0.json` / `V4.json` / `V4b.json` | vector baseline and two final runs |
| `heldout_v3_answers_V0_scored.*`, `V4_scored.*`, `V4b_scored.*` | answer scoring |
| `heldout_v3_judge_V0.*`, `V4.*`, `V4b.*` | judge: 0.450 baseline, 0.750 / 0.750 final |
| `heldout_v3_retrieval.{json,md}` | v3 article-level retrieval matrix |
| `heldout_v3_final_2026-12-06.md` | final report |

## Human review (2026-12-06)

| File | What it is |
| --- | --- |
| `human_review_R1_final_2026-12-06.xlsx` | author manual review of 20 answerable v3 items (R1; not independent) |
| `human_review_summary_2026-12-06.md` | human-review summary and limitations |

## Development: held-out v2 (2026-12-06)

| File | What it is |
| --- | --- |
| `heldout_v2_answers_run1.json`†, `run2.json` | two final answer runs (lexical + planning + version dedupe) |
| `heldout_v2_answers_run1_scored.{json,md}`, `run2...` | answer-level scoring |
| `heldout_v2_judge_run1.{json,md}`, `run2...` | LLM judge (0.875 / 0.825) |
| `heldout_v2_retrieval.{json,md}` | retrieval matrix on v2 (pre-correction questions; see caveat) |
| `refusal_calibration_v2final_run1.{json,md}`, `run2...` | risk–coverage on the final runs |
| `heldout_v2_answers_baseline_{lexical,hybrid}.json` | original MiniLM agent on the same v2 questions |
| `heldout_v2_judge_baseline_{lexical,hybrid}.{json,md}` | baseline judge: 0.800 lexical / 0.675 hybrid |
| `ablation_v2_V0..V4*.json`, `ablation_v2_2026-12-06.md` | five-config component ablation on v2 (judge 0.500 → 0.900) |
| `heldout_v2_final_2026-12-06.md` | final report: numbers, baseline comparison, failures, reproduction |

## Development: held-out v1 (2026-12-05)

| File | What it is |
| --- | --- |
| `heldout_v1_retrieval.{json,md}` | article/chunk/window × lexical/dense/hybrid matrix on `data/heldout_v1.jsonl` |
| `heldout_v1_by_difficulty.md` | the same runs split into normal / hard / adversarial |
| `heldout_v1_rrf.json`† | article + window RRF on the held-out set (R@5 0.483) |
| `heldout_v1_answers_hybrid.json`† | first answer run, before the verbatim-quote prompt (kept for the before/after comparison) |
| `heldout_v1_answers_scored.{json,md}` | scoring of that first run (citation support 0.036) |
| `heldout_v1_answers_hybrid_v2.json` | final hybrid + agent run |
| `heldout_v1_answers_v2_scored.{json,md}` | final answer scoring (support 0.657) |
| `heldout_v1_answers_fixed.json`†, `_fixed_scored.*` | hybrid retrieval without agent decisions |
| `heldout_v1_answers_lexical.json`†, `_lexical_scored.*` | lexical retrieval + agent, the strongest answer configuration |
| `heldout_v1_judge_{hybrid,fixed,lexical}.{json,md}` | DeepSeek judge against reference answers |
| `refusal_calibration_v2.{json,md}` | sufficiency thresholds and risk–coverage curve |
| `heldout_v1_human_review.csv` | human scoring template (1–5 correctness, citation yes/no); **not filled yet** |
| `答案级与拒答评测_2026-12-05.md` | narrative summary of the answer-level fixes and adversarial cases |

## Step 1–4 development runs (2026-12-06, held-out v1 = dev set)

| File | What it is |
| --- | --- |
| `heldout_v1_answers_step1.json`† | lexical + top_k 10 + packed evidence answers |
| `heldout_v1_answers_step1_scored.{json,md}` | answer-level scoring of that run |
| `heldout_v1_judge_step1.{json,md}` | LLM judge (0.775 accuracy) |
| `refusal_calibration_step1.{json,md}` | risk–coverage after Step 1 |
| `step1_improvement_2026-12-06.md` | before/after report and remaining failures |
| `heldout_v1_answers_step3b.json`† | lexical + query planning (multi-entity aware) |
| `heldout_v1_answers_step3b_scored.{json,md}` | scoring of the step 3b run |
| `heldout_v1_judge_step3b.{json,md}` | LLM judge (0.825 accuracy) |
| `refusal_calibration_step3b.{json,md}` | risk–coverage after step 3b |
| `step3_query_planning_2026-12-06.md` | query planning report and version-conflict failures |
| `heldout_v1_answers_step4.json`† | step 4: version-aware evidence and conflict prompt |
| `heldout_v1_answers_step4_scored.{json,md}` | scoring of the step 4 run |
| `heldout_v1_judge_step4.{json,md}` | LLM judge (0.900 accuracy) |
| `refusal_calibration_step4.{json,md}` | risk–coverage after step 4 |
| `step4_version_conflicts_2026-12-06.md` | version dedupe, conflict prompt and stability caveat |

## Development diagnostics (not held-out scores)

| File | What it is |
| --- | --- |
| `ISA407_检索评测报告_2026-12-03.md` | 18-question dev matrix after switching to bge |
| `ISA407_向量检索优化测评报告_2026-12-04.md` | query prefix, cross-encoder rerank and article+window RRF experiments |
| `retrieval_matrix_bge.{json,md}` | raw data behind the 2026-12-03 report |

The development question file (`test_locked.jsonl`) is not redistributed with the
repository because it was written from the private corpus; the reports record its
SHA-256 and reproduce commands.

## Archived 2026-12-07 (moved out, not deleted)

These files were moved to `Desktop\_ISA407_废案_2026-12-07\results\` to keep the
submission lean. Everything numeric that the reports rely on (scored files, judges,
retrieval matrices, reports) is still in this directory; the raw dumps below can be
regenerated with the commands in `README.md`.

- ablation_v2_V0.json – ablation_v2_V4.json (5 raw ablation dumps)
- heldout_v1_answers_{fixed,hybrid,lexical,step1,step3,step3b,step4}.json
- heldout_v1_rrf.json
- heldout_v2_answers_{run1,run2}.json
- heldout_v2_answers_baseline_{lexical,hybrid}.json
- heldout_v1_answers_fixed_scored.json, heldout_v1_judge_fixed.{json,md}
- refusal_calibration_step3b.{json,md}, refusal_calibration_step4.{json,md}
- human_review_R1_blank.xlsx, human_review_R1_可答题.csv
- questionnaire_packet.html (superseded by the Tally form)

Source and tests are untouched.

## Questionnaire (2026-12-07)

| File | What it is |
| --- | --- |
| `questionnaire_ratings_2026-12-07.csv` | anonymised long format: one row per participant (P01-P14) x group, with Q1 score, Q2 choice, Q3 reasons, and the V4 advantage after applying the A/B mapping |
| `questionnaire_descriptive_2026-12-07.md` | descriptive summary: per-participant V4 advantage (mean +0.36, 95% CI 0.04-0.66), per-group medians, Q1 distribution, Q3 frequencies |
| `questionnaire_analysis_2026-12-07.md` / `.json` | inferential analysis: exact Wilcoxon p = 0.049, sign test 0.057, position check 0.94, Q2 binomial, Q1-Q2 agreement |
| `figures/questionnaire_advantage_by_group.png` | group means with 95% bootstrap CIs |
| `figures/judge_v0_v4.png` | answer correctness: V0 vs the two V4 runs |
| `figures/retrieval_recall_at5.png` | R@5 for lexical / hybrid / dense on v3 |
| `figures/ablation_dev_v2.png` | component ablation on the development set |
| `tools/analyze_questionnaire.py` | reshapes the raw Tally export into the anonymised ratings table |
| `tools/questionnaire_stats.py` | the statistical analysis and the figure |
