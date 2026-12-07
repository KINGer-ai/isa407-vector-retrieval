# Step 1 改进结果（2026-12-06，dev 集 = heldout v1）

> 这不是最终留出分数。heldout v1 已用于开发，最终数字需要在**重新冻结的 v2** 上重跑。

## 改了什么

1. **证据打包**：每篇命中带 2–5 段正文（3000 字符，按查询词覆盖度排序）；qa 前 5 篇给满额，6–10 篇各 1200 字符。
2. **检索配置**：默认 lexical，top_k 从 6 提到 10。
3. **引文核对**：只认紧邻 `「…」[n]` 的引文；没有紧邻引文的 citation 记为 informational，不再误配上一句的引文。
4. **状态判定**：确定性 span 核对优先，模型核对降为辅助信号；span 全支持才标 `answered`。
5. **标题参与核对**：答案可以引用标题/日期，不再被判 unsupported（001 的假阴性就来自这里）。

## 主结果（30 题，20 可答）

| 指标 | 旧 hybrid v2 | 旧 lexical | **新 lexical + Step 1** |
| --- | ---: | ---: | ---: |
| LLM judge 准确率 | 0.525 | 0.575 | **0.775** |
| 引文支撑率 | 0.657 | 0.674 | **0.943** |
| 完全支撑答案 | 12 | 14 | **15 / 23 有引文** |
| 答案 F1（字符二元组，含引文，代理） | 0.190 | 0.208 | 0.239 |
| 动作准确率 | 0.767 | 0.767 | **0.800** |
| 应拒答题拒答率 | 1.00 | 1.00 | 1.00 |
| 校准（阈值/覆盖/风险） | 0.725 / 0.467 / 0.143 | - | 0.6125 / 0.700 / 0.190 |

分题型（judge）：factual **1.000**（8/8），paraphrase 0.667（4/6），multi_doc 0.583（3.5/6）。

## 逐题变化（vs 旧 hybrid）

| 题 | 旧 | 新 | 原因 |
| --- | --- | --- | --- |
| 003 金融数学主任 | incorrect | **correct** | 打包后看到"曹弋博士"所在段落 |
| 005 开学典礼地点 | incorrect | **correct** | top_k 10 把第 9 名的金标纳入 |
| 007 CASA 会议日期 | incorrect | **correct** | 打包后看到"2026年8月20日" |
| 010 校友大会主题 | incorrect | **correct** | 打包后看到"智汇归航 创见未来" |
| 018 多文档合计 | partial | **correct** | 证据更全，正确给出 46.2% |
| 016 35万/35.2w | partial | partial | 仍未说明口径差异（Step 4） |
| 019 三地校友会 | incorrect | partial | 只召回浙江，福建/四川文章未进 top-10（Step 3 查询分解） |

## 仍失败的三类

- **009 / 013 / 017**：检索没召回（金标在第 39 / >50 / 33 名），需要查询扩展与同义改写（Step 3）。
- **015 / 016**：同题多版本数值冲突不说明（Step 4）。
- **019**：multi_doc 需要按实体拆子查询（Step 3）。

## 成本与延迟

- 每题约 1.3–1.8 万 tokens（打包后），单题 3–5 秒；30 题一轮约几块钱。
- 打包使证据从 ~1.2k 字符提升到 ~2.1 万字符/题，这是本轮收益的主要来源。

## 复现

```powershell
python -m src.cli evaluate-answers --db data/corpus.db --questions data/heldout_v1.jsonl \
  --mode lexical --out results/heldout_v1_answers_step1.json
python -m tools.eval_answers --run results/heldout_v1_answers_step1.json \
  --out results/heldout_v1_answers_step1_scored.json --md results/heldout_v1_answers_step1_scored.md
python -m tools.llm_judge_answers --run results/heldout_v1_answers_step1.json \
  --out results/heldout_v1_judge_step1.json --md results/heldout_v1_judge_step1.md
python -m tools.refusal_calibration --run results/heldout_v1_answers_step1.json \
  --out results/refusal_calibration_step1.json --md results/refusal_calibration_step1.md
```
