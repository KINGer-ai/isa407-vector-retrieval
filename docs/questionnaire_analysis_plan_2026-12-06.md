# Analysis Plan: 6-Group Answer-Quality Questionnaire (RW0d8Q)

Date: 2026-12-06. Status: form live, no responses yet. This plan is written before data collection so the primary outcome and exclusions are fixed in advance.

## 1. Design and unit of analysis

- Each respondent sees **all six groups** (P1–P6), one group per page: one question, answer A, answer B, Q1 (five-point comparison), Q2 (citation verifiability), Q3 (multi-select reasons).
- **Unit of analysis:** one participant × one group = one rating. Each participant contributes **six ratings**.
- The six ratings from the same person are **not independent**. Do not analyse the 6×N ratings as if they were N independent observations.
- There is no participant ID field in the form; use the Tally **Submission ID** as the participant identifier and the **Respondent ID** (if exported) only to detect repeated submissions from the same browser.

## 2. Export and reshape

1. Export the Tally CSV unchanged; record its SHA-256 and submission count.
2. Check that there are 6 groups × 3 questions = **18 item columns**, plus consent and timestamps.
3. Q3 may export as one comma-separated cell per group or as one column per option. Inspect the first export and normalise to a list of selected reasons.
4. Reshape wide → long: one row per **participant × group**, with columns:

```
participant_id, group, q1_text, q1_score, q2_choice, q3_reasons, submitted_at
```

5. Attach the researcher-only A/B mapping (Section 3). The participant-facing form never shows which system is A or B.

## 3. A/B-to-system mapping (researcher only)

The displayed A/B answers match the stored V0/V4 outputs. Fix this mapping before analysis and keep it in a separate researcher file:

| Group | Question | A | B |
| --- | --- | --- | --- |
| P1 | v3-001 alumni email freeze date | **V4** | V0 |
| P2 | v3-004 spring job fair date | V0 | **V4** |
| P3 | v3-016 regulation date gap | **V4** | V0 |
| P4 | v3-018 employer counts | V0 | **V4** |
| P5 | v3-021 ambiguous email freeze | **V4** | V0 |
| P6 | v3-026 2028 livestream | V0 | **V4** |

A always appears first. The mapping alternates 3/3 across groups, so position and system are balanced across the questionnaire but confounded within any single group. Include position as a covariate and report the limitation.

## 4. Coding

### Q1: overall comparison

| Response | Score | Preferred answer |
| --- | ---: | --- |
| 1 = A much better | 1 | A |
| 2 = A slightly better | 2 | A |
| 3 = about the same | 3 | tie |
| 4 = B slightly better | 4 | B |
| 5 = B much better | 5 | B |

Define the **V4 advantage** for each rating:

- if A is V4: `advantage = 3 − Q1`
- if B is V4: `advantage = Q1 − 3`

Range −2…+2; positive means V4 preferred.

### Q2: citation verifiability

Map `A` / `B` / `差不多` to the system using the same table. Code V4 = 1, V0 = 0, tie = 0.5 for a per-participant share.

### Q3: reasons

Normalise multi-select responses to a set of five reason codes plus free-text "other". Do not treat the five options as a scale; they are independent reasons. Count how often each reason is selected **within the side the participant preferred** (A, B, or tie).

## 5. Cleaning rules (pre-specified)

| Rule | Action |
| --- | --- |
| Consent is not "同意并继续" | exclude |
| Missing Q1 or Q2 in any group | exclude the participant from the primary model; report how many |
| Same Q1 value in all six groups (straight-lining) | keep in primary; run a sensitivity analysis excluding them |
| Q1 and Q2 point to opposite answers | keep; count as an inconsistency; report the rate |
| Duplicate submission from the same Respondent ID within a short window | keep the first complete one; document |
| Completion time < 2 minutes (if timestamps allow) | sensitivity exclusion, not primary |
| Q3 empty | keep; Q3 is optional |

Record every exclusion in a cleaning ledger with participant IDs removed.

## 6. Descriptive analysis by group

For each P1–P6:

- n, Q1 median and IQR, full distribution (1–5), mean V4 advantage;
- Q2 counts (V4 / V0 / tie);
- Q3 reason counts and top reason;
- a short note on what the group tests (answerable vs refusal-appropriate).

Groups differ in what "better" means:

- **Answerable:** P1, P4, P5.
- **Refusal-appropriate:** P2, P3, P6 (one or both systems refuse).

Report these two strata separately; do not pool them into one "quality" mean without stratification.

## 7. Primary analysis

### Primary outcome

**Per-participant mean V4 advantage across the six groups.** This respects the within-subject design and gives one number per participant.

- Test against 0 with a two-sided **Wilcoxon signed-rank test** (n = number of participants).
- Report the mean, median, 95% bootstrap CI (resample participants, 10,000 draws), and the number of participants with a positive mean.
- If n < 8, report descriptives and CI only; do not present p-values as evidence.

### Mixed-effects model (secondary / confirmatory)

With enough participants (n ≥ 10), fit a linear mixed model:

```
advantage ~ system + position + (1 | participant) + (1 | group)
```

- `system` = V4 vs V0; `position` = A vs B; random intercepts for participant and group.
- Report the V4 coefficient in points, 95% CI, and the participant ICC.
- Because each group has only one system-position combination, the group random effect and the system effect are only weakly separable; report the model as supportive, not definitive.
- Sensitivity: group fixed effects instead of random intercepts; ordinal model (`clmm`) with the same terms.

## 8. Secondary analyses

### Q2 citation verifiability

- Per participant: share of decided Q2 choices that favour V4 (V4 = 1, V0 = 0, tie = 0.5, denominator = 6).
- Test the share against 0.5 with a Wilcoxon signed-rank test; report mean, median, CI.
- Per group: counts and a stacked bar chart.
- Do not pool Q2 with Q1 into a single "quality" score; they measure different things.

### Q1–Q2 consistency

- Cross-tabulate Q1 category (A / tie / B) with Q2 choice (A / same / B).
- Report the agreement rate and the specific inconsistent rows. This is a data-quality indicator, not an outcome.

### Q3 reasons

- Count reason selections by preferred side and by group.
- Compare reason profiles between V4-preferred and V0-preferred ratings (descriptive; Fisher exact only if counts allow).
- Code "other" free text into 2–4 themes; keep 1–2 exemplar quotes; do not report percentages on tiny cells.

## 9. Position, order, and confounding

- A always appears first; Q1's scale runs from A-better to B-better.
- The mapping alternates, so across the six groups each system appears in position A three times and position B three times. This partially separates position from system, but within a group they are still confounded.
- Include `position` in the mixed model and report the position coefficient.
- If a mirror form (A/B swapped) is ever distributed, analyse it as a separate form with `6 − Q1` and pool by participant; otherwise state the limitation.

## 10. Sample size and power

- Target: **12–15 participants** (72–90 ratings).
- With n = 12 participants, a paired Wilcoxon test has reasonable power only for large effects (roughly |d| ≥ 0.8); report the CI and treat small effects as inconclusive.
- With n < 8, the study is a pilot: report per-group descriptives, the direction of preference, and limitations; no significance claims.
- Do not add participants after looking at the results without recording that decision.

## 11. Reporting checklist

1. Participant flow: started, consented, completed all six groups, excluded (with reasons).
2. Per-group table: n, Q1 median/IQR, distribution, Q2 counts, top reasons.
3. System-level table: V4 / V0 / tie counts for Q1 and Q2; mean V4 advantage with CI.
4. Primary test and mixed-model coefficient with CI.
5. Q3 reason table and 1–2 quotes.
6. Limitations: within-subject design, A-first position, six groups are not a random sample of questions, small n, no demographics, self-selection.
7. English paragraph for the report.

## 12. Common pitfalls to avoid

- Treating 6×N ratings as N independent observations.
- Reporting a raw mean Q1 close to 3 as "no difference" without mapping A/B (the scale is positional, not system-level).
- Pooling answerable and refusal-appropriate groups into one mean.
- Reporting per-group p-values without correction and without enough n.
- Treating "citation easier to check" as the same construct as "overall better".
- Ignoring that P3's V4 answer is numerically wrong (373 vs 375 days) when interpreting preference.

## 13. Execution order when the first export arrives

1. Save the raw CSV; compute SHA-256; count rows.
2. Validate the 18 item columns and consent filter.
3. Reshape long; attach mapping; write `questionnaire_tidy.csv`.
4. Produce the cleaning ledger.
5. Per-group descriptives and figures.
6. Primary V4-advantage test and mixed model.
7. Q2/Q3 analyses.
8. Write the English results section and update the report.
