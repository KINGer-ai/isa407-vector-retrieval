# ISA407 检索独立包 · article / chunk / window 单变量评测

- 生成时间：2026-12-06T11:52:44
- 数据库：`data\corpus.db`（40,770 篇 / 225,544 段）
- 题集：`data\heldout_v3.jsonl`（30 题，其中 20 道可答计入召回）
- 环境：Python 3.14.7，exact 扫描（未使用 USearch/ANN）
- 模型：article=BAAI/bge-small-zh-v1.5
- 用时：277.7 秒

## 结论

- Gate A 跳过：article 索引不是 MiniLM，记忆里的参考值不适用，本表只做同一模型内部的横向对比。
- Gate B 未通过：chunk dense R@5 = -（门槛 0.333），最佳 hybrid R@5 = -（article hybrid = 0.750 + 0.05）。
- Gate C 未通过：全局最佳 R@5 = 0.750，当前 lexical R@5 = 0.750（门槛 +0.03）。
- **建议：保持 lexical 默认，chunk/window 只作可选模式，并记录负面结果。**

## 主表（20 道可答题）

| 索引 | 模式 | R@5 | R@10 | R@20 | MRR@5 | NDCG@5 | 中位延迟 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| - | lexical | 0.750 | 0.800 | 0.825 | 0.643 | 0.640 | 509 ms |
| article | dense | 0.575 | 0.650 | 0.700 | 0.479 | 0.490 | 620 ms |
| article | hybrid | 0.750 | 0.775 | 0.825 | 0.567 | 0.593 | 1469 ms |

## 分题型 R@5

| 配置 | factual | paraphrase | multi_doc |
| --- | --- | --- | --- |
| - / lexical | 0.875 | 0.833 | 0.500 |
| article / dense | 0.875 | 0.500 | 0.250 |
| article / hybrid | 1.000 | 0.667 | 0.500 |

## 与记忆参考值对照

跳过：记忆中的 0.167/0.278/0.444 与 0.556/0.778/0.833 是 MiniLM 文章级结果，当前索引模型不同，不能直接对照。

## 限制

- R 列按重复感知计算：同题同文合并后，被并入的源文章仍算命中（strict_recall_at_k 见 JSON）。
- 题集为冻结留出集，指标即留出集分数；不得再用它调参。
- chunk/window 的向量文本带标题前缀（title + 句号 + passage），对关键词类匹配有天然加成；本表未做去标题消融。
- 年份约束与同题去重只在 lexical 路径生效；dense/hybrid 不感知年份，跨年题仍可能返回旧年份。
- 评测走 exact 全扫描，生产 USearch 为近似检索，k=100 时可能有 1 题级差异。

## 复现

```powershell
python -m tools.eval_retrieval --db data\corpus.db --questions "data\heldout_v3.jsonl" --indexes article --modes lexical,dense,hybrid --ks 5,10,20
```
