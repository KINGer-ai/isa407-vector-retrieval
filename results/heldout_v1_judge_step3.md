# LLM 答案正确性评分

- 运行：results\heldout_v1_answers_step3.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.85**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.875 |
| paraphrase | 6 | 1.0 |
| multi_doc | 6 | 0.667 |

| 判定 | 数量 |
| --- | --- |
| correct | 17 |
| partial | 0 |
| incorrect | 3 |
| unknown | 0 |