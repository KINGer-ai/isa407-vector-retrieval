# LLM 答案正确性评分

- 运行：results\heldout_v2_answers_run2.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.825**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.875 |
| paraphrase | 6 | 0.75 |
| multi_doc | 6 | 0.833 |

| 判定 | 数量 |
| --- | --- |
| correct | 16 |
| partial | 1 |
| incorrect | 3 |
| unknown | 0 |