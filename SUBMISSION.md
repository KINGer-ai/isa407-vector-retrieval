# Submission map (ISA 407, Option 2)

This repository is the code and evidence package for the source-grounded Q&A
assistant over the XJTLU WeChat archives. It is organised against the course
submission checklist.

## Checklist

| Requirement | Where |
| --- | --- |
| `prompts.md` — all AI usage, English | [prompts.md](prompts.md) (runtime templates + 27 development instructions) |
| Code | `src/`, `vector_cli.py`, `tools/` |
| Data and artefacts | held-out questions and reference answers in `data/heldout_v*.jsonl`; corpus and vector indexes are **not** in git (see below) |
| Evaluations | `results/` — answer scores, judges, retrieval matrices, refusal calibration, human review |
| Analysis scripts | `tools/eval_answers.py`, `tools/eval_retrieval.py`, `tools/llm_judge_answers.py`, `tools/refusal_calibration.py`, `tools/verify_heldout.py` |
| README with contributions | [README.md](README.md) |
| Slides (`.pptx`) | `ISA407_Group_Presentation.pptx` (15 slides: 12 main + 3 appendix, speaker notes included) |
| Individual report | submitted separately on the Learning Mall |

## What is not in git

The corpus database (`data/corpus.db`, 1.4 GB) and the vector indexes
(`data/vectors/`, `data/chunk_vectors/`, `data/window_vectors/`, ~3 GB) exceed
GitHub limits, so they are distributed through the cloud-storage link in
`DATA_LINK.md` (allowed by the course for large data); `data/DATA_MANIFEST.md`
lists each file with its SHA-256. Article text must not be redistributed. In
`results/*answers*.json` the evidence passages are stored as hashes
(`text_sha256`) rather than text. The retrieval code rebuilds the indexes from the
private article snapshot; the frozen question files and their hashes are tracked.

```powershell
python -m tools.verify_heldout      # checks data/heldout_v*.jsonl against *.sha256
```

## Final numbers

Held-out v3, 30 questions, two runs: judge 0.750 / 0.750; citation support
0.865 / 0.889; refusal on unanswerable 0.80 / 0.60. Details in
`results/heldout_v3_final_2026-12-06.md`.

## Questionnaire

The user study runs on Tally (form `RW0d8Q`); the analysis plan is
`docs/questionnaire_analysis_plan_2026-12-06.md`. The anonymised ratings and the
descriptive summary are committed: `results/questionnaire_ratings_2026-12-07.csv`
and `results/questionnaire_descriptive_2026-12-07.md` (16 participants, 96 ratings;
mean V4 advantage +0.31, 95% CI 0.00-0.59, exact Wilcoxon p = 0.049). Raw submissions are not committed.
