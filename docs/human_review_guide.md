# 人工评分操作说明（v3 最终答案）

## 目的

对 v3 留出集的 30 条最终答案做人工正确性评分和引用支撑判断，用来：
1. 验证 LLM judge 的可靠性（人工 vs judge 一致率）；
2. 在报告里给出"人看过的"正确率。

## 文件

- 评分表：`results/heldout_v3_human_review.csv`（30 行，已填好 qid/type/question/reference_answer/system_answer）
- 完整答案与证据：`results/heldout_v3_answers_V4.json`（按 qid 查 answer / evidence / citations）
- 可视化查看：`python -m src.web --db data/corpus.db --vectors data/vectors --port 8074`，用同一问题搜答案对应的证据

## 步骤

1. **复制两份**：`_reviewerA.csv`、`_reviewerB.csv`，两人独立评，不讨论。
2. 每行填 `answer_correct_1_5`：
   - 5 = 完全正确，关键事实与参考答案一致；
   - 4 = 基本正确，有小瑕疵（措辞/次要信息）；
   - 3 = 部分正确，缺关键事实或不够精确；
   - 2 = 大部分错误，只有个别点对；
   - 1 = 完全错误/答非所问/该拒答却编造。
   - 拒答题：语料确实没有答案且系统拒答 → 5；语料有答案却拒答 → 1–2。
3. `citation_supported_yes_no` 填 yes / partial / no：看答案里每个 `「原文」[n]`，能否在它引用的第 n 条证据原文中逐字找到；有一处找不到就不能填 yes。
4. `notes` 写一句原因（如"日期对但口径没说明"）。
5. 填 `reviewer` 代码（A/B）和 `date`。
6. 预计 30–45 分钟/人。

## 注意（避免偏差）

- **不要**先看系统自带的 `span_status` 或 judge 结果；先独立判断。
- 不要因为答案更长/更礼貌给高分。
- 引用核对只看"是否逐字出现在该条证据"，不评价证据本身是否权威。

## 分析

- 两名评审的 1–5 分：算 exact agreement 和 quadratic weighted kappa；分歧 ≥2 分时找第三人仲裁。
- 与 judge 对照：judge 的 0/0.5/1 映射为 1/3/5 或按阈值比较，报一致率和偏差方向。
- 报告：n=30、两名评审的均值/中位数、一致率、与 judge 一致率、限制（单人标注、样本小）。
