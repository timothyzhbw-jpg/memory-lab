# 快速上手

[English](quickstart.md) | 中文

从零到第一份 MemFalsify 报告，只需一步安装和一条命令（生成示例并审计）。克隆和 `pip install` 要联网，之后的一切都离线运行，不需要 API key。[教程](tutorial.zh-CN.md)讲得更多：`diff`、`history`、`rollback`，以及本仓库的另一个工具。

## 1. 安装

需要 Python 3.10 或更新版本，以及 git。从本仓库的一份检出开始：

```bash
git clone https://github.com/timothyzhbw-jpg/memory-lab.git && cd memory-lab
python3 -m venv .venv && . .venv/bin/activate
pip install -e packages/memcore -e packages/memfalsify
```

## 2. 审计示例

```bash
# exit 0
memfalsify init demo && cd demo && memfalsify audit
```

`init` 会在一个新目录里写一个小项目：含三条记忆的 `MEMORY.md`、含两个文件的 `evidence/`，以及一个空的 `reviews.jsonl`。只要其中任何一个文件已经存在，它就拒绝执行，退出码为 2，什么也不写。加 `--lang zh` 写的是同样内容的中文版。

不带参数的 `audit` 取当前目录里的记忆文件，和目录里其余的内容对照。报告给出三种结果：

| 报告里写的 | 这条记忆 | 原因 |
|---|---|---|
| `POSSIBLE COUNTEREVIDENCE` | The public API allows 100 requests per minute. | `evidence/api.md:3` 写的是 60。两边的原文都会列出，并带上文件的 SHA-256。 |
| `POSSIBLE SUPPORT` | Database backups run nightly at 02:00 UTC. | `evidence/runbook.md:3` 说的是同一件事。 |
| `NO EVIDENCE` | The design team prefers short release notes. | 这个目录里没有东西提到它。这表示没查证，不表示错。 |

## 读懂报告

- 这些标记来自词语比对，所以一个标记的意思是“读一下这两段原文”，而不是“这条错了”。要有标记，得是同一个设置的值不同，或者两段几乎相同的陈述有差异；比对仍可能漏掉换一种说法的表述，也可能误解上下文，所以没有标记的报告并不能排除什么。报告开头的 `Verifier: lexical` 指的就是这种比对（[规则](lexical-rules.zh-CN.md)）；[模型验证器](local-setup.zh-CN.md)是可选的。
- 扫描会跳过第三方和生成的文件，以及超过 1,000 个字符的行，并在 `Skipped evidence` 里列出。
- `m-c1b4957f` 是这条记忆的 ID，由它的文字算出。改了记忆，ID 就变了，旧的审核也就不再适用。折行的段落或列表项算一条记忆，位置是它开始的那一行。当标签用的小标题、表头和结束标签都不算记忆（[什么算一条记忆](lexical-rules.zh-CN.md#什么算一条记忆)）。
- `Proposed actions` 只是建议。MemFalsify 只写报告和建议，你的记忆文件保持原样。
- 不管报告里写什么，退出码都是 0，除非加了 `--strict`：这时有记忆需要注意，退出码就是 1。输入无法使用时退出码为 2。

只有人才能把一条记忆标记为 supported 或 challenged，方法是记一条审核。把这一行加到 `reviews.jsonl`：

```bash
# exit 0
printf '%s\n' '{"memory_id": "m-c1b4957f", "relation": "contradicts", "path": "evidence/api.md", "quote": "The public API allows 60 requests per minute.", "reviewer": "you"}' >> reviews.jsonl
memfalsify audit --reviews reviews.jsonl
```

现在这条记忆是 `CHALLENGED`，由你确认。`memfalsify init` 会打印同样的一行，`memfalsify claims MEMORY.md` 会列出所有 ID。不指定文件时，审核记录文件不算证据。它只在传了 `--reviews` 时才生效；如果在证据目录顶层看到了一个你没传的审核文件，命令会提醒你。

标记也可能是错的。如果你读了那段文字，发现它和这条记忆无关，就记一条 `"relation": "unrelated"`。报告在每个标记下面都打印了这一行，可以直接粘贴。这段文字不再作为这条记忆的候选，状态由剩下的证据决定，报告会写明排除了多少条候选、由谁排除。排除永远不会把记忆标成 supported 或 challenged。如果文件变了、引文不在了，这条排除就不再生效，标记可能重新出现，`Skipped evidence` 里会写明。

## 在你自己的仓库里运行

```bash
cd your-repository
memfalsify audit
```

文件来自 `memfalsify discover`（任意深度的 `CLAUDE.md`、`AGENTS.md`、`AGENTS.local.md`、`GEMINI.md`，以及这些智能体约定位置上的 Cursor、Copilot、Windsurf、Devin 和 Antigravity 规则），再加上目录顶层的 `MEMORY.md`。stderr 上有一行说明选中了哪些文件。一个都没有时，命令以退出码 2 结束，并建议运行 `memfalsify init`。

证据是当前目录，或 `--evidence DIR`。规则和网页用的一样：

- 不读隐藏文件和隐藏文件夹，不读 `node_modules/`、`__pycache__/`、`venv/`。超过 2 MB 的文件和不是 UTF-8 文本的文件也不读。
- 媒体文件只通过转录或 OCR 旁车文件算作证据。
- MemFalsify 和 orgmemory 的报告、审核记录、决策日志都会被排除。
- 每个文件的证据是除它自己和它链接的文件之外的全部内容。其他智能体文件也算在内，两个文件说法不一致时就是这样显现出来的。

仓库很大时，报告会有几千行。`memfalsify audit --format brief` 只打印需要看一眼的记忆：记忆本身、最有力的反面引文及其文件和行号，以及为什么把这两句放在一起。退出码不变；`--format markdown` 或 `--format html` 能看到全部记忆和全部来源。

报告会列出跳过了什么。`--exclude GLOB`（可重复）同时把文件排除在记忆文件的选择和证据之外：`memfalsify audit --exclude 'tests/fixtures/**' --exclude 'vendor/**'`。

多个文件共用一份报告，按路径排序：先是总数和文件表，然后每个文件一节。两个文件里相同的一条记忆只出现一次，另一处列为重复。只有一个文件时，Markdown 和 HTML 报告的版式与 `memfalsify audit FILE --evidence .` 相同；如果搜索跳过了某个位置，报告会为它单列一节。`--format json` 的结构不随文件数变化：一个对象，含 `files`、`summary` 和 `reports`，后者的每一项就是 `memfalsify audit FILE --format json` 打印的那种对象。`--strict` 的含义不变：任何文件里有记忆需要注意，就退出 1。

指定文件，比如 `memfalsify audit CLAUDE.md`，和以前一样：只审计这个文件，除非传 `--evidence`，否则没有证据；并且只按证据扫描本身的规则跳过文件，所以 `--evidence` 里的审核文件或决策日志在这种用法下会被当作证据，用 `--reviews` 传入的那个文件除外。

链接和 `@file.md` 导入只跟随一层，且只在文件自己所在的文件夹之内。名字像 Markdown、实际却是指向非 Markdown 文件的符号链接，例如指向 `.agents/mcp_config.json` 的 `.agents/AGENTS.md`，`discover` 和每个命令都会把它列为已跳过并写明原因。不指定文件的 `memfalsify audit` 还会按 memlab-mcp 对工作区用的同一条规则，从所审计的目录出发检查每个文件和它链接的每个文件：隐藏文件夹里只读指令文件，所以 `.claude/CLAUDE.md` 里的 `@notes.md` 会列为已跳过。指定这个文件时会读 `notes.md`，因为指定的文件只受它自己所在文件夹的限制；放在隐藏文件夹里的记忆，例如 `~/.claude/CLAUDE.md` 或 `.claude/agent-memory/reviewer/MEMORY.md`，照常读取它导入的文件。

## 哪里都找不到的路径

除了比较文字，`audit` 还会查记忆里写到的路径。智能体文件指向 `src/old/module.py`，而那个文件已经没了，智能体就会走错路；这件事可以离线、准确地查出来。这条记忆会多一个问题：

```text
- missing_reference: 'src/old/module.py' is named here, but nothing under the evidence root matches it
```

不指定文件运行 `memfalsify audit` 时会做这项检查；`memfalsify audit FILE --evidence DIR` 且文件在 `DIR` 之内时也会。没有证据根目录就不检查，报告里也不提路径。`memfalsify diff` 和 pre-commit 钩子不做这项检查。

怎么读：

- 这条记忆的状态不变。缺证据和缺路径是两回事，所以状态表不计入这个问题，stderr 上会有一行写明数量。
- `--strict` 遇到它会退出 1，GitHub Action 也把它算进 `attention`：把智能体指向一个不存在的文件，这条记忆就需要有人看。如果那个文件是生成的，把它加进 `.gitignore`。`--no-references` 可以关掉整项检查。
- 如果某一条报错了，可以由人来放行这条记忆：`--reviews` 里的审核确认它成立（supported）之后，`--strict` 不再因为这个路径失败，报告里仍然显示这个问题。审核认定它不成立的，`--strict` 会因为它的状态失败。GitHub Action 还不读审核记录，所以在那里只能改写句子、用 `.gitignore` 或设置 `references: "false"`。
- 改之前先读那一行。路径可能只是搬了家（用它的最后一段搜一下），也可能这句话本身过时了。`Proposed actions` 只是建议，你的文件不会被改动。

写在行内代码里、作为链接目标，或者是行内命令里带扩展名或结尾斜杠的词，都算写到了路径。多个词的行内代码先整体当作一个路径来查，所以 `docs/v1.0 migration.md` 指的是一个文件；整体找不到时才逐词读取。只有下面这些都成立才会报告：

- 至少两段，而且第一段是根目录或写到它的文件旁边的一个目录。相对于检查看不到的位置的路径不报告，连顶层目录都没了的过时路径也不报告。
- 根目录下找不到与它匹配的东西：从检查遍历到的任何目录读都算，扩展名不限。monorepo 里的短路径和 import 路径都能通过。证据扫描跳过的文件（二进制、超过 2 MB、像 `.github/` 这样的隐藏目录）和被 `--exclude` 排除的文件也算存在。依赖和工具缓存（`node_modules`、`.venv`、`.yarn` 等）不遍历：路径里写到它们的不报告，但它们里面的文件不能替短路径作证，所以即使有 `node_modules/pkg/src/parser.py`，`src/parser.py` 仍会被报告。
- git 没有忽略它，所以构建产物不会被报告。这里用 `git check-ignore --no-index` 询问 git，并关掉钩子和文件系统监视器。没有 git 或 git 出错时，改用一小份名字列表（`build`、`dist`、`target` 等）。
- 路上没有指向目录的符号链接，也没有空目录（没拉取的子模块），并且路径留在根目录之内。离开根目录的路径不做判断，也不会打开外面的任何文件：这项检查只比较目录列表里的名字。经过某个名字再退回来的路径（`src/alias/../parser.py`）也不做判断，因为那个名字可能是链接。
- 它读起来不是别的东西：占位符（`nodes/YourService/`、`src/foo.py`、`docs/NNN-title.md`）、远程名称（`actions/checkout`）、MIME 类型、分支名或 API 路由。所在的行也没有说它已经不在、将要生成、不该添加，或者属于别的项目（`Prettier's src/main/core.js`），所在的命令也不是在创建它（`mkdir -p src/new/`、`make audit > reports/today.txt`、`--output reports/today.md`）。

在稀疏检出（sparse checkout）里这项检查什么都不报告，因为被跟踪的文件不在磁盘上。询问 git 的 `core.sparseCheckout` 时同样关掉了钩子和文件系统监视器；MCP 服务器从不运行 git，所以发现不了稀疏检出。

所以缺路径是一个强信号，但不是证明：别的工具生成、又没被 git 忽略的文件仍会被标出来。代码块、行内代码之外的普通文字，以及带 `.md` 链接的行，不会被读取路径，因为这些行没有可以挂上这个问题的记忆。

## 把 git 历史当作证据

提交说明常常记着决定了什么、为什么。从示例目录开始，下面的命令把它们变成证据文件：

```bash
# exit 0
cd .. && git init -q history && cd history
git -c user.name=you -c user.email=you@example.com commit -q --allow-empty -m "Lower the public API limit to 60 requests per minute"
memfalsify evidence from-git --since 2026-01-01 --output commits --max-commits 100
cd ../demo
memfalsify audit --evidence ../history/commits
```

最后两行回到示例目录，因为审计要在放着记忆文件的目录里运行。报告现在会引用这条提交说明，作为那条 100 次请求记忆的可能反证。如果 `commits/` 就在项目里面，直接运行 `memfalsify audit` 也会读到它。

`--since` 接受日期（`2026-01-31` 表示 UTC 零点，`2026-01-31T12:00:00+02:00`，`'30 days ago'`），按提交者日期（committer date）筛选；也接受提交、标签或分支，表示它之后直到 `HEAD` 的提交。看起来像日期的值按日期读，既不是日期也不是提交的值会被拒绝。日期会和历史里的每个提交比较，所以一个日期很旧的提交不会挡住它后面的提交。

每个提交生成一个小的 Markdown 文件，以 12 位哈希命名（如果选中的两个提交前 12 位相同，就用完整哈希）。文件以固定的头部开始：短哈希、完整哈希、作者日期，后面是标题和正文：

```text
# Commit 1a2b3c4d5e6f

- Full hash: 1a2b3c4d5e6f...
- Author date: 2026-11-04T10:00:00-06:00

Lower the public API limit to 60 requests per minute
```

同样的提交产生同样的字节，所以重复运行只会添加新的文件。写全的日期与机器无关；`'30 days ago'` 取决于运行的时间。命令只写 `--output` 里面，对仓库只读。它拒绝把 `--output` 放进 git 目录；如果目录里已有内容不同的文件，它会停下来，什么也不写。

提交说明是提交者写的文字，所以它和其他来源一样只是候选。说明里的控制字符、双向控制字符和零宽字符会存成可见的 `\uXXXX` 转义，既不保留原样，也不删除（真实文字里的连接符会保留，比如波斯文或表情符号序列）：

- 引文和哈希描述的是证据文件本身，所以报告里的引文无论如何都是精确的，也和打开文件看到的一致。`reviews.jsonl` 的每一行是 JSON，所以引文里存下的 `\uXXXX` 要写成双反斜杠；`memfalsify audit --format json` 显示的就是这种写法，可以直接复制。
- 打印这个文件不会操控你的终端。
- 删除这些字符会掩盖它们存在过，还可能把文字变成作者的原始字节里并没有的词。完整哈希可以找到原文。

不是 UTF-8 的字节会变成 U+FFFD，超过 256 KB 的说明会被截断，并附一句说明。比当前 Python 的 Unicode 表更新的字符也会存成转义，这种罕见情况下，不同 Python 版本的结果可能不同。

GitHub 版本（pull request 的标题和正文）在路线图上。

## Windows

用 `.venv\Scripts\Activate.ps1` 激活虚拟环境，其余命令相同。PowerShell 7 接受 `&&`；Windows PowerShell 5 要用 `;`：`memfalsify init demo; cd demo; memfalsify audit`。添加审核那一行时，用编辑器粘贴到 `reviews.jsonl`。上面的 `printf` 命令是 bash 的写法。
