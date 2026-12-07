# 留出测试集构建计划（held-out v1）

## 为什么必须新建
现有 30 题（`test_locked.jsonl`）已用于开发和诊断，不能再当留出集。留出集必须独立编写、先冻结、后评测。

## 规模与构成（建议 30 题）
| 类型 | 数量 | 说明 |
| --- | --- | --- |
| factual | 8 | 单一事实（日期、数字、条件） |
| paraphrase | 6 | 同一事实换说法 |
| multi_doc | 6 | 需要两篇以上文章 |
| ambiguous | 5 | 指代不清，正确行为是澄清 |
| unanswerable | 5 | 语料确实没有，正确行为是拒答 |

## 选文
1. 排除现有 dev/test 题目的证据文章（脚本 `tools/sample_heldout.py --exclude` 自动排除）。
2. 按年份（2024–2026 为主）、账号、主题分层抽样，避免全是同一账号。
3. 同题跨年组只取一组做“版本类”题，避免重复。

## 写作规范（每题必须齐全）
`qid, type, question, question_en, reference_answer, evidence_article_ids, evidence_chunk_ids, expected_action, should_abstain`
- 参考答案必须能在证据原文中找到依据，不写推断。
- 证据 ID 必须是文章级 + 段落级（段落 ID 用于段落评测）。
- 每题由两人独立写答案，分歧由第三人仲裁；仲裁前不冻结。

## 冻结与校验
1. 写入 `data/heldout_v1.jsonl`，计算 SHA-256 并记录。
2. `python -m src.cli validate-split --dev data/dev.jsonl --test data/heldout_v1.jsonl` 检查重复。
3. 冻结后不再修改；评测脚本只读该文件。

## 评测口径
- 检索：`tools/eval_retrieval.py`（k=5/10/20，文章级与段落级）。
- 答案：`tools/eval_answers.py`（引用支撑率、F1 代理、动作准确率）。
- 报告同时列 strict 与 duplicate-aware 两种召回。

## 冻结记录（2026-12-05）

- 文件：`data/heldout_v1.jsonl`（30 题：8 factual / 6 paraphrase / 6 multi_doc / 5 ambiguous / 5 unanswerable）
- 难度：18 常规 + 3 难题 + 9 对抗题（对抗题针对已知 agent 弱点设计）
- SHA-256：`ea4b470dae668a62d95bc11458eea4c92f0d55e6c5d5d7a4446cfaafb900c04e`
- 查重：`validate-split` 通过（与 dev 2 题无重复，题目文本与 test_locked 重叠 0）
- 状态：已冻结，评测只读该文件；如需修改必须升版本号（v2）。

## 待办
- [x] 候选文章抽样
- [x] 起草 30 题（含难题/对抗题）
- [x] 用户确认题目设计
- [x] 冻结 + SHA-256
- [x] 首次检索评测（2026-12-05，结果见 results/heldout_v1_retrieval.md）
- [x] 答案级评测（2026-12-05，hybrid 模式，见 results/答案级与拒答评测_2026-12-05.md）
