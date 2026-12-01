# 维护者上手（ReSerendipity 主页仓）

## 1. 仓库定位

本仓是账号同名 GitHub Profile 主页，`delivery=content`、`distribution=none`，没有可分发产物或发布链。对外正文是根 `README.md`；治理权威位于 `ReSerendipity/.github` 仓，本仓只保留执行脚本与本地化说明。

README 必须保持简历式精简契约：不超过 80 行、8000 字节；代表项目恰好 2 个；公开项目矩阵由治理数据生成，不手工维护项目清单。

## 2. 目录职责树

```text
ReSerendipity/
├── README.md                       # 对外主页；含代表项目与生成式项目矩阵
├── CHANGELOG.md                    # Keep a Changelog；当前只有 Unreleased
├── CODE_OF_CONDUCT.md              # 社区行为准则
├── SECURITY.md                     # 安全响应入口
├── .githooks/                      # tracked 钩子正本与安装说明
├── .github/
│   ├── scripts/
│   │   ├── render_project_matrix.py # 从治理 desired-state 生成 / 检查矩阵
│   │   ├── check_readme.py          # README 结构、数量、长度契约
│   │   └── check_public_index.py    # 代表项目有效性、公开性与 pinned 一致性
│   └── workflows/
│       ├── ci.yml                  # 四步 README / 矩阵完整性门禁
│       └── dco-signoff.yml          # 手动 DCO 检查入口，非发布链
├── docs/
│   ├── INDEX.md                    # tracked / 本地文档入口索引
│   ├── MAINTAINER_ONBOARDING.md    # 本文
│   ├── agent-contract.md           # tracked Agent 契约副本
│   ├── release-governance.md       # 发布 / 回滚规范与无发布链判定
│   └── assets/                     # 文档资产；不是运行时资源
└── local/
    ├── README.internal.md          # 本地文件，被忽略，不入库
    ├── agents/                     # 仅两个台账由 .gitignore 显式反包含
    │   ├── GOTCHAS.md              # tracked 坑点台账
    │   └── REVISION_LOG.md         # tracked 自进化修订记录
    └── hooks/                      # 本机包装层，不入库
```

根 `AGENTS.md` 被 `.gitignore` 忽略，是本地会话入口，不是 tracked 文档。

## 3. 关键入口

| 入口 | 用途 |
|---|---|
| `README.md` | 唯一对外主页正文；矩阵内容位于 `<!-- project-matrix:start -->` 与 `<!-- project-matrix:end -->` 之间 |
| `.github/scripts/render_project_matrix.py` | 矩阵唯一生成器；默认读取远端治理数据并执行 `--check` |
| `.github/scripts/check_readme.py` | 校验 80 行 / 8000 字节、必需章节、代表项目表格与链接数量 |
| `.github/scripts/check_public_index.py` | 校验代表项目仍为公开、非 fork、非 archived 且保持 pinned |
| `.github/workflows/ci.yml` | push 到 `main` 与 PR 的静态门禁；矩阵脚本的任何非零退出硬失败，代表项目脚本 exit 2 仅告警 |
| `docs/release-governance.md` | 无版本位、无 tag / Release、无发布产物的权威说明 |
| `.githooks/README.md` | `core.hooksPath` 安装与 pre-push 行为 |

## 4. 治理文件索引

以下路径均相对于 `ReSerendipity/.github` 仓：

| 路径 | 用途 |
|---|---|
| `governance/desired-state.json` | 仓名、visibility、delivery、lifecycle、distribution、复用工作流调用等期望状态；矩阵的公开数据源 |
| `governance/REPOSITORY_GUIDELINES.md` | 公共治理条款；发布规范见 §10，profile 内容模板见 §8.2 |
| `governance/GOVERNANCE-EXCLUSIONS.md` | 治理例外与适用边界 |
| `governance/decisions/` | 已记录裁决 |
| `governance/templates/RELEASE_GOVERNANCE_TEMPLATE.md` | 各仓发布 / 回滚规范的公共模板 |

本仓文档只引用治理正本，不复制或改写私有仓清单。矩阵生成器只输出 `visibility=public` 的名称；校验错误不得把 private 条目名称打印到公开 CI 日志。

## 5. 前置条件

- Python 3.10+（脚本使用现代类型注解；仅标准库，无第三方依赖）。
- GitHub CLI `gh`，且已认证到 `github.com`。
- 在仓库根目录执行命令。
- Windows Git Bash 使用 `python`；GitHub Actions 的 Ubuntu runner 使用 `python3`。
- 默认远程模式读取 `ReSerendipity/.github` 的 `governance/desired-state.json@main`，需要可执行 `gh api repos/ReSerendipity/.github/contents/...` 与 `gh api users/ReSerendipity/repos`。

## 6. 构建、运行与测试命令

本仓没有应用构建或运行时服务；所谓“运行”是执行静态门禁。

```bash
# 语法检查
python3 -m py_compile .github/scripts/render_project_matrix.py .github/scripts/check_readme.py .github/scripts/check_public_index.py

# README 本地结构契约
python3 .github/scripts/check_readme.py

# 默认从远端治理仓读取数据，只比较矩阵，不写文件
python3 .github/scripts/render_project_matrix.py --check

# 代表项目远端校验（CI 中由 GITHUB_TOKEN 提供 GH_TOKEN）
python3 .github/scripts/check_public_index.py
```

CI 当前四步依次为：README 存在且非空、README 契约、项目矩阵漂移、代表项目链接。没有测试套件、覆盖率任务、打包任务或发布任务。

## 7. 项目矩阵更新流程

1. 在 `ReSerendipity/.github` 仓修改 `governance/desired-state.json`：新增、改名、归档或调整 delivery / lifecycle。矩阵只投影 `visibility=public` 且允许公开的名称；private 条目不得进入主页或公开日志。
2. 在治理仓运行 `bash .github/scripts/check-governance-consistency.sh --public-only`，确认公开仓差集与治理数据一致；该脚本是 tracked 的只读入口。
3. 按该仓正常流程提交并 push 治理仓，确保远端 `main` 的 `governance/desired-state.json` 已更新。本文只说明流程，不代替执行 push。
4. 回到本主页仓，用本地治理文件生成矩阵，避免尚未同步的远端数据造成误判：

   ```bash
   python3 .github/scripts/render_project_matrix.py \
     --source /path/to/ReSerendipity/.github/governance/desired-state.json \
     --write
   ```

5. 运行第 6 节全部检查，确认 README 仍不超过 80 行 / 8000 字节，再按本仓分支 + PR 流程提交。合并后 CI 会以远端治理数据再次执行 `--check`。

生成器按 `rules.delivery` 声明顺序、`active → maintenance → archived` 顺序输出；同组项目按名称排序，多个链接用 `<br>` 连接，不增加额外项目表格行。若治理数据中的 public 名称已不存在于 GitHub 公开仓列表，生成器退出 2，必须先核实改名、归档或删除并修正治理数据，不能静默过滤。

## 8. 退出码口径

`render_project_matrix.py`：

- `0`：矩阵已是最新，或已成功写入且满足长度契约。
- `1`：检测到矩阵漂移，或生成后 README 超过 80 行 / 8000 字节；`--check` 不写文件，`--write` 在写前停止。
- `2`：无法判定：JSON / 参数 / 标记非法、治理数据校验失败、`gh` 不可用或 API 失败、public 仓名不存在。CI 中必须硬失败。

`check_readme.py` 以非零退出表示契约失败。`check_public_index.py` 的 `0` 为通过、`1` 为链接 / 数量 / pinned 失败、`2` 为 API 无法判定；按现行 CI 口径，只有该脚本的 exit 2 会转为 warning，矩阵脚本的 exit 2 不会降级。

## 9. 安全边界

- 不提交、不打印 GitHub token、私钥、口令或连接串。
- 不把 private 仓名称写入 README、文档、脚本错误输出或提交信息。
- 不下载模型权重，不修改平台设置，不伪造 UI、截图或检查结果。
- 不删除或改写用户数据；生成器只更新 README 标记区，不触碰其他文件。
- 不因为 API 暂时不可达而放宽门禁；先修复数据或恢复 API，再重跑检查。

## 10. 无发布链说明

本仓没有版本位、构建产物、tag、Release、`release.yml` 或部署目标。CI 只验证内容完整性；变更通过 PR 合并即完成交付。未来只有出现可分发产物时，才由账号所有者另行授权建立发布链，当前不得预先引入打包、签名或发布步骤。
