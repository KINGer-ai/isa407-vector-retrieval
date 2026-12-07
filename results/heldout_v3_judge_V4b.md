# LLM 答案正确性评分

- 运行：results\heldout_v3_answers_V4b.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.75**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.812 |
| paraphrase | 6 | 0.833 |
| multi_doc | 6 | 0.583 |

| 判定 | 数量 |
| --- | --- |
| correct | 13 |
| partial | 4 |
| incorrect | 3 |
| unknown | 0 |