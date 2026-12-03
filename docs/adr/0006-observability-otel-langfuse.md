# ADR-0006 可观测性：OpenTelemetry + Langfuse + 结构化日志

- 状态：Proposed（P0 架构评审）
- 日期：2026-12-03

## 背景
需要从一次用户投诉追溯到检索结果、Prompt 版本、模型与工具调用；同时日志不能泄露 Prompt 原文与 PII。

## 决策
- Trace：OpenTelemetry 为统一标准，LLM 语义数据进入自托管 Langfuse，基础设施 Trace 进入 Tempo / Jaeger。
- 日志：结构化 JSON，只输出白名单字段（`gap.observability.logging.STANDARD_FIELDS`），trace_id 等由 `request_context` 自动注入；原文只在 Langfuse 中按权限查看。
- 指标：Prometheus + Grafana；降级、缓存命中、Token 与成本作为一等指标。

## 备选方案
| 方案 | 优点 | 缺点 |
|---|---|---|
| LangSmith | 与 LangChain 集成最好 | SaaS 数据出境与成本问题；自托管受限 |
| 只用日志 | 简单 | 无法还原多步调用链 |

## 影响
新增 Langfuse（含其 PostgreSQL / ClickHouse）需运维；换来端到端可追溯与评测数据回流。
