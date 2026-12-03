# Helm Charts（P1）

umbrella chart + 子 chart（gateway、orchestrator / apps、workers、vllm）；`values-dev.yaml` / `values-staging.yaml` / `values-prod.yaml`。
镜像要求：多阶段构建、非 root、只读根文件系统、兼容 OpenShift 随机 UID 与 restricted SCC。NetworkPolicy：仅网关可访问模型服务，仅 MCP 网关可访问企业系统。GitOps 交付（Argo CD / OpenShift GitOps）。
