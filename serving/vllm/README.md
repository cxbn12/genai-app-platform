# vLLM 推理服务（P1）

P0 待确定：GPU 型号与数量（`docs/p0/05-open-decisions.md` #2）、`private-chat` 具体开源模型、Embedding 与 Reranker 模型。

P1 交付：每个模型一份配置（`--max-model-len`、`--gpu-memory-utilization`、`--enable-prefix-caching`、张量并行度），权重与镜像解耦（对象存储 / PVC），`/metrics` 接入 Prometheus，按排队请求数扩缩容。
