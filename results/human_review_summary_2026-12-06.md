# Human review summary (R1, author verification)

Date: 2026-12-06. Reviewer: R1 (author, not an independent annotator).
Scope: 20 answerable v3 items (factual / paraphrase / multi_doc), system V4.
Reference: held-out v3 reference answers; LLM judge verdicts from results/heldout_v3_judge_V4.json.

## Corrections applied

Three entries were re-scored after the author confirmed they were entry errors; original values and reasons are recorded in sheet 4_修正记录 of results/human_review_R1_final_2026-12-06.xlsx.

| qid | old | new | reason |
| --- | ---: | ---: | --- |
| v3-008 | 5 | 2 | Answer says the 20% discount is for master's programs and gives no PhD figure. |
| v3-010 | 5 | 3 | Lists several sessions and asks which one; only one matches the reference 20:00. |
| v3-016 | 4 | 2 | Uses 2026-05-21 and computes 373; reference is 375 (2026-05-23). |

The ten behaviour scores were moved from the reviewer column back to the behaviour column; all are 5.

## Answerable results

| Metric | Value |
| --- | --- |
| n | 20 |
| Score distribution | 5 x 16, 3 x 2, 2 x 2 |
| Mean | 4.50 / 5 |
| >= 4 (correct) | 16 / 20 = 0.80 |
| Exact category agreement with LLM judge | 14 / 20 = 0.70 |

Confusion matrix (human rows, judge columns):

| human vs judge | correct | partial | incorrect |
| --- | ---: | ---: | ---: |
| correct | 11 | 5 | 0 |
| partial | 0 | 2 | 0 |
| incorrect | 0 | 1 | 1 |

## Remaining disagreements

Human 5, judge partial: v3-002, v3-011, v3-015, v3-019, v3-020.
These answers include the reference fact but also list other sessions/versions; the human rewards qualified completeness, the judge penalises extra or conflicting detail.

Human 2, judge partial: v3-008.
The answer is honest about the scope but does not answer the PhD question.

## Behaviour (ambiguous + unanswerable)

All 10 items were rated 5 for behaviour appropriateness: the ambiguous items give qualified, multi-case answers, and the unanswerable items refuse without fabricating.
Note the distinction: automatic action labels record explicit clarification 0/5; the human rubric allowed a qualified multi-case answer to count as appropriate.

## Citation spot-check

4 of 10 checks were filled (v3-003 x2, v3-004 x2), all yes. The remaining 6 (v3-007 x2, v3-018 x2, v3-021 x2) were left blank.
For the report, use the deterministic span checker (support 0.865-0.889) as the citation metric; describe the human spot-check as a small, incomplete check (4/4 verified).

## Limitations

- Single reviewer (the author), not independent; no inter-annotator agreement.
- Leniency toward qualified multi-version answers; the judge is stricter.
- Rubric separates correctness from helpfulness only informally.
- The AI-assisted pre-annotation file is no longer available, so no human-vs-AI kappa is reported.
