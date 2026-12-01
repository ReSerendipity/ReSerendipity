# Changelog

本仓库的显著变更记录于此文件，格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)；
一旦出现可发布产物，版本号将遵循 [语义化版本 2.0.0](https://semver.org/lang/zh-CN/)。
本口径依据 `ReSerendipity/.github` 的 `REPOSITORY_GUIDELINES.md` §10.2。

## [Unreleased]

### Added

- 2026-11-28：新增构建时公开项目矩阵生成器 `.github/scripts/render_project_matrix.py`，从治理 `desired-state.json` 仅选取 public 仓，按 delivery / lifecycle 生成 README 标记区，并在 CI 中硬失败拦截矩阵漂移；新增中文维护者上手文档 `docs/MAINTAINER_ONBOARDING.md`。

### Changed

- 2026-11-28：将本仓 lifecycle 从 `maintenance` 改为 `active`，代表项目与治理数据中的主仓名由 `SeedVR2-Lite` 修正为已核实的 `SeedVR2-Turbo`，并将治理数据中的 `VOSR2-Lite` 修正为 `VOSR2-Flash`；README 新增「项目矩阵」，文档索引补齐 hooks / 维护者入口并校正 tracked 与本地口径，发布规范同步为当前四步 CI。
- 本仓为与账号同名的 GitHub Profile 主页仓，**尚未建立版本化发布**：无 tag、无 Release，亦无可分发产物（详见 `docs/release-governance.md`）。本文件于 2026-10-18 建立。
- 此后按 §10.2 口径执行：每次合并 `main` 在 `[Unreleased]` 追加（`feat→Added`、`fix→Fixed`、`refactor→Changed`）；发版时 `[Unreleased]` → `[VERSION] - YYYY-MM-DD`。
- 2026-11-12：根 `README.md` 由「仓库说明书」改为治理 §8.2 的**简历式精简模板**（260 行 / 24 KB → 42 行 / 3.1 KB）：去掉展示图、HTML 精选卡片、完整双语镜像、快速开始 / 系统要求 / 使用示例 / FAQ 等软件项目章节，以及手工维护的全部公开项目表；完整索引改由 GitHub `?tab=repositories` 承载。`check_readme.py` / `check_public_index.py` 同步换成精简契约，CI 步骤名同步。
- 2026-11-12（二次修订）：「代表项目」收敛为账号当前 pinned、star 最高的 2 个仓库（`SeedVR2-Lite` 17★ / `TTS-MultiModel` 14★），其余项目统一交给平台索引；两条校验脚本改为「恰好 2 个且与 pinned 集合一致」（pinned 走 GraphQL 软校验）；补齐 `docs/release-governance.md` 中残留的旧 CI 口径；治理仓 §8 正文补 §8.2 交叉引用、§8.2 数量口径与索引同步。

### Fixed

- 2026-11-28：将代表项目的表格与「恰好 2 个项目链接」计数限定在 `## 代表项目` section，避免项目矩阵中的公开项目链接误触发 pinned 数量契约；`check_public_index.py` 同步只检查代表项目 section。
