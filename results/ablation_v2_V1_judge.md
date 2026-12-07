# LLM 答案正确性评分

- 运行：results\ablation_v2_V1.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.675**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.75 |
| paraphrase | 6 | 0.917 |
| multi_doc | 6 | 0.333 |

| 判定 | 数量 |
| --- | --- |
| correct | 12 |
| partial | 3 |
| incorrect | 5 |
| unknown | 0 |