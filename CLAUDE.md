# GAP repository conventions

Project goals and the full design live in `../CLAUDE.md` and `../通用GenAI应用平台_项目计划书.md`.

## Commands
- `make install` — `uv sync`
- `make check` — ruff lint/format check, `mypy --strict`, pytest with 80% coverage gate
- `make format` — auto-fix

## Rules
- Python package is `gap` under `platform/` (never name a package `platform`).
- Business code depends on the contracts in `gap.*.base` / `gap.orchestrator.*`, not vendor SDKs.
- Agents call only `read`/`propose` tools; side effects go through `gap.hitl.proposal.Proposal`.
- Logs: only `STANDARD_FIELDS` in `gap.observability.logging`; never log prompts or completions.
- New behaviour needs unit tests using `gap.testing.fakes`; no real model calls in unit tests.
- Architecture decisions are recorded as ADRs in `docs/adr/` (copy `0000-template.md`).
