# LLM 答案正确性评分

- 运行：results\ablation_v2_V2.json
- 判分题数：20（跳过无参考答案 10）
- 准确率（correct=1, partial=0.5）：**0.825**

| 类型 | n | 准确率 |
| --- | --- | --- |
| factual | 8 | 0.875 |
| paraphrase | 6 | 0.833 |
| multi_doc | 6 | 0.75 |

| 判定 | 数量 |
| --- | --- |
| correct | 15 |
| partial | 3 |
| incorrect | 2 |
| unknown | 0 |