# MCP Servers（P3）

企业系统统一封装为 MCP Server。每个工具必须声明元数据，与 `gap.orchestrator.tools.ToolSpec` 一致：

| 字段 | 说明 |
|---|---|
| `name` | 小写、点分，如 `jira.get_issue` |
| `access` | `read` / `propose` / `write`；`write` 只供执行器调用 |
| `risk_level` | L0–L3 |
| `required_scopes` | 所需权限 |
| `timeout_s` | 超时 |
| `idempotent` | 仅幂等工具会自动重试 |

首批：`docs`、`jira` / `servicenow`、`sql-readonly`（SQL 白名单 + 行数上限）、`prometheus`、`http-api`（由 OpenAPI 生成）。凭证由 Vault 动态签发，不写入代码与配置。
