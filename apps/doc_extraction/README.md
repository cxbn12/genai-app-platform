# C 文档结构化抽取（`doc_extraction`）

- 风险等级：L0–L1　·　计划阶段：P4　·　状态：场景卡待填写（见 `docs/p0/01-scenario-inventory.md`）

## 场景卡
| 项 | 内容 |
|---|---|
| 业务 Owner / 技术 Owner | |
| 目标用户与人数、渠道 | |
| 成功指标与目标值、基线 | |
| 数据源与数据分级 | |
| 权限模型（ACL） | |
| 任务样例（≥ 30 条，存 `evals/datasets/doc_extraction/`） | |

## 目录约定（实现阶段）
```
doc_extraction/
├── graph.py        # LangGraph 图，经 Harness 适配器暴露 run()
├── prompts/        # 引用 prompts/ 中的版本化 Prompt
├── schemas/        # 结构化输出与 Proposal 的 Pydantic 模型
├── evals/          # 应用专属评分器
└── config.yaml     # 逻辑模型、检索参数、阈值、工具白名单
```
