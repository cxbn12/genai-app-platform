# ADR-0001 单仓库与 Python 包布局

- 状态：Proposed（P0 架构评审）
- 日期：2026-12-03

## 背景
平台底座、MCP Server、参考应用、评测与部署配置会频繁联动修改（例如改一个契约要同时改应用和评测）。计划书 §11.1 建议 monorepo，目录名为 `platform/`。

## 决策
- 采用单仓库，目录结构按计划书 §11.1。
- 平台 Python 包命名为 `gap`，放在 `platform/gap/`。**不**把 `platform` 作为包名：它会遮蔽 Python 标准库的 `platform` 模块，导致第三方库（如 OTel、urllib3）的 `import platform` 失败。
- 依赖与环境由 `uv` 管理；Python 3.12；`ruff` + `mypy --strict` + `pytest`，统一入口 `make check`。
- 测试使用 `--import-mode=importlib`，测试目录不建 `__init__.py`。

## 备选方案
| 方案 | 优点 | 缺点 |
|---|---|---|
| 多仓库（平台 / 每个应用一个） | 权限隔离、独立发布 | 契约变更需跨仓库协调，早期迭代慢 |
| 包名 `platform` | 与目录名一致 | 遮蔽标准库，必然出错 |

## 影响
早期迭代快；当应用团队增多、需要独立发布节奏时（预计 P4 之后），可把 `apps/` 拆出，平台以版本化包发布。
