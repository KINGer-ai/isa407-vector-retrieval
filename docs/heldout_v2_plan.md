# held-out v2 构建计划

## 为什么需要 v2

held-out v1 已经被用于开发（Step 1–4 的所有调参都在 v1 上做），按评测规范不能再当最终留出集。v2 必须重新编写、先冻结、后评测，最终分数只报 v2。

## 规模与构成（30 题）

| 类型 | 数量 | 说明 |
| --- | --- | --- |
| factual | 8 | 单一事实（日期、数字、条件），答案能在原文逐字找到 |
| paraphrase | 6 | 同一事实换说法，考察改写鲁棒性 |
| multi_doc | 6 | 需要两篇以上文章，含跨年/跨账号版本对比 |
| ambiguous | 5 | 指代不清（缺年份、多场活动），正确行为是澄清 |
| unanswerable | 5 | 语料确实没有，正确行为是拒答 |

难度分布沿用 v1：18 常规 + 3 难题 + 9 对抗题（针对已知弱点：版本冲突、数值口径、缺年份）。

## 选文规则

1. 排除 v1 全部证据文章（`tools/sample_heldout.py --exclude data/heldout_v1.jsonl` 已生成 40 条候选，见 `data/heldout_v2_candidates.jsonl`）。
2. 年份以 2024–2026 为主，账号、主题分层，避免同一账号占比过高。
3. 同题跨年组只取一组做"版本类"题，避免与 v1 主题重复。
4. 排除纯图片/OCR 文章（正文过短且无 OCR 文本），避免不可答争议。

## 写作规范

每题字段与 v1 一致：
`qid, type, question, question_en, reference_answer, evidence_article_ids, evidence_chunk_ids, expected_action, should_abstain, difficulty, status, version`

- 参考答案必须能在证据原文中逐字找到，不写推断。
- evidence IDs 同时给文章级和段落级（段落 ID 用于段落评测）。
- 有歧义的题在 `expected_action` 写 `clarify`，`should_abstain=true`；无答案题写 `abstained`。
- 两人独立写答案、第三人仲裁后再冻结。

## v1 踩过的坑（v2 出题时避开）

1. **发布日期 ≠ 活动日期**：题干要问活动日期时，别把文章发布日期当答案。
2. **同题多账号转载**：同一通知在多个账号发布、日期不同；出"相差多少天"类题时，必须在题面写清以哪一版为准（或明确写"最早发布"）。
3. **四舍五入口径**：35万 vs 35.2w 这类要在参考答案里写清"两篇分别写作……"。
4. **范围口径**：90 个国家和地区（全体新生）vs 93（国际生+港澳台），题面要指明范围。
5. **无答案题必须真无**：先在数据库里确认实体/年份不存在，再写题。

## 冻结流程

1. 写满 30 题 → 自查每条 reference 能在 evidence 文本中逐字命中。
2. `python -m src.cli validate-split --dev data/heldout_v1.jsonl --test data/heldout_v2.jsonl` 检查与 v1 题目重复。
3. 计算 SHA-256 写入 `data/heldout_v2.sha256`。
4. 冻结后只读；任何修改必须升 v3。

## 当前状态

- [x] 候选池：`data/heldout_v2_candidates.jsonl`（40 条，已排除 v1 证据文章）
- [x] 写 30 题草稿：`data/heldout_v2_draft.jsonl`（8/6/6/5/5，18 常规 + 3 难 + 9 对抗），审阅表见 `docs/heldout_v2_draft_review.md`；`validate-split` 通过
- [x] 校验 + 冻结：SHA-256 `c67658d406ad14c0fe9ece5a30f6f9f4dbb41c870964eedd9026b7b6abe80aa3`（`data/heldout_v2.jsonl`；v2.1 修正了 005/017/018 三道版本歧义题）
- [x] v2 上跑 2 次最终评测：judge 0.875 / 0.825，均值 0.850（`results/heldout_v2_final_2026-12-06.md`）
