# GenAI Application Platform (GAP)

企业级通用 GenAI 应用平台：可靠、可观测、可维护、对企业用户真正有用。

- 项目计划书：`../通用GenAI应用平台_项目计划书.md`（英文版 `../Enterprise_GenAI_Application_Platform_Project_Plan.md`）
- 当前阶段：**P0 需求与设计（第 1–2 周）** — 进度见 [`docs/p0/README.md`](docs/p0/README.md)

## 快速开始

```bash
make install     # uv sync（Python 3.12）
make check       # ruff + mypy --strict + pytest（覆盖率门槛 80%）
```

## 仓库结构（计划书第 11 章）

| 目录 | 内容 | 阶段 |
|---|---|---|
| `docs/` | 架构说明、ADR、P0 交付物、Runbook | P0 起 |
| `platform/gap/` | 平台 Python 包（包名 `gap`，见 ADR-0001） | P0 契约 → P1 实现 |
| `platform/gap/gateway/` | LLM 网关契约：逻辑模型名、数据分级路由 | P1 接 LiteLLM + vLLM |
| `platform/gap/orchestrator/` | Harness Adapter 与工具总线契约 | P1 LangGraph 运行时 |
| `platform/gap/rag/` | 检索契约（含 ACL Principal） | P1 pgvector，P4 Elastic |
| `platform/gap/memory/` | 会话状态契约 | P1 Redis 实现 |
| `platform/gap/guardrails/` | 结构化输出解析、引用核验 | P0 起 |
| `platform/gap/hitl/` | Proposal、风险评分 | P0 起，P3 审批与执行器 |
| `platform/gap/observability/` | trace 上下文、JSON 日志标准字段 | P0 起，P1 接 OTel/Langfuse |
| `platform/gap/testing/` | 各契约的内存 Fake，供单元 / 组件测试 | P0 起 |
| `mcp-servers/` | 企业系统 MCP Server | P3 |
| `apps/` | Use-case Packs：`kb_assistant` / `ops_assistant` / `doc_extraction` | P1–P4 |
| `prompts/` | Prompt Registry（版本化） | P1 |
| `evals/` | 评测集、录制回放、评分器、`gates.yaml` | P1 骨架，P2 门禁 |
| `serving/vllm/` | 开源模型推理服务配置 | P1 |
| `deploy/helm/` | Helm Chart、NetworkPolicy | P1 |
| `tools/gap-cli/` | 脚手架 | P4 |
| `tests/` | 跨模块集成测试、契约测试 | P1 |

## 核心约束（所有代码都必须遵守）

1. 业务代码只依赖 `gap.*` 契约（`LLMClient`、`Retriever`、`SessionStore`、`ToolBus`、`Harness`），不直接引用厂商 SDK。
2. Agent 只能直接调用 `read` / `propose` 工具；有副作用的操作必须以 `Proposal` 形式提交，经风险评分与审批后由执行器执行。
3. 风险 = max(规则, 影响面, LLM)；规则缺失按 L3 处理（Fail-Closed）。
4. 日志只输出白名单字段，Prompt 与模型输出原文不进日志。
5. `confidential` 及以上数据只能路由到私有化模型。
