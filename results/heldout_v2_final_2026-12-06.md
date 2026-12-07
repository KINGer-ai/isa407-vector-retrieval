# held-out v2 最终评测（2026-12-06）

## 冻结

- 文件：`data/heldout_v2.jsonl`，30 题（8 factual / 6 paraphrase / 6 multi_doc / 5 ambiguous / 5 unanswerable）
- SHA-256：`8fab329252115ceaa4564c8107add7a22a5e0d696a327d04d9070b2367619041`（2026-12-07 重算；冻结时的旧值为 `c67658d4...`，原因见 `data/HELDOUT_INTEGRITY.md`）
- 说明：v2 首次冻结（`fd2239fa...`）后发现 005/017/018 三题的参考答案依赖某个转载版本，属于标注歧义；在**正式报分前**改为无歧义问法并重新冻结为 v2.1。005/017/018 之外题目与答案未变。

## 配置

lexical 检索（top_k 10）+ 查询改写/多实体分解 + 多段证据打包（前 5 篇 3000 字符）+ 同题版本聚合 + 引文紧邻核对；DeepSeek `deepseek-chat`，temperature 0。

## 检索（20 道可答，重复感知召回）

| First stage | R@5 | R@10 | R@20 | MRR@5 | NDCG@5 | Median latency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| lexical (FTS5 trigram, BM25) | **0.675** | 0.700 | 0.800 | 0.517 | 0.540 | 745 ms |
| article dense (bge) | 0.400 | 0.525 | 0.625 | 0.264 | 0.290 | 1500 ms |
| article hybrid | 0.625 | 0.650 | 0.750 | 0.613 | 0.591 | 3360 ms |
| chunk dense | 0.200 | 0.425 | 0.500 | 0.089 | 0.116 | 133 ms |
| chunk hybrid | 0.625 | 0.650 | 0.725 | 0.447 | 0.478 | 1534 ms |
| window dense | 0.150 | 0.400 | 0.475 | 0.079 | 0.097 | 138 ms |
| window hybrid | 0.600 | 0.650 | 0.725 | 0.435 | 0.466 | 1537 ms |

在最终冻结的 v2.1 上重跑；lexical 仍是最强一档。

## 答案级（20 道可答）

| 指标 | Run 1 | Run 2 | 均值 / 区间 |
| --- | ---: | ---: | ---: |
| LLM judge 准确率 | 0.875 | 0.825 | **0.850（0.825–0.875）** |
| 引文支撑率 | 0.956 | 0.905 | 0.931 |
| 完全支撑 | 10 | 11 | 10.5 / 30 |
| 动作准确率 | 0.767 | 0.767 | 0.767 |
| 应拒答题拒答率 | 0.80 | 1.00 | 0.90 |
| 答案 F1（代理） | 0.194 | 0.186 | 0.190 |

分题型（两次运行）：factual 1.000 / 0.875，paraphrase 0.667 / 0.750，multi_doc 0.917 / 0.833。

## 原始 MiniLM agent 对照（同一批 v2 题）

对照版本是项目最初的实现：MiniLM 384 维文章索引、top_k 5、没有「」逐字引文要求、没有 span 核对（`E:\ISA407-check\project`）。每个配置跑 1 次。

| 系统 | Judge | 完全支撑 | 无引文答案 | 动作准确率 | 拒答率 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原始 MiniLM + lexical | 0.800 | 1/30 | 21 | 0.800 | 0.80 |
| 原始 MiniLM + hybrid | 0.675 | 2/30 | 17 | 0.733 | 0.80 |
| **最终系统** | **0.850** | **10.5/30** | **2** | 0.767 | 0.90 |

读法：原始 agent 的答案内容并不差（lexical 0.80），但 21/30 的答案**没有可核对的引文**，确定性检查无法验证；最终系统只多 0.05 的内容分，却把"无引文"从 21 降到 2、完全支撑从 1 提到 10.5。相对原始 hybrid 配置则是 +0.175。

## 仍失败的题（两次运行）

| 题 | 现象 | 根因 |
| --- | --- | --- |
| v2-002 / v2-010 | 2024 开放日报名截止（4月14日），一次答对、一次/两次拒答 | 检索未稳定召回 2024 预告，模型判"未提供" |
| v2-009 | 2026 开放日截止：正确答案 3月8日，但同题转载版写 3月10日 | 版本冲突，模型有时并列两版被判 partial |
| v2-012 | 校友更新积分：500 分，但另一版通知写 300 分 | 两期活动规则不同，模型并列后未给单一结论 |
| v2-017 | 2024 与 2025 章程相差：参考 366 天，模型按 2024-05-11 版算 367 天 | 同题转载日期差 1 天 |

## 与开发集的关系

v1（dev）上 Step 1–4 把 judge 从 0.525 提到 0.90；v2 首次独立评测为 **0.85**。v2 现已降为开发集：v3 冻结后最终数字是 **0.750**（见 `results/heldout_v3_final_2026-12-06.md`），本文件的 0.85 只作为开发集记录。

## 复现

```powershell
python -m src.cli evaluate-answers --db data/corpus.db --questions data/heldout_v2.jsonl \
  --mode lexical --out results/heldout_v2_answers_run1.json
python -m tools.eval_answers --run results/heldout_v2_answers_run1.json \
  --out results/heldout_v2_answers_run1_scored.json --md results/heldout_v2_answers_run1_scored.md
python -m tools.llm_judge_answers --run results/heldout_v2_answers_run1.json \
  --out results/heldout_v2_judge_run1.json --md results/heldout_v2_judge_run1.md
python -m tools.eval_retrieval --db data/corpus.db --questions data/heldout_v2.jsonl \
  --indexes article,chunk,window --modes lexical,dense,hybrid --ks 5,10,20
```
