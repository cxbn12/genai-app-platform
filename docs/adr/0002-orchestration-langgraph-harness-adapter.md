# ADR-0002 编排：LangGraph + Harness Adapter

- 状态：Proposed（P0 架构评审）
- 日期：2026-12-03

## 背景
需要同时支持确定性多步流程（可断点续跑、可插入人工节点）和探索型自主推理任务；框架演进快，治理与评测不能被某个框架绑定。

## 决策
- 流程型 Agent 使用 LangGraph `StateGraph`，状态用 Pydantic 定义，Checkpointer 用 PostgreSQL，人工节点用 `interrupt`。
- 探索型 Agent 使用 Deep Agents 或 Claude Agent SDK，在隔离沙箱运行，工具白名单。
- 所有 Agent 通过 `gap.orchestrator.harness.Harness` 暴露 `run(task, context) -> RunResult | Proposal`。治理层（风险评分、审批、执行器）与评测层只依赖该接口。
- 长等待（天级）与强一致重试的流程，P3 再评估是否引入 Temporal；起步用 Redis Streams 队列。

## 备选方案
| 方案 | 优点 | 缺点 |
|---|---|---|
| 纯 LangChain Agent | 简单 | 状态与人工节点能力弱 |
| 自研状态机 | 完全可控 | 重复造轮子，缺少生态 |
| Temporal 起步 | 持久性最强 | P1 复杂度过高 |

## 影响
更换编排框架只需新写一个 Harness 适配器；评测与治理不变。
