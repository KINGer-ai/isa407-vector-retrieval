# Step 4 结果：版本/日期冲突处理（2026-12-06，dev 集）

> dev = heldout v1。最终分数仍需在重新冻结的 v2 上重跑。

## 改了什么

1. **命中项带账号**：检索结果新增 `account`，证据头显示 `标题 · 账号 (日期)`。
2. **同题版本聚合**（`retrieval.dedupe_versions`）：
   - 标题规范化：去掉"重要发布 |"等前缀、标点和空格，**保留年份并前置**，避免把 2025 与 2026 版合并；
   - 同一标题、发布日期相差 ≤120 天的命中视为同题转载，保留**最早发布**的一篇为正文，其余写入 `versions`；
   - 证据里追加一行"同题其他版本：日期 账号；…"，让模型看见版本差异。
3. **作答提示词加冲突规则**：同题多版本要列账号和日期并说明采用哪版；不同数字（90/93、35万/35.2w）要并列说明范围，不得声称一致；日期差用证据里的日期算。

## 主结果（30 题，20 可答）

| 指标 | Step 1 | Step 3b | **Step 4** |
| --- | ---: | ---: | ---: |
| LLM judge 准确率 | 0.775 | 0.825 | **0.900** |
| 引文支撑率 | 0.943 | 0.949 | **0.952** |
| 动作准确率 | 0.800 | 0.833 | 0.833 |
| factual / paraphrase / multi_doc | 1.000 / 0.667 / 0.583 | 1.000 / 1.000 / 0.417 | **1.000 / 1.000 / 0.667** |
| 校准（覆盖/风险） | 0.700/0.190 | 1.000/0.200 | 1.000/**0.167** |

## 逐题变化（相对 Step 3b）

| 题 | Step 3b | Step 4 | 说明 |
| --- | --- | --- | --- |
| 015 90 vs 93 | partial | **correct** | 两个口径都列出并说明适用范围 |
| 020 两版图书馆报告 | incorrect | **correct** | 用标注日期算出 370 天 |
| 016 35万 vs 35.2w | incorrect | partial | 提到 35.2 万，但仍未确认两篇一致 |
| 017 招生简章相差 | incorrect | incorrect（366） | 本次运行没取到 2024-10-16 版本，回落到 10-21 |
| 019 三地校友会 | correct | partial | 本次规划器漏了浙江子查询 |

## 稳定性说明（重要）

同一套代码、同一批题，017 与 019 在两次运行间会翻转（017：371 ↔ 366；019：correct ↔ partial），原因是查询规划器是 LLM，子查询措辞每次不同。judge 本身也有 ±0.05 波动。

结论：0.90 是单次运行值，应理解为 **0.85–0.90** 区间。冻结 v2 后建议同一配置跑 2–3 次取平均，并在报告里给出范围，而不是单点数字。

## 复现

```powershell
python -m src.cli evaluate-answers --db data/corpus.db --questions data/heldout_v1.jsonl \
  --mode lexical --out results/heldout_v1_answers_step4.json
python -m tools.eval_answers --run results/heldout_v1_answers_step4.json \
  --out results/heldout_v1_answers_step4_scored.json --md results/heldout_v1_answers_step4_scored.md
python -m tools.llm_judge_answers --run results/heldout_v1_answers_step4.json \
  --out results/heldout_v1_judge_step4.json --md results/heldout_v1_judge_step4.md
```
