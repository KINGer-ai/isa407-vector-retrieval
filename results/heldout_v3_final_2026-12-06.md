# held-out v3 最终评测（2026-12-06）

## 冻结

- `data/heldout_v3.jsonl`，30 题（8 factual / 6 paraphrase / 6 multi_doc / 5 ambiguous / 5 unanswerable）
- SHA-256：`4a6e572ccb40d730aeb7e56720c7149058f146f8f87f277d2005e889a727d0d0`（2026-12-07 按恢复后的文件重算；冻结时的旧值与内容核对见 `data/HELDOUT_INTEGRITY.md`）
- 与 v1/v2 无重复题；证据 span 逐条核对命中。

## 公平对比（同一语料 / bge 索引 / DeepSeek / 30 题）

| 系统 | Judge | 引文支撑 | 完全支撑 | 动作准确率 | 拒答率 | tokens/题 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| V0 向量基线（dense top5，单段） | 0.450 | 0.888 | 13/30 | 0.667 | 0.00 | 2,545 |
| V4 最终版 run 1 | 0.750 | 0.865 | 15/30 | 0.800 | 0.80 | 12,993 |
| V4 最终版 run 2 | 0.750 | 0.889 | 15/30 | 0.767 | 0.60 | 12,642 |

分题型（V4 两次）：factual 0.875 / 0.812，paraphrase 0.833 / 0.833，multi_doc 0.500 / 0.583。

## 检索（v3，20 道可答）

| 配置 | R@5 | R@10 | R@20 | MRR@5 | NDCG@5 | 中位延迟 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| lexical | **0.750** | 0.800 | 0.825 | 0.643 | 0.640 | 509 ms |
| article hybrid | 0.750 | 0.775 | 0.825 | 0.567 | 0.593 | 1469 ms |
| article dense | 0.575 | 0.650 | 0.700 | 0.479 | 0.490 | 620 ms |

chunk/window 索引在 v2 上已测得更差（R@5 0.20/0.15），v3 只复测 article 级。

## 仍失败的点

- **v3-016**：2025/2026 章程相差，模型用 2026-05-21 转载版算出 373，参考 375（版本冲突）。
- **multi_doc 的 partial**：019（2025 邮箱升级事实不完整）、020（多日期混入）、018（IBSS 49 家缺失）、015（2024 日期缺失）——都是"证据里有，但没合并全"。
- **ambiguous 0/5 澄清**：021–025 全部直接作答，没有先反问。
- **unanswerable 1/5 误答**：v3-030（2027 邮箱冻结）被答了，其余 4 题拒答正确。

## 与 v2 的关系

v2（dev）上最终版是 0.850；v3（全新留出集）是 **0.750**，两次运行一致。差距来自：v2 已被用于调参、v3 的 multi_doc 更难、且 v3 的 ambiguous 设计更严格（要求澄清）。报告里应把 **0.750** 作为最终数字，0.850 只作为开发集记录。

## 人工复核（R1，作者自评，2026-12-06）

- 范围：20 道可答题（V4）；评审人 R1 为作者本人，**不是独立标注者**。
- 结果：均值 **4.50/5**；**16/20（0.80）** 判为正确；与 LLM judge 类别完全一致 **14/20（0.70）**。
- 三条经作者确认的录入修正：v3-008 5→2（未回答博士折扣）、v3-010 5→3（多场次后反问，仅一场对应）、v3-016 4→2（373 vs 375）；原文、修正值与理由见 `results/human_review_R1_final_2026-12-06.xlsx` 的 `4_修正记录` 页。
- 剩余分歧：002/011/015/019/020 人工 5、judge partial（人工认可“分版本/分场次完整回答”，judge 扣“混入冲突信息”）；008 人工 2、judge partial（诚实但未答博士问题）。
- 10 道 ambiguous/unanswerable：行为合适性 **10/10 为 5**；注意与自动指标 **explicit clarify 0/5** 的区别——人工 rubric 允许“分情况完整回答”算合适。
- 引用抽查：已填 **4/4 为 yes**（003×2、004×2），其余 6 条未填；引用指标仍用确定性检查器 **0.865–0.889**。
- 限制：单评审、作者自评、无 inter-annotator agreement；对“分版本完整回答”偏宽松。

## 复现

```powershell
python -m src.cli evaluate-answers --db data/corpus.db --questions data/heldout_v3.jsonl \
  --mode lexical --out results/heldout_v3_answers_V4.json
python -m tools.llm_judge_answers --run results/heldout_v3_answers_V4.json \
  --out results/heldout_v3_judge_V4.json --md results/heldout_v3_judge_V4.md
python -m tools.eval_retrieval --db data/corpus.db --questions data/heldout_v3.jsonl \
  --indexes article --modes lexical,dense,hybrid --ks 5,10,20
```
