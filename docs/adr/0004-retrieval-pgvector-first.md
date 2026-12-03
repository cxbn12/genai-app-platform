# ADR-0004 检索存储：pgvector 起步，规模化后引入 Elasticsearch

- 状态：Proposed（P0 架构评审）
- 日期：2026-12-03

## 背景
首个场景（知识库问答）文档量预计在十万 chunk 级别以内；需要 ACL 过滤、增量更新与事务一致性；团队运维人力有限。

## 决策
- P1 使用 PostgreSQL + pgvector（同时承载 LangGraph Checkpointer，减少组件数量）。
- ACL 在检索 SQL 中过滤（`Retriever.retrieve` 接收 `Principal`），不在生成后过滤。
- 出现以下任一情况时引入 Elasticsearch（BM25 + dense_vector 混合检索）：chunk 数超过约 500 万；评测显示 BM25 能显著提升召回；需要复杂全文检索。计划 P4 评估。

## 备选方案
| 方案 | 优点 | 缺点 |
|---|---|---|
| Milvus / Qdrant | 向量检索性能强 | 多一个有状态组件；ACL 与事务需自行处理 |
| Elasticsearch 起步 | 混合检索一步到位 | 运维成本高，P1 不必要 |

## 影响
`Retriever` 契约不变，后端切换对应用透明；需要在 P4 前完成 pgvector → Elastic 的迁移评测。
