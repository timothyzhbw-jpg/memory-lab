# 把 Memory Lab 装进 Claude Code、Codex、Antigravity 和 DeepSeek Harness

[English](install-agents.md) | 中文

Memory Lab 给 Agent 提供两个技能 [`memfalsify`](../skills/memfalsify/SKILL.md) 和 [`orgmemory`](../skills/orgmemory/SKILL.md)，以及只读的 [`memlab` MCP 服务器](mcp.zh-CN.md)。对 Claude Code 来说，本仓库就是一个插件市场：装一次插件，两个技能和服务器都有了。Codex 则分两步：复制技能，再用一条命令注册服务器。Antigravity 和 DeepSeek Harness 也是复制技能；服务器在 Antigravity 里用一条命令或一个项目文件注册，在 DeepSeek Harness 里用一个补丁文件注册。

这几条路都不会安装 Python 包。技能调用 `memfalsify` 和 `orgmemory`，服务器就是 `memlab-mcp` 命令，所以先把它们装好。

## 1. 安装命令行工具

克隆本仓库并完成安装：

```bash
git clone https://github.com/timothyzhbw-jpg/memory-lab.git
cd memory-lab
./scripts/setup-local.sh
source .venv/bin/activate
```

`./scripts/setup-local.sh` 把四个包装进 `.venv` 并运行测试（见 [local-setup.zh-CN.md](local-setup.zh-CN.md)）。Agent 通过启动它的那个 shell 的 `PATH` 找到 `memfalsify`、`orgmemory` 和 `memlab-mcp`，所以要在已激活虚拟环境的 shell 里启动 `claude`、`codex`、`agy` 或 `dsh`。`agy` 和 `dsh` 这一点没有核对：它们的试运行里，技能从没有真正运行过 `memfalsify` 或 `orgmemory`，下面的服务器条目也是用绝对路径写的 `memlab-mcp`。用 `memlab-mcp --help` 和 `memfalsify --help` 检查一下。

## 2. Claude Code：安装插件

```bash
claude plugin marketplace add timothyzhbw-jpg/memory-lab
claude plugin install memory-lab@memory-lab
```

第一条命令把本仓库登记为名叫 `memory-lab` 的插件市场，写进你的用户设置。第二条从这个市场安装 `memory-lab` 插件，范围是用户。在会话里，`/plugin marketplace add timothyzhbw-jpg/memory-lab` 登记市场，`/plugin install memory-lab@memory-lab` 打开插件详情，让你查看它会添加什么并选择安装范围；它自己不会完成安装。在 shell 里，Claude Code v2.1.292 及以上版本还可以一条命令完成两步：`claude plugin install memory-lab --marketplace timothyzhbw-jpg/memory-lab`。

想从本地检出目录而不是 GitHub 安装，就传它的路径：在检出目录里运行 `claude plugin marketplace add ./`。这时 Claude Code 直接读取目录里的插件，改了技能之后，下一个会话或执行 `/reload-plugins` 后生效。

要让一个仓库的所有协作者都用上，在那个仓库里给两条命令都加上 `--scope project`，再提交它们写出的 `.claude/settings.json`。插件来源是相对路径，协作者接受该文件夹的工作区信任对话框之后，Claude Code 从市场副本加载它，不需要单独的安装记录。每个协作者仍然需要第 1 步的命令。信任该文件夹之前，Claude Code 会静默忽略这条市场登记。

### 插件包含什么

| 组件 | 在 Claude Code 里 |
|---|---|
| `skills/memfalsify` | `/memory-lab:memfalsify` |
| `skills/orgmemory` | `/memory-lab:orgmemory` |
| `memlab` MCP 服务器 | `plugin:memory-lab:memlab`，工具名形如 `mcp__plugin_memory-lab_memlab__<tool>`，例如 `mcp__plugin_memory-lab_memlab__memfalsify_audit` |

插件用 `memlab-mcp --root ${CLAUDE_PROJECT_DIR}` 启动服务器。Claude Code 会把 `${CLAUDE_PROJECT_DIR}` 换成项目根目录，所以工具路径相对于项目，项目外的文件一律读不到。插件从不传 `--allow-model-verifiers`，因此 `memfalsify_audit` 和 `memfalsify_diff` 会拒绝 `llm`、`jev`、`dual` 和 `cascade`。需要这些验证器时请用命令行，或者按 [mcp.zh-CN.md](mcp.zh-CN.md) 自己注册一个服务器，并在 `/mcp` 里关掉插件的服务器，免得 Claude Code 同时连两个。插件没有钩子、命令、子代理或设置。清单文件是 [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json) 和 [`skills/.claude-plugin/plugin.json`](../skills/.claude-plugin/plugin.json)。

### 检查安装

```bash
claude plugin details memory-lab
claude mcp list
```

在 Claude Code 2.1.288 上，`claude plugin details` 列出 `Skills (2)  memfalsify, orgmemory` 和 `MCP servers (1)  memlab`。`claude mcp list` 显示 `plugin:memory-lab:memlab: memlab-mcp --root <项目目录> - ✔ Connected`。如果 Claude Code 的 `PATH` 上没有 `memlab-mcp`，这一行会显示 `✘ Failed to connect` 和 `Executable not found in $PATH`。请在已激活虚拟环境的 shell 里启动 Claude Code，然后执行 `/reload-plugins` 或开一个新会话。

如果之前把技能复制到了 `~/.claude/skills/`，Claude Code 会同时加载两份，分别是 `/memfalsify` 和 `/memory-lab:memfalsify`。把复制的那份删掉。如果之前用 `claude mcp add` 注册过 `memlab`，要么删掉那份注册（`claude mcp remove memlab`），要么在 `/mcp` 里关掉插件的服务器。

### 更新和卸载

除非你在 `/plugin` 里打开自动更新，Claude Code 不会自动更新第三方插件市场。手动更新：

```bash
claude plugin marketplace update memory-lab
claude plugin update memory-lab@memory-lab
```

插件没有固定版本号，Claude Code 按提交给它定版本，更新会把它移到插件市场的最新提交。技能里提到的命令和旗标只来自同一个提交里的命令行工具。让插件和已安装的包保持在同一个提交上，或者用 `timothyzhbw-jpg/memory-lab#<ref>` 把插件市场固定到某个分支或标签。

卸载：先 `claude plugin uninstall memory-lab@memory-lab`，再 `claude plugin marketplace remove memory-lab`。

### Windows

MCP 服务器需要 POSIX 的 `O_NOFOLLOW`，在 Windows 上拒绝启动（见 [mcp.zh-CN.md](mcp.zh-CN.md)）。技能照常加载，并会让 Agent 在 Windows 上改用命令行。在 `/mcp` 里关掉插件的服务器，就不会再看到连接失败。

## 3. Codex：复制技能，注册服务器

Codex 从 `~/.agents/skills` 读取个人技能，从当前工作目录一直到仓库根目录的各级 `.agents/skills` 读取仓库技能。本仓库 README 以前写的是 `~/.codex/skills`。Codex 0.162.1 仍会读取这个目录，但 OpenAI 的文档没有列出它，而且 Codex 不会合并同名技能，所以先删掉那里的副本。在检出目录里：

```bash
mkdir -p ~/.agents/skills
cp -R skills/memfalsify skills/orgmemory ~/.agents/skills/
```

只想在某一个仓库里用，就复制到那个仓库的 `.agents/skills/`。请复制，不要建符号链接：Codex 0.162.1 会顺着链接找到本检出目录里的 `skills/`，发现那里的 Claude Code 插件清单，于是把技能列成 `memory-lab:memfalsify`。Codex 会自动发现新技能；没出现就重启 Codex。用 `/skills` 或输入 `$memfalsify` 显式调用。复制的技能不会自己更新：更新检出目录后要重新复制。

注册服务器。命令与 `codex mcp add --help` 一致：

```bash
codex mcp add memlab -- /absolute/path/to/memory-lab/.venv/bin/memlab-mcp --root /absolute/path/to/project
```

它把下面这张表写进 `~/.codex/config.toml`。你也可以手写这张表，或者放进受信任项目的 `.codex/config.toml`：

```toml
[mcp_servers.memlab]
command = "/absolute/path/to/memory-lab/.venv/bin/memlab-mcp"
args = ["--root", "/absolute/path/to/project"]
```

Codex 没有文档化的项目目录占位符，所以 `--root` 是一个绝对路径。换一个根目录，就用另一个名字再注册一次。除非你希望 `memfalsify_audit` 和 `memfalsify_diff` 把记忆和证据文本发给外部 API，否则不要加 `--allow-model-verifiers`。用 `codex mcp list`、`codex mcp get memlab --json` 或 Codex TUI 里的 `/mcp` 检查。

Codex 也能把本仓库加成插件市场，因为 OpenAI 把 `.claude-plugin/marketplace.json` 列为兼容旧格式的插件市场位置。本仓库不支持这条路。在 Codex 0.162.1 上测试时，`codex plugin add memory-lab@memory-lab` 把技能加载成 `memory-lab:memfalsify` 和 `memory-lab:orgmemory`，但把 `${CLAUDE_PROJECT_DIR}` 原样传给了 `memlab-mcp`，服务器因此拒绝启动。请用上面的步骤。

## 4. Antigravity：复制技能，注册服务器

这些步骤用 Antigravity CLI（`agy`）1.5.21 核对过；它在核对期间自动升级到了 1.5.24，试运行用的是 1.5.24。

Antigravity 从 `agy` 启动所在的文件夹以及往上直到仓库根目录的各级 `.agents/skills/` 读取技能，也读取 `~/.agents/skills/`，所以第 3 步复制到那里的技能在 Antigravity 里同样可用；它的技能文档把 `~/.gemini/config/skills/` 列为用户技能位置。只想在某一个项目里用：

```bash
mkdir -p /absolute/path/to/project/.agents/skills
cp -R skills/memfalsify skills/orgmemory /absolute/path/to/project/.agents/skills/
cd /absolute/path/to/project && agy -p "/skills" --output-format json
```

最后一条命令列出技能，不调用模型（报告 0 个 token），`memfalsify` 和 `orgmemory` 会带着 `"builtin": false` 出现。请复制，不要建符号链接：指向项目外文件夹的链接会被 Antigravity 跳过。它不读取 `.claude/skills/`。

只给一个项目注册服务器，就在项目根目录写 `.agents/mcp_config.json`：

```json
{
  "mcpServers": {
    "memlab": {
      "command": "/absolute/path/to/memory-lab/.venv/bin/memlab-mcp",
      "args": ["--root", "."]
    }
  }
}
```

试运行里，`agy` 1.5.24 是在项目根目录启动的（那里同时也是 git 根目录），`.` 解析成了项目；请在那里启动 `agy`。1.5.21 自带的文档没有列出这个文件，所以这条路只在 1.5.24 上核对过。`agy mcp list` 不显示这个文件里的服务器。

想让每个 `agy` 会话都能用，就写进用户配置 `~/.gemini/config/mcp_config.json`（服务器读的仍是那一个 `--root`）：

```bash
agy mcp add memlab -- /absolute/path/to/memory-lab/.venv/bin/memlab-mcp --root /absolute/path/to/project
agy mcp list
```

`-e KEY=value` 这类旗标要写在名字前面，`--` 让 `--root` 传给 `memlab-mcp`。`-e` 会把值以明文存进 `~/.gemini/config/mcp_config.json`；写在 `.agents/mcp_config.json` 里的 `env` 值放在项目里，可能被一起提交。Antigravity 没有文档化的项目目录占位符，所以 `--root` 是一个绝对路径。`agy mcp remove memlab` 删除这一项。这两条命令都会重写这个文件：试运行里加一次、删一次之后，其他条目的键变成了按名字排序，需要逐字节保留原文件的话先备份。`memlab` 只在一处注册，项目文件或用户配置二选一；两处都有同名服务器时 Antigravity 怎么处理，没有测试。除非你希望 `memfalsify_audit` 和 `memfalsify_diff` 把记忆和证据文本发给外部 API，否则不要加 `--allow-model-verifiers`。

Antigravity 通过内置的 `call_mcp_tool` 调用这些工具，用 `list_resources` 和 `read_resource` 读取资源。它会不会提供服务器的三个提示词，没有核对。无论用哪个文件注册，它都会把服务器的工具列表和说明（里面写着服务器根目录）缓存在 `~/.gemini/antigravity-cli/mcp/memlab/`；`agy mcp remove` 不会删掉这个文件夹，可以手动删除。每次调用模型的运行还会在 `~/.gemini/antigravity-cli/conversations/` 留下一份对话记录，工具结果也在里面。

在打印模式（`agy -p`）下，Antigravity 没法在调用 MCP 前询问你，于是直接拒绝：运行以退出码 0 结束，回答为空，这次调用列在 `denied_actions` 里，stderr 上有一条提示。用 `--settings` 只为这一次运行放行这个服务器：

```bash
cd /absolute/path/to/project && agy -p 'Call the memfalsify_claims tool of the MCP server memlab with memory_file "MEMORY.md".' --output-format json --settings '{"permissions":{"allow":["mcp(memlab/*)"]}}'
```

这不会保存任何设置，但 `--settings` 里给出的 `allow` 列表会在这次运行中取代你保存的 `allow` 规则。试运行时，加上这条规则后调用返回了记忆条目，用户配置和项目文件两种注册方式都一样。交互式终端界面里的批准流程没有测试。

每次带提示词的 `agy -p` 运行都要消耗你自己的额度或费用。用默认的 Google 登录时，计入 `agy` 所登录账号每周的 Gemini 模型限额；如果设置里打开了 `useG1Credits`，超出限额的运行会花 AI 点数。`modelProvider` 设为 `gemini` 时，改为向你的 `GEMINI_API_KEY` 计费。试运行里一次这样的运行用了大约 20,000 个 token。`agy -p "/skills"` 不调用模型。

Claude Code 插件在 Antigravity 里加载不了。`agy plugin validate .claude-plugin/marketplace.json` 拒绝这个插件市场，因为 Antigravity 要求插件来源是一个对象，这里写的却是路径 `./skills`。`agy plugin validate skills/.claude-plugin/plugin.json` 找不到 Antigravity 的清单，并提示 `agy plugin install` 会转换这个插件。这种转换没有测试，而且 Antigravity 也不会替换插件里的 `${CLAUDE_PROJECT_DIR}`。请用上面的步骤。

## 5. DeepSeek Harness：复制技能，用补丁加上服务器

这些步骤用 DeepSeek Harness（`dsh`）0.2.1-rc.2 及其 headless 配置档（profile）核对过。试运行时没有配置模型 key，所以模型端点换成了一个按固定脚本应答的本地替身。dsh 加载了技能、启动了服务器，也拿到了真实的工具结果，但 DeepSeek 模型会怎样挑选和使用这些工具，没有测试。现在新执行 `npm install -g @deepseek-ai/dsh` 会装上更新的版本（2026 年 12 月是 0.2.2-rc.5），它在 web 应用里加了 MCP 管理器；下面的补丁预计在那里照样可用，但没有测试。

dsh 从项目根目录（最近的含有 `.git` 的文件夹）的 `.dsh/skills/` 和 `.agents/skills/` 读取技能，还读取 `~/.dsh/skills/` 和 `~/.agents/skills/`。第 3 步复制的技能在 dsh 里同样可用。只想在某一个项目里用：

```bash
mkdir -p /absolute/path/to/project/.agents/skills
cp -R skills/memfalsify skills/orgmemory /absolute/path/to/project/.agents/skills/
```

`.dsh/skills/` 里的副本优先于 `.agents/skills/` 里的同名副本。dsh 把技能列给模型，再通过它的 `skill` 工具加载其中一个。它会跳过 `.claude/skills/`。dsh 的插件是 npm 包，所以请用上面的副本和下面的补丁来代替 Claude Code 插件。

dsh 0.2.1-rc.2 没有注册 MCP 服务器的命令，也没有对应的项目文件。服务器是补丁文件里的一项；补丁文件是一个 YAML 列表，dsh 把它叠加在某个配置档之上。把下面的内容存为 `memlab.patch.yml`：

```yaml
- insert:
    - id: mcp-memlab
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: memlab
        transport: stdio
        command: /absolute/path/to/memory-lab/.venv/bin/memlab-mcp
        args: ['--root', '/absolute/path/to/project']
        toolCallTimeoutMs: 60000
        failOnStartupError: true
```

先检查，再在项目里用它跑一次：

```bash
cd /absolute/path/to/project && dsh --profile headless --patch /absolute/path/to/memlab.patch.yml --dump-config | grep -c "dsh-mcp-client'"
cd /absolute/path/to/project && DSH_TELEMETRY_DISABLED=1 dsh --profile headless --patch /absolute/path/to/memlab.patch.yml "List the claims in MEMORY.md with the memlab tools."
```

`--dump-config` 打印组合后的完整配置；`grep` 数出服务器条目，结果是 `1` 就说明补丁加上了服务器。`--patch` 写在任务前面，可以重复，而且从不保存。`--json` 把运行过程输出成事件流，代替最终回答；`DSH_TELEMETRY_DISABLED=1` 关闭 dsh 的遥测。工具名形如 `mcp__memlab__<tool>`，例如 `mcp__memlab__memfalsify_audit`，服务器的说明会加进系统提示词。无论是默认的 `workspace-write` 预设，还是 `DSH_PERMISSION_MODE=read-only`，MCP 调用都无需批准就执行了。这些预设约束的是 dsh 自己的工具，管不到服务器：MCP 客户端在 dsh 的沙箱之外启动它，而 memlab-mcp 本身只读。dsh 0.2.1-rc.2 不支持 MCP 提示词，所以没有 `audit_memory`、`review_memory_changes` 和 `explain_status`；资源通过它的 `list_mcp_resources` 和 `read_mcp_resource` 工具读取。

想长期保留这个服务器，就把同一项写进 `~/.dsh/profiles/headless/cordis.patch.yml`（只影响 headless 配置档），或者写进 `~/.dsh/cordis.patch.yml`（影响所有配置档；文件不存在就新建）。上面的检查或第一次 headless 运行会创建 headless 配置档的这个文件，里面是三行注释和一个空列表 `[]`：把 `[]` 换成这一项。如果把这一项接在 `[]` 下面，文件就不是合法的 YAML，dsh 启动时会以退出码 1 结束。文件里已经有条目时，把这一项作为列表里的又一项加进去。之后上面的命令就不要再加 `--patch`：两者同时用时，dsh 会把服务器组合两次，检查结果是 `2`；按 dsh 的源码，第二份随后会以 `serverName "memlab" is already in use by another mcp-client instance` 报错。不加 `--patch` 时，检查结果是 `1`。这两个位置都只在临时的 `DSH_HOME` 里用 `--dump-config` 核对过，没有哪次运行用过。dsh 0.2.1-rc.2 没有项目目录占位符，所以 `--root` 是一个绝对路径。

dsh 启动服务器时传入它自己的环境变量，但去掉 `DSH_*` 变量，以及名字里含有 `KEY`、`PASSWORD`、`SECRET` 或 `TOKEN` 的所有变量。除非你希望 `memfalsify_audit` 和 `memfalsify_diff` 把记忆和证据文本发给外部 API，否则不要加 `--allow-model-verifiers`。如果要加，就在这一项的 `config` 下写一个 `env:` 映射，传入验证器需要的每个 key，例如一行 `ANTHROPIC_API_KEY: !!js process.env.ANTHROPIC_API_KEY`：dsh 会对这个表达式求值，key 留在你的环境变量里，不进文件。这一点来自 dsh 的源码，没有实际试过。

headless 运行用 `DEEPSEEK_API_KEY` 调用 DeepSeek 的 API，key 依次取自环境变量、启动目录下的 `.env`、`~/.dsh/.env`，花的是这个 key 所属 DeepSeek 账号的余额。每个新会话还会为生成标题额外发一个小请求。没有 key 时，运行以退出码 1 结束，报 `MISSING_CREDENTIAL`。dsh 的 web 配置档还提供用 DeepSeek 账号登录，试运行没有试过。headless 运行既不读这种登录，也不读在 web 应用里保存的 key：headless 配置档关掉了读取它们的几项（`credentials`、`authorization` 和 `deepseek-account`），除非用补丁重新打开。`MISSING_CREDENTIAL` 的提示仍会让你去 web 应用的 Models 页面；headless 运行请按上面的方式设置 `DEEPSEEK_API_KEY`。

## 来源

本页的清单字段、命令和路径都对照过下列页面，以及 Claude Code 2.1.288、Codex 0.162.1、Antigravity CLI 1.5.21 和 1.5.24、DeepSeek Harness 0.2.1-rc.2 的 `--help` 输出：

- Claude Code：[Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces)、[Marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference)、[Plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)、[Plugin loading reference](https://code.claude.com/docs/en/plugins/loading)、[Plugin commands reference](https://code.claude.com/docs/en/plugins/cli-reference)、[Install and manage plugins](https://code.claude.com/docs/en/plugins/install)、[Skills](https://code.claude.com/docs/en/skills)、[MCP](https://code.claude.com/docs/en/mcp)
- Codex：[Build skills](https://learn.chatgpt.com/docs/build-skills)、[Model Context Protocol](https://learn.chatgpt.com/docs/extend/mcp)、[Package your plugin](https://developers.openai.com/plugins/build/plugins)
- Antigravity：[Rules](https://antigravity.google/docs/rules)、[Skills](https://antigravity.google/docs/skills)、[MCP](https://antigravity.google/docs/mcp)、[Headless mode](https://antigravity.google/docs/cli/headless)、[Permissions](https://antigravity.google/docs/permissions)、[Plugins](https://antigravity.google/docs/plugins)，以及 CLI 自带的文档和更新日志（`agy changelog`）
- DeepSeek Harness 0.2.1-rc.2：[agent-instructions](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/context/agent-instructions/README.md)、[skill-filesystem](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/skill/skill-filesystem/README.md)、[mcp-client](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/mcp/mcp-client/README.md)、[MCP limits](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/docs/subsystems/mcp.md#limits)、[headless](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/bundle/headless/README.md)，以及已安装包的源码
