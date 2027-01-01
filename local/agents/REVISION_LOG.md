# REVISION_LOG（自进化修订记录）

> 本文件由自进化协议维护：每次更新根 `AGENTS.md` 后追加一行，不删不改历史行。
> 路径优先 `local/agents/REVISION_LOG.md`；存量 `docs/agents/REVISION_LOG.md` 视为历史分片。
> 顶部「自进化版本」必须与最后一行版本对应；有 `scripts/check_revision_log.py` 的仓继续用机械闸。

| 自进化版本 | 日期 | 触发原因 | 更新内容摘要 | 对应项目版本 | 已校验 |
| :---: | ---------- | --- | --- | :---: | :-: |
| v1.1 | 2026-11-01 | 同步治理 §17 自主收口条款（ADR-0015） | 根 AGENTS.md §6 增「提交 / 推送 / 合并 / CI 监控在任务结尾自主完成，不询问用户」一行 | — | ✅ |
| v1.2 | 2026-11-12 | 治理 §8.2 新增 profile 仓简历式精简模板，主页 README 由 260 行改为 42 行 | §0 职责、§3.1 内容契约、§3.2 表格口径、§3.3 编辑守则、§4 校验说明、§5 CI 三步描述全部改写；明确「不改门禁断言来绕过 CI，模板变更时同步改断言」 | — | ✅ |
| v1.3 | 2026-11-12 | 代表项目收敛为 2 个 pinned 仓库，并补齐 docs/release-governance.md 旧 CI 口径 | §3.1 数量契约、§3.3 编辑守则、§4 check_public_index 说明、§5 CI 第三步描述同步为「恰好 2 个 + pinned GraphQL 软校验」 | — | ✅ |
| v1.4 | 2026-11-21 | README 契约补 9 条正/负例自测并接入 CI | §5 从「三步检查」改为「四步」：新增 .github/scripts/tests/check_readme_contract.py，覆盖 80 行/8000 字节上限、缺块、展示图、过期串、表格畸形、项目数量、表外链接；不改 check_readme.py 任何断言 | — | ✅ 9/9 |
| v1.5 | 2027-01-01 | 治理整改（C5 审查 R2/R3/R4/R5）：同步 docs 快照、状态与入链，清理台账模板示例行 | §0 的 lifecycle 由 maintenance 更正为 desired-state 的 active；§5 补充 dco-signoff.yml 与 automerge.yml 说明；docs/release-governance.md 五处同步（automerge.yml、四步 CI、根目录文件清单、SeedVR2-Turbo）；docs/INDEX.md 补 .githooks/README.md 与两份 tracked 台账；GOTCHAS 清示例行并顺次重编号 | — | ✅ |
| v1.6 | 2027-01-01 | C5 整改推送前修复本地台账闸路径并复验 | 本地 local/hooks/pre-push 指向实际 Author/ReSerendipity 与 Author/.github 共享脚本；补记本行以通过台账追加闸，不改变受审文档内容 | — | ✅ |
