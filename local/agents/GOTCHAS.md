# GOTCHAS（坑点台账）

> 本文件由自进化协议维护：每次踩坑 / 修 bug 后追加到表尾，不删不改历史行。
> 路径优先 `local/agents/GOTCHAS.md`；存量 `docs/agents/GOTCHAS.md` 视为历史分片。
> 不得写密钥 / token / 口令 / 连接串；限制级内容只写指路，不摘正文。

| # | 坑点标题 | 触发场景 | 现象/报错 | 正确做法 | 首次发现日期 |
|---|---|---|---|---|---|
| 1 | 示例：把「探测不到」写成「缺失即故障」 | 干净检出 / CI 里读本地文件 | 报「文件缺失」，实际是设计上不入库 | 先查 `.gitignore` 与 `git ls-files`，再判定 | YYYY-MM-DD |
| 2 | .gitignore 变更触发 ledger-gate | 文档收口同步本地忽略注释 | push 被拦「代码/配置/脚本变更，但 GOTCHAS 未新增行」 | 追加本行；本次无代码踩坑 | 2026-11-04 |
| 3 | 只精简 README 会把 CI 判红 | 主页仓从 260 行改成简历式 | `check_readme.py` 逐字要求两张 HTML 精选卡片与 Apache-2.0 恰好 2 次；`check_public_index.py` 要求覆盖全部公开仓，删文案即失败 | 识别为「契约变更」而非文案改动：治理 §8.2 先立精简模板，再同步改两个脚本的断言与本地 AGENTS.md §3，最后跑两条校验 | 2026-11-12 |
| 4 | 中文 override 在 PowerShell 台账门禁里失效 | pre-push hook 调 `check-ledger-append.ps1`，commit message 已写「本次无踩坑」 | 仍报「代码/配置/脚本变更，但 GOTCHAS 未新增行」，且报错中文全为问号；说明 `$msg` 从 git 读回时中文乱码，`$override` 匹配失败 | 兜底关键词用 ASCII `[skip-ledger]`；或按自进化铁律真实追加 GOTCHAS 行使 `gotchasAdded=true`。不要为了绕门禁去改断言或跳过 hook | 2026-11-12 |
| 5 | 台账被父目录级 ignore 挡住，`!` 反包含写了不生效 | 本仓 `.gitignore` 原为 `/local/`，按 ledger-gate 要求往台账补行后执行 `git add` | `git check-ignore -v` 仍命中 `/local/`，`git add -n` 报 paths are ignored；台账长期只存在于本机，远端无该文件 | 按 ADR-0019 改四段式：`/local/*` → `!/local/agents/` → `/local/agents/*` → `!/local/agents/GOTCHAS.md` → `!/local/agents/REVISION_LOG.md`；验收以 `git add -n` 成功为准，且同目录 `.ledger-baseline.json` 等内部件必须仍被忽略 | 2026-11-12 |
| 6 | 推送「先过闸、后被远程 ruleset 拒」会把 ledger 基线白白前推，下一次真推送反被自家闸判红 | 本仓 main 受 ruleset 保护（必须走 PR + 必需状态检查）。首次 `git push origin HEAD:main` 时 `check-ledger-append.ps1 -Enforce` 先判通过并把 `.ledger-baseline.json` 的 gotchasLines 从 12 写到 13，随后远端返回 `push declined due to repository rule violations` | 提交仍在本地、远程没变，但基线已被推进；改走 PR 分支再推时闸口用 `curLines > baseline` 判新增，13 > 13 为 False → 报「代码/配置/脚本变更，但 GOTCHAS 未新增行」，把一次合规的 PR 转换拦在本地 | ① 受 ruleset 保护的仓不要用直推 main 试探，先 `git switch -c` 建分支再推，避免白跑一次闸；② 已踩时按既有坑 #11 的处置补一条真坑行（即本行），不要手工回退 baseline，也不要用 `[skip-ledger]` / `--no-verify` 绕过；③ 判据：`baseline.gotchasLines == 当前行数` 且本地有未推提交，就是这个状态 | 2026-11-12 |
| 7 | 新增 .githooks 入库正本被台账闸拦下，提示补行 | 提交非 .md 文件（.githooks/pre-push）后直接 push | pre-push ledger-gate FAIL：代码/配置/脚本变更，但 GOTCHAS 未新增行（-Enforce 生效，推送被拒） | 按闸要求追加本行后再推——闸的行为与 §7.4 铁律一致；同时把本机包装层 local/hooks/pre-push 的 ORIG 指向新正本 .githooks/pre-push，台账闸路径不变；[sig:hooks-copyout-triggers-ledger-gate] | 2026-11-17 |
| 8 | check_readme.py 只在真实 README 上跑，没有正/负例测试 | 2026-11-21 接 README contract negative tests 前 | 改 MAX_LINES、re 或 stale 列表时，只有「恰好当前 README 仍通过」一个信号；把上限改松、把畸形行正则改宽，CI 照样绿 | 临时目录写 fixture 跑子进程，9 例：合规模板 rc0；81 行、8000+ 字节、缺协作方式、展示图、过期仓库名、项目行缺说明、多于 2 个项目、表外多链接各自 rc1；接进 ci.yml 第四步，本地 9/9 | 2026-11-21 |
| 9 | check_readme.py 直接跑但 cwd 不在仓根，会读到别的 README | 2026-11-21 验证时从上一项目目录调用绝对脚本路径 | 报 README.md is 101 lines，实际本仓 README 只有 39 行；脚本用相对 Path('README.md')，cwd 决定读到哪份文件 | 运行前 cd 到仓根或用 Push-Location；自测用例已在临时目录放 fixture 并显式 cwd=；接入 CI 时 checkout 后默认就在仓根，不受影响 | 2026-11-21 |
| 10 | profile 仓 main 有分支保护（强制 PR + 必需检查 "README integrity"），直推 main 必被拒 | 2026-12-01 收口公共索引与项目矩阵校验改动 | remote rejected：Changes must be made through a pull request / Required status check "README integrity" is expected | 改动先落 chore/* 分支再开 PR 合入；本地 rebase 完也不能直推 main | 2026-12-01 |
