# P0 需求与设计（第 1–2 周）

**目标**：完成场景盘点、数据分级、基线测量与架构定稿，为 P1 底座 MVP 扫清前置决策。
**退出条件（里程碑）**：架构评审通过，6 项待确认事项全部关闭或有明确负责人与截止日期。

## 交付物

| # | 交付物 | 文档 | 负责人 | 状态 |
|---|---|---|---|---|
| 1 | 场景清单与优先级 | [01-scenario-inventory.md](01-scenario-inventory.md) | 技术负责人 + 业务对接人 | 草案（待业务方打分） |
| 2 | 数据分级与模型路由规则 | [02-data-classification.md](02-data-classification.md) | 安全工程师 | 草案（待合规确认） |
| 3 | 基线测量方案与结果 | [03-baseline-measurement.md](03-baseline-measurement.md) | 评测工程师 | 方案已定，待采集 |
| 4 | 架构评审 | [04-architecture-review.md](04-architecture-review.md) | AI 架构师 | 待评审 |
| 5 | 待确认事项 | [05-open-decisions.md](05-open-decisions.md) | 项目负责人 | 1 项已决（CI），6 项待决 |
| 6 | 架构决策记录（ADR） | [../adr/](../adr/) | AI 架构师 | 6 份，状态 Proposed |
| 7 | 仓库骨架、平台契约与 CI 检查 | 仓库根目录、`platform/gap/`、`.github/workflows/ci.yml` | GenAI 工程师 | 完成（GitHub Actions 运行 `make check` 各项） |

## 两周安排（建议）

| 时间 | 事项 |
|---|---|
| 第 1 周 周一–周二 | 启动会；发放场景打分表与数据分级草案；确认待决事项负责人 |
| 第 1 周 周三–周五 | 业务方访谈与场景打分；合规确认数据分级；开始采集基线 |
| 第 2 周 周一–周二 | 汇总打分选定首个场景；关闭部署环境与 GPU 资源决策 |
| 第 2 周 周三 | 架构评审会（按 04 文档的检查清单） |
| 第 2 周 周四–周五 | 根据评审意见更新 ADR 状态为 Accepted；输出 P1 任务拆解 |

## 已在仓库中落地的设计约束

P0 先把“后续所有代码都必须遵守的契约”写成可测试代码，避免 P1 并行开发时各自约定：

| 约束（计划书章节） | 代码位置 |
|---|---|
| 逻辑模型名 + 数据分级路由（§6.1） | `gap/gateway/base.py`、`gap/common/types.py` |
| Harness Adapter 统一接口（§6.2） | `gap/orchestrator/harness.py` |
| 检索阶段 ACL（§6.3） | `gap/rag/base.py`（`Principal`） |
| 读写分离、工具元数据（§6.4） | `gap/orchestrator/tools.py` |
| 会话状态（§6.5） | `gap/memory/base.py` |
| Proposal + 参数哈希、风险评分（§6.7） | `gap/hitl/` |
| 结构化输出、引用核验（§6.8） | `gap/guardrails/output.py` |
| 日志标准字段、禁止原文入日志（§7.1） | `gap/observability/` |
