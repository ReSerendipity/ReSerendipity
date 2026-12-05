# 维护者上手（ReSerendipity 主页仓）

## 1. 仓库定位

本仓是账号同名 GitHub Profile 主页，`delivery=content`、`distribution=none`，没有可分发产物或发布链。对外正文是根 `README.md`；治理权威位于 `ReSerendipity/.github` 仓，本仓只保留执行脚本与本地化说明。

README 必须保持简历式精简契约：不超过 80 行、8000 字节；代表项目恰好 2 个；其余公开项目统一交给 GitHub 平台索引，不在主页维护项目矩阵或完整清单。

## 2. 目录职责树

```text
ReSerendipity/
├── README.md                       # 对外主页；含两个代表项目与平台索引入口
├── CHANGELOG.md                    # Keep a Changelog；当前只有 Unreleased
├── CODE_OF_CONDUCT.md              # 社区行为准则
├── SECURITY.md                     # 安全响应入口
├── .githooks/                      # tracked 钩子正本与安装说明
├── .github/
│   ├── scripts/
│   │   ├── check_readme.py          # README 结构、数量、长度与禁止项目清单契约
│   │   └── check_public_index.py    # 代表项目有效性、公开性与 pinned 一致性
│   └── workflows/
│       ├── ci.yml                  # README 存在性、契约、反例与代表项目链接门禁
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
| `README.md` | 唯一对外主页正文；两个代表项目之外不铺开项目清单 |
| `.github/scripts/check_readme.py` | 校验 80 行 / 8000 字节、必需章节、代表项目表格、全文项目链接数量及禁止矩阵标记 |
| `.github/scripts/check_public_index.py` | 校验代表项目仍为公开、非 fork、非 archived 且保持 pinned |
| `.github/workflows/ci.yml` | push 到 `main` 与 PR 的静态门禁；代表项目脚本 exit 2 仅告警 |
| `docs/release-governance.md` | 无版本位、无 tag / Release、无发布产物的权威说明 |
| `.githooks/README.md` | `core.hooksPath` 安装与 pre-push 行为 |

## 4. 治理文件索引

以下路径均相对于 `ReSerendipity/.github` 仓：

| 路径 | 用途 |
|---|---|
| `governance/desired-state.json` | 仓名、visibility、delivery、lifecycle、distribution、复用工作流调用等期望状态；主页不投影完整项目清单 |
| `governance/REPOSITORY_GUIDELINES.md` | 公共治理条款；发布规范见 §10，profile 内容模板见 §8.2 |
| `governance/GOVERNANCE-EXCLUSIONS.md` | 治理例外与适用边界 |
| `governance/decisions/` | 已记录裁决 |
| `governance/templates/RELEASE_GOVERNANCE_TEMPLATE.md` | 各仓发布 / 回滚规范的公共模板 |

本仓文档只引用治理正本，不复制或改写私有仓清单，也不在主页生成公开项目全量矩阵。

## 5. 前置条件

- Python 3.10+（脚本使用现代类型注解；仅标准库，无第三方依赖）。
- GitHub CLI `gh`，且已认证到 `github.com`。
- 在仓库根目录执行命令。
- Windows Git Bash 使用 `python`；GitHub Actions 的 Ubuntu runner 使用 `python3`。
- `check_public_index.py` 需要可执行 `gh api users/ReSerendipity/repos`；pinned 集合通过 GraphQL 软校验，API 不可用时按脚本口径提示。

## 6. 构建、运行与测试命令

本仓没有应用构建或运行时服务；所谓“运行”是执行静态门禁。

```bash
# 语法检查
python3 -m py_compile .github/scripts/check_readme.py .github/scripts/check_public_index.py .github/scripts/tests/check_readme_contract.py

# README 本地结构契约
python3 .github/scripts/check_readme.py

# README 契约正反例
python3 .github/scripts/tests/check_readme_contract.py

# 代表项目远端校验（CI 中由 GITHUB_TOKEN 提供 GH_TOKEN）
python3 .github/scripts/check_public_index.py
```

CI 依次检查：README 存在且非空、README 结构契约、契约正反例、代表项目链接。没有应用测试套件、覆盖率任务、打包任务或发布任务。

## 7. 代表项目更新流程

1. 在 GitHub Profile 的 pinned 集合发生变化后，先核实两个 pinned 仓库的名称、公开状态与真实项目定位。
2. 更新 README「代表项目」表格，保持恰好两行、名称与 URL slug 一致；不得在其他章节追加项目链接或恢复完整清单。
3. 运行第 6 节全部检查，确认 README 仍不超过 80 行 / 8000 字节，再按本仓分支 + PR 流程提交。

## 8. 退出码口径

`check_readme.py` 与契约反例测试以非零退出表示失败。`check_public_index.py` 的 `0` 为通过、`1` 为链接 / 数量 / pinned 失败、`2` 为 API 无法判定；按现行 CI 口径，exit 2 会转为 warning，但仍需人工复核，不得视为通过。

## 9. 安全边界

- 不提交、不打印 GitHub token、私钥、口令或连接串。
- 不把 private 仓名称写入 README、文档、脚本错误输出或提交信息。
- 不下载模型权重，不修改平台设置，不伪造 UI、截图或检查结果。
- 不删除或改写用户数据；主页修改仅限明确的内容与门禁文件。
- 不因为 API 暂时不可达而放宽门禁；先修复数据或恢复 API，再重跑检查。

## 10. 无发布链说明

本仓没有版本位、构建产物、tag、Release、`release.yml` 或部署目标。CI 只验证内容完整性；变更通过 PR 合并即完成交付。未来只有出现可分发产物时，才由账号所有者另行授权建立发布链，当前不得预先引入打包、签名或发布步骤。
