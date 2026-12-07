# LLM 答案正确性评分

- 运行：results\heldout_v1_answers_hybrid_v2.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.525**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.625 |
| paraphrase | 6 | 0.5 |
| multi_doc | 6 | 0.417 |

| 判定 | 数量 |
| --- | --- |
| correct | 9 |
| partial | 3 |
| incorrect | 8 |
| unknown | 0 |