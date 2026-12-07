# LLM 答案正确性评分

- 运行：results\heldout_v2_answers_baseline_hybrid.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.675**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.75 |
| paraphrase | 6 | 0.583 |
| multi_doc | 6 | 0.667 |

| 判定 | 数量 |
| --- | --- |
| correct | 13 |
| partial | 1 |
| incorrect | 6 |
| unknown | 0 |