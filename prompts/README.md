# Prompt Registry（P1）

- 文件名：`<prompt-id>@<semver>.md`，如 `kb-answer@1.0.0.md`；Git 为权威源，同步到 Langfuse 便于查看。
- 结构：角色与目标 → 输入数据（用 `<data>` 标签标注为不可信）→ 任务步骤 / 清单 → 输出 Schema → 禁止事项。
- 业务阈值、术语表从应用 `config.yaml` 注入，不写死在 Prompt 中。
- 变更流程：MR → 评测门禁 → 人工评审 → 灰度 10% → 全量。版本号写入每次调用的 `prompt_version` 字段。
