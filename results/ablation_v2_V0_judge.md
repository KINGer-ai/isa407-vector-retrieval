# LLM 答案正确性评分

- 运行：results\ablation_v2_V0.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.5**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.625 |
| paraphrase | 6 | 0.667 |
| multi_doc | 6 | 0.167 |

| 判定 | 数量 |
| --- | --- |
| correct | 9 |
| partial | 2 |
| incorrect | 9 |
| unknown | 0 |