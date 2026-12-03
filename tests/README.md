# 跨模块测试（P1 起）

- `integration/`：需要真实 Redis / PostgreSQL / 模型端点的测试，标记 `@pytest.mark.integration`，默认不在 `make check` 中运行。
- 契约测试：MCP Server 与企业 API 的接口契约。
- 单元测试放在 `platform/tests/unit/`，只使用 `gap.testing.fakes`。
