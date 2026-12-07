# Step 3 结果：查询改写与多实体分解（2026-12-06，dev 集）

> dev = heldout v1。最终分数仍需在重新冻结的 v2 上重跑。

## 改了什么

1. **查询规划器**（`src/query.py`）：作答前先让模型输出 1–5 条短关键词查询：
   - 同义改写（国际学生/国际新生、开学典礼/开学）；
   - 官方全名（2026西交利物浦大学硕士研究生招生简章）；
   - 多实体题按实体拆子查询（浙江/福建/四川校友联络处 迎新送新）。
2. **多实体标记**：规划器返回 `multi=true` 时，只用子查询、保留 12 个证据位；否则保留原问题 + 改写，top_k=10。
3. **合并策略**：不再用 RRF 把子查询结果平均掉，改为按"任一列表中的最好名次"排序并去重（`query.merge`）。

## 主结果（30 题，20 可答）

| 指标 | Step 1（无扩展） | **Step 3b（扩展）** |
| --- | ---: | ---: |
| LLM judge 准确率 | 0.775 | **0.825** |
| 引文支撑率 | 0.943 | **0.949** |
| 完全支撑 | 15 | 15 |
| 动作准确率 | 0.800 | **0.833** |
| 应拒答题拒答率 | 1.00 | 1.00 |
| 分题型 judge | factual 1.000 / para 0.667 / multi 0.583 | factual **1.000** / para **1.000** / multi 0.417 |

整轮约 41 万 tokens（含规划调用），单题约 13.7k。

## 逐题变化（相对 Step 1）

| 题 | Step 1 | Step 3b | 说明 |
| --- | --- | --- | --- |
| 009 国际学生规模 | incorrect | **correct** | 同义改写命中"国际新生"文章 |
| 013 开学典礼日期 | incorrect | **correct** | "2026 开学典礼" 进入前 12 |
| 019 三地校友会 | partial | **correct** | 三省子查询合并，杭州/福州/成都齐全 |
| 015 90 vs 93 | correct | partial | 两个口径都提到，但没说明适用范围，judge 判 partial |
| 020 两版图书馆报告相隔 | correct | incorrect | 扩展带入了别的年份版本，算成 371 天（参考 370） |
| 003 / 017 | 003 correct / 017 incorrect | 003 correct / 017 incorrect | 003 用 multi=false 保住原查询；017 仍是版本冲突 |

## 仍失败的 4 题：全部是"同题多版本"

- **015**：90 与 93 两个口径，未说明各自适用范围；
- **016**：35 万 vs 35.2w，称两篇一致；
- **017**：2025 版招生简章有多个账号转载、日期不同（2024-10-16 / 10-21），模型选错版本，算出 366 天；
- **020**：两版图书馆报告，扩展后混入其他年份版本，算成 371 天。

这四题不是检索召回问题，而是**版本/日期消歧**问题，留给 Step 4：按标题聚合版本、优先官方账号（西浦研究生院/西浦招生）、在证据里并列"版本-账号-日期"小表。

## 取舍说明

中间版本（Step 3）曾达到 judge 0.85，但它对任何 ≥3 条查询都丢弃原问题，导致 003 从 correct 掉回 incorrect。最终版加 `multi` 标记，只在真正的多实体题上丢弃原问题，factual/paraphrase 恢复满分，multi_doc 仍受版本冲突拖累。

## 复现

```powershell
python -m src.cli evaluate-answers --db data/corpus.db --questions data/heldout_v1.jsonl \
  --mode lexical --out results/heldout_v1_answers_step3b.json
python -m tools.eval_answers --run results/heldout_v1_answers_step3b.json \
  --out results/heldout_v1_answers_step3b_scored.json --md results/heldout_v1_answers_step3b_scored.md
python -m tools.llm_judge_answers --run results/heldout_v1_answers_step3b.json \
  --out results/heldout_v1_judge_step3b.json --md results/heldout_v1_judge_step3b.md
```
