# 架构概览

完整设计见项目计划书第 4–12 章。本文只记录**代码层面的契约映射**，随实现推进更新。

## 分层与模块

```
L5 接入层        apps/*/api（P1）
L4 应用层        apps/kb_assistant, ops_assistant, doc_extraction
L3 编排与治理    gap.orchestrator (Harness, ToolBus) · gap.guardrails · gap.hitl
L2 能力层        gap.gateway (LLMClient) · gap.rag (Retriever) · gap.memory (SessionStore)
L1 模型与集成    LiteLLM / vLLM（serving/）· mcp-servers/
L0 基础设施      gap.observability · deploy/helm
```

## 契约一览

| 契约 | 模块 | 职责 | P1 实现 |
|---|---|---|---|
| `LLMClient.chat(ChatRequest) -> ChatResponse` | `gap.gateway.base` | 逻辑模型名、数据分级、结构化输出 Schema | LiteLLM 代理客户端 + 降级链 |
| `Retriever.retrieve(query, principal)` | `gap.rag.base` | 带 ACL 的检索，返回可引用的 chunk | pgvector 混合检索 |
| `SessionStore.load/save` | `gap.memory.base` | 会话状态 + 滚动摘要 | Redis Hash + TTL |
| `ToolBus.list_tools/call` | `gap.orchestrator.tools` | 工具元数据、调用 | MCP 客户端 |
| `Harness.run(task, context) -> RunResult \| Proposal` | `gap.orchestrator.harness` | 统一 Agent 入口 | LangGraph 图适配器 |
| `Proposal` / `score_risk` | `gap.hitl` | 写操作提议、风险分级 | P3：审批中心 + 执行器 |
| `parse_structured` / 引用核验 | `gap.guardrails.output` | 输出护栏 | 已实现 |
| `request_context` / `JsonFormatter` | `gap.observability` | trace 上下文、标准日志字段 | 接 OTel 与 Langfuse |

所有契约在 `gap.testing.fakes` 中有内存实现，单元测试和组件测试不依赖真实模型或中间件。
