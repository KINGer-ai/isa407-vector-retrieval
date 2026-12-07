# LLM 答案正确性评分

- 运行：results\heldout_v3_answers_V0.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.45**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.562 |
| paraphrase | 6 | 0.5 |
| multi_doc | 6 | 0.25 |

| 判定 | 数量 |
| --- | --- |
| correct | 7 |
| partial | 4 |
| incorrect | 9 |
| unknown | 0 |