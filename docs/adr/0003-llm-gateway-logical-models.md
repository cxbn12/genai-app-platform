# ADR-0003 LLM 网关与逻辑模型名

- 状态：Proposed（P0 架构评审）
- 日期：2026-12-03

## 背景
托管模型与私有化模型并存，需要统一限流、计费、降级、按数据分级路由，并避免业务代码绑定厂商。

## 决策
- 业务代码只调用 `gap.gateway.base.LLMClient`，使用逻辑模型名：`reasoning-large`、`general`、`fast`、`private-chat`（另有 `embed`、`rerank` 在 P1 加入）。
- 逻辑名到具体模型的映射、降级链、限流、缓存在网关配置中维护（LiteLLM + 自研插件）。初始映射：`reasoning-large` → Claude Opus 5.5，`general` → Claude Sonnet 5.5，`fast` → Claude Haiku 5.5，`private-chat` → vLLM 部署的开源权重模型（P0 确定具体型号）。
- 数据分级路由在网关强制执行；敏感数据不回退到托管模型（见 `docs/p0/02-data-classification.md`）。
- 响应中返回 `resolved_model` 与 `fallback_reason`，用于 Trace 与降级率统计。

## 备选方案
| 方案 | 优点 | 缺点 |
|---|---|---|
| 各应用直接用厂商 SDK | 上手快 | 无法统一治理，切换模型成本高 |
| Kong AI Gateway | 企业级网关能力 | 与 Python 生态集成和定制成本较高；作为备选 |

## 影响
模型切换只改网关配置并跑评测门禁；网关成为关键路径，需要高可用部署（P1 至少 2 副本）。
