# ADR-0005 决策与执行分离：Proposal + 审批令牌

- 状态：Proposed（P0 架构评审）
- 日期：2026-12-03

## 背景
LLM 可能幻觉，也可能被 Prompt 注入操纵。任何有副作用的操作都不能由模型直接执行（计划书 §4 原则 1，沿用交易所项目设计）。

## 决策
- 工具分为 `read`、`propose`、`write` 三类；Agent 只能直接调用前两类（`gap.orchestrator.tools.ensure_agent_callable`）。
- 写操作以 `gap.hitl.proposal.Proposal` 提交，必须包含回滚方案与至少一条引用。
- 风险等级 = max(规则, 影响面, LLM)，LLM 只能升级；规则缺失按 L3；低置信度至少 L2（`gap.hitl.risk.score_risk`）。
- L2 及以上需审批；审批令牌绑定 `Proposal.params_hash()`，执行器执行前重新计算哈希并比对。L3 不自动执行。

## 备选方案
| 方案 | 优点 | 缺点 |
|---|---|---|
| 依赖框架自带的工具权限 | 实现简单 | 与框架绑定；无法证明“审批 A、执行 B”不会发生 |

## 影响
写操作延迟增加（需审批）；换来可审计、可回滚和对注入攻击的结构性防御。
