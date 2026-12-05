# Install Memory Lab into Claude Code, Codex, Antigravity and DeepSeek Harness

English | [中文](install-agents.zh-CN.md)

Memory Lab gives an agent two skills, [`memfalsify`](../skills/memfalsify/SKILL.md) and [`orgmemory`](../skills/orgmemory/SKILL.md), and the read-only [`memlab` MCP server](mcp.md). For Claude Code this repository is a plugin marketplace: one install adds both skills and the server. For Codex you copy the skills and register the server with one command each. Antigravity and DeepSeek Harness also take copies of the skills; Antigravity registers the server with a command or a project file, and DeepSeek Harness with a patch file.

None of these paths installs Python packages. The skills run `memfalsify` and `orgmemory`, and the server is the `memlab-mcp` command, so install those first.

## 1. Install the commands

Clone the repository and set it up:

```bash
git clone https://github.com/timothyzhbw-jpg/memory-lab.git
cd memory-lab
./scripts/setup-local.sh
source .venv/bin/activate
```

`./scripts/setup-local.sh` installs the four packages into `.venv` and runs the tests ([local-setup.md](local-setup.md)). The agent finds `memfalsify`, `orgmemory` and `memlab-mcp` through the `PATH` of the shell it starts in, so start `claude`, `codex`, `agy` or `dsh` from a shell where the virtualenv is active. For `agy` and `dsh` that is unchecked: their trials never had a skill run `memfalsify` or `orgmemory`, and the server entries below name `memlab-mcp` by its absolute path. Check with `memlab-mcp --help` and `memfalsify --help`.

## 2. Claude Code: install the plugin

```bash
claude plugin marketplace add timothyzhbw-jpg/memory-lab
claude plugin install memory-lab@memory-lab
```

The first command registers this repository as the `memory-lab` marketplace in your user settings. The second installs the `memory-lab` plugin from it at user scope. Inside a session, `/plugin marketplace add timothyzhbw-jpg/memory-lab` registers the marketplace, and `/plugin install memory-lab@memory-lab` opens the plugin's details so you can review it and choose a scope; it does not install by itself. From the shell, Claude Code v2.1.292 or later also accepts both steps as one command, `claude plugin install memory-lab --marketplace timothyzhbw-jpg/memory-lab`.

To install from your checkout instead of GitHub, pass its path: `claude plugin marketplace add ./`, run from the checkout. Claude Code then reads the plugin in place, so edits to the skills apply at the next session or after `/reload-plugins`.

To share the plugin with everyone who works in a repository, run both commands there with `--scope project` and commit the `.claude/settings.json` they write. The plugin source is a relative path, so after a teammate accepts the workspace trust dialog for that folder, Claude Code loads the plugin from the marketplace copy and does not need a separate install record. Each teammate still needs the commands from step 1. Until they trust the folder, Claude Code ignores the marketplace entry silently.

### What the plugin adds

| Component | In Claude Code |
|---|---|
| `skills/memfalsify` | `/memory-lab:memfalsify` |
| `skills/orgmemory` | `/memory-lab:orgmemory` |
| `memlab` MCP server | `plugin:memory-lab:memlab`, with tools named `mcp__plugin_memory-lab_memlab__<tool>`, for example `mcp__plugin_memory-lab_memlab__memfalsify_audit` |

The plugin starts the server as `memlab-mcp --root ${CLAUDE_PROJECT_DIR}`. Claude Code replaces `${CLAUDE_PROJECT_DIR}` with the project root, so tool paths are relative to the project and nothing outside it can be read. The plugin never passes `--allow-model-verifiers`, so `memfalsify_audit` and `memfalsify_diff` refuse `llm`, `jev`, `dual` and `cascade`. Use the CLIs for those, or register a server of your own as in [mcp.md](mcp.md) and toggle the plugin's server off in `/mcp`, so that Claude Code does not connect two servers. The plugin has no hooks, commands, agents or settings. The manifests are [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json) and [`skills/.claude-plugin/plugin.json`](../skills/.claude-plugin/plugin.json).

### Check the install

```bash
claude plugin details memory-lab
claude mcp list
```

With Claude Code 2.1.288, `claude plugin details` lists `Skills (2)  memfalsify, orgmemory` and `MCP servers (1)  memlab`. `claude mcp list` reports `plugin:memory-lab:memlab: memlab-mcp --root <project directory> - ✔ Connected`. When `memlab-mcp` is not on Claude Code's `PATH`, the same line shows `✘ Failed to connect` with `Executable not found in $PATH`. Start Claude Code from a shell with the virtualenv active and run `/reload-plugins` or start a new session.

If you copied the skills into `~/.claude/skills/` before, Claude Code loads both copies, as `/memfalsify` and `/memory-lab:memfalsify`. Delete the copies. If you registered `memlab` with `claude mcp add`, either remove that registration (`claude mcp remove memlab`) or toggle the plugin's server off in `/mcp`.

### Update and remove

Claude Code does not auto-update third-party marketplaces unless you turn that on in `/plugin`. To update:

```bash
claude plugin marketplace update memory-lab
claude plugin update memory-lab@memory-lab
```

The plugin pins no version, so Claude Code versions it by commit and an update moves it to the newest commit of the marketplace. The skills name only the commands and flags of the CLIs in the same commit. Keep the plugin and your installed packages at the same commit, or add the marketplace pinned to a branch or tag as `timothyzhbw-jpg/memory-lab#<ref>`.

To remove: `claude plugin uninstall memory-lab@memory-lab`, then `claude plugin marketplace remove memory-lab`.

### Windows

The MCP server needs POSIX `O_NOFOLLOW` and refuses to start on Windows ([mcp.md](mcp.md)). The skills still load and tell the agent to use the CLIs there. Toggle the plugin's server off in `/mcp` to stop the failed connection.

## 3. Codex: copy the skills, register the server

Codex reads personal skills from `~/.agents/skills` and repository skills from `.agents/skills` in the directories from the working directory up to the repository root. Earlier versions of the README said `~/.codex/skills`. Codex 0.162.1 still reads that directory, but OpenAI's documentation does not list it, and Codex does not merge two skills with the same name, so delete copies there first. From your checkout:

```bash
mkdir -p ~/.agents/skills
cp -R skills/memfalsify skills/orgmemory ~/.agents/skills/
```

For one repository only, copy them into that repository's `.agents/skills/` instead. Copy rather than symlink: Codex 0.162.1 follows a link to `skills/` in this checkout, finds the Claude Code plugin manifest there and lists the skill as `memory-lab:memfalsify`. Codex picks up new skills on its own; restart it if one does not appear. Run `/skills` or type `$memfalsify` to use one explicitly. Copies do not update themselves: copy again after you update the checkout.

Register the server. The command matches `codex mcp add --help`:

```bash
codex mcp add memlab -- /absolute/path/to/memory-lab/.venv/bin/memlab-mcp --root /absolute/path/to/project
```

It writes this table to `~/.codex/config.toml`, which you can also write by hand, or put in a trusted project's `.codex/config.toml`:

```toml
[mcp_servers.memlab]
command = "/absolute/path/to/memory-lab/.venv/bin/memlab-mcp"
args = ["--root", "/absolute/path/to/project"]
```

Codex has no documented placeholder for the project directory, so `--root` is one absolute path. Register the server again under another name for another root. Leave out `--allow-model-verifiers` unless you want `memfalsify_audit` and `memfalsify_diff` to send memory and evidence text to external APIs. Check with `codex mcp list` or `codex mcp get memlab --json`, and with `/mcp` in the Codex TUI.

Codex can also add this repository as a plugin marketplace, because OpenAI documents `.claude-plugin/marketplace.json` as a legacy-compatible marketplace location. That path is not supported here. In a test with Codex 0.162.1, `codex plugin add memory-lab@memory-lab` loaded the skills as `memory-lab:memfalsify` and `memory-lab:orgmemory` but passed `${CLAUDE_PROJECT_DIR}` to `memlab-mcp` unexpanded, so the server refused to start. Use the steps above.

## 4. Antigravity: copy the skills, register the server

These steps were checked with Antigravity CLI (`agy`) 1.5.21 and, after it updated itself during the work, in a trial with 1.5.24.

Antigravity reads skills from `.agents/skills/` in the folder where `agy` starts and in each parent folder up to the repository root. It also reads `~/.agents/skills/`, so the copies from step 3 serve Antigravity too; its skills page names `~/.gemini/config/skills/` as the user location. For one project:

```bash
mkdir -p /absolute/path/to/project/.agents/skills
cp -R skills/memfalsify skills/orgmemory /absolute/path/to/project/.agents/skills/
cd /absolute/path/to/project && agy -p "/skills" --output-format json
```

The last command lists the skills without a model call (it reports 0 tokens), and `memfalsify` and `orgmemory` appear with `"builtin": false`. Copy rather than symlink: Antigravity skips a link to a folder outside the project. It does not read `.claude/skills/`.

To register the server for one project, write `.agents/mcp_config.json` at the project root:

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

In the trial, `agy` 1.5.24 was started at the project root, which was also the git root, and `.` resolved to the project; start `agy` there. The documentation that ships with 1.5.21 does not list this file, so this route was checked on 1.5.24 only. `agy mcp list` does not show servers from it.

To make it available in every `agy` session, register it in your user configuration `~/.gemini/config/mcp_config.json` (the server still reads the one `--root`):

```bash
agy mcp add memlab -- /absolute/path/to/memory-lab/.venv/bin/memlab-mcp --root /absolute/path/to/project
agy mcp list
```

Flags such as `-e KEY=value` go before the name, and the `--` passes `--root` to `memlab-mcp`. `-e` stores the value as plain text in `~/.gemini/config/mcp_config.json`; an `env` value in `.agents/mcp_config.json` sits in the project, where it can end up in a commit. Antigravity documents no placeholder for the project directory, so `--root` is one absolute path. `agy mcp remove memlab` removes the entry. Both commands rewrite the file: after an add and a remove in the trial, the other entries came back with their keys sorted, so keep a copy if you need it byte for byte. Register `memlab` in one place, the project file or the user configuration; what Antigravity does with the same name in both was not tested. Leave out `--allow-model-verifiers` unless you want `memfalsify_audit` and `memfalsify_diff` to send memory and evidence text to external APIs.

Antigravity calls the tools through its built-in `call_mcp_tool` and reads the resources with `list_resources` and `read_resource`. Whether it offers the server's three prompts was not checked. Through either file, it caches the server's tool list and instructions, which name the server root, in `~/.gemini/antigravity-cli/mcp/memlab/`; `agy mcp remove` leaves that folder, and you can delete it. Each model run also leaves a conversation record, tool results included, in `~/.gemini/antigravity-cli/conversations/`.

In print mode (`agy -p`) Antigravity cannot ask before an MCP call, so it denies the call: the run exits 0 with an empty answer, lists the call under `denied_actions` and prints a notice on stderr. Allow the server for one run with `--settings`:

```bash
cd /absolute/path/to/project && agy -p 'Call the memfalsify_claims tool of the MCP server memlab with memory_file "MEMORY.md".' --output-format json --settings '{"permissions":{"allow":["mcp(memlab/*)"]}}'
```

Nothing is saved, but an `allow` list given with `--settings` replaces your saved `allow` rules for that run. With this rule the call returned the claims in the trial, through the user configuration and through the project file alike. Approval in the interactive terminal UI was not tested.

Each `agy -p` run with a prompt uses your own quota or money. With the default Google sign-in it counts against the weekly limit for Gemini models of the account `agy` is signed in with; if `useG1Credits` is on in your settings, runs past that limit spend AI credits. With `modelProvider` set to `gemini`, runs bill your `GEMINI_API_KEY` instead. One such run in the trial took about 20,000 tokens. `agy -p "/skills"` makes no model call.

The Claude Code plugin does not load in Antigravity. `agy plugin validate .claude-plugin/marketplace.json` rejects the marketplace, because Antigravity wants an object as the plugin source, not the path `./skills`. `agy plugin validate skills/.claude-plugin/plugin.json` finds no Antigravity manifest and says `agy plugin install` would convert the plugin. That conversion was not tested, and Antigravity has nothing that fills in the plugin's `${CLAUDE_PROJECT_DIR}`. Use the steps above.

## 5. DeepSeek Harness: copy the skills, add the server with a patch

These steps were checked with DeepSeek Harness (`dsh`) 0.2.1-rc.2 and its headless profile. No model key was set up for the trial, so the runs used a scripted local stand-in for the model endpoint. dsh loaded the skill, started the server and returned real tool results, but how a DeepSeek model chooses and uses the tools was not tested. A new `npm install -g @deepseek-ai/dsh` gets a newer release (0.2.2-rc.5 in December 2026), which adds an MCP manager to the web app; the patch below is expected to keep working there, but that was not tested.

dsh reads skills from `.dsh/skills/` and `.agents/skills/` at the project root (the nearest folder that holds `.git`), and from `~/.dsh/skills/` and `~/.agents/skills/`. The copies from step 3 serve dsh too. For one project:

```bash
mkdir -p /absolute/path/to/project/.agents/skills
cp -R skills/memfalsify skills/orgmemory /absolute/path/to/project/.agents/skills/
```

A copy in `.dsh/skills/` wins over one with the same name in `.agents/skills/`. dsh lists the skills to the model and loads one through its `skill` tool. It skips `.claude/skills/`. dsh plugins are npm packages, so use the copies above and the patch below in place of the Claude Code plugin.

dsh 0.2.1-rc.2 has no command and no project file for MCP servers. A server is an entry in a patch file, a YAML list that dsh applies over a profile. Save this as `memlab.patch.yml`:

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

Check it, then use it for one run from the project:

```bash
cd /absolute/path/to/project && dsh --profile headless --patch /absolute/path/to/memlab.patch.yml --dump-config | grep -c "dsh-mcp-client'"
cd /absolute/path/to/project && DSH_TELEMETRY_DISABLED=1 dsh --profile headless --patch /absolute/path/to/memlab.patch.yml "List the claims in MEMORY.md with the memlab tools."
```

`--dump-config` prints the whole composed configuration; `grep` counts the server entries, and `1` means the patch added the server. `--patch` comes before the task, can be repeated and is never saved. `--json` prints the run as events instead of the final answer, and `DSH_TELEMETRY_DISABLED=1` turns dsh's telemetry off. The tools appear as `mcp__memlab__<tool>`, for example `mcp__memlab__memfalsify_audit`, and the server's instructions are added to the system prompt. MCP calls ran with no approval step, under the default `workspace-write` preset and under `DSH_PERMISSION_MODE=read-only`. Those presets confine dsh's own tools, not the server: the MCP client starts it outside dsh's sandbox, and memlab-mcp itself only reads. dsh 0.2.1-rc.2 has no support for MCP prompts, so `audit_memory`, `review_memory_changes` and `explain_status` are missing; the resources are read through its `list_mcp_resources` and `read_mcp_resource` tools.

To keep the server, put the same entry in `~/.dsh/profiles/headless/cordis.patch.yml` (the headless profile only) or in `~/.dsh/cordis.patch.yml` (every profile; create it if it is missing). The check above or the first headless run creates the profile file with three comment lines and `[]`, an empty list: replace the `[]` with the entry. An entry added below the `[]` makes the file invalid YAML, and dsh then exits 1 at startup. If the file already lists entries, add this one as one more item. Then leave `--patch` out of the commands above: with both, dsh composes the server twice and the check prints `2`, and by the dsh source the second copy then fails with `serverName "memlab" is already in use by another mcp-client instance`. Without `--patch`, the check prints `1`. Both places were checked only with `--dump-config` in a scratch `DSH_HOME`; no run used them. dsh 0.2.1-rc.2 has no placeholder for the project directory, so `--root` is one absolute path.

dsh starts the server with its own environment minus the `DSH_*` variables and every variable whose name contains `KEY`, `PASSWORD`, `SECRET` or `TOKEN`. Leave out `--allow-model-verifiers` unless you want `memfalsify_audit` and `memfalsify_diff` to send memory and evidence text to external APIs. If you add it, pass each key the verifier reads in an `env:` mapping under the entry's `config`, with a line such as `ANTHROPIC_API_KEY: !!js process.env.ANTHROPIC_API_KEY`: dsh evaluates the expression, so the key stays in your environment and out of the file. That comes from the dsh source and was not tried.

A headless run calls DeepSeek's API with `DEEPSEEK_API_KEY` from the environment, from `.env` in the folder you start in, or from `~/.dsh/.env`, and draws on the balance of the DeepSeek account that owns the key. Each new session also makes one small extra request for its title. Without a key the run exits 1 with `MISSING_CREDENTIAL`. dsh's web profile also offers sign-in with a DeepSeek account, which the trial did not try. Headless runs read neither that sign-in nor a key saved in the web app: the headless profile turns off the rows that read them (`credentials`, `authorization` and `deepseek-account`) unless a patch turns them back on. The `MISSING_CREDENTIAL` message still points to the web app's Models page; for headless runs, set `DEEPSEEK_API_KEY` as above.

## Sources

The manifest fields, commands and paths on this page were checked against these pages and against the `--help` output of Claude Code 2.1.288, Codex 0.162.1, Antigravity CLI 1.5.21 and 1.5.24, and DeepSeek Harness 0.2.1-rc.2:

- Claude Code: [Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces), [Marketplace reference](https://code.claude.com/docs/en/plugins/marketplace-reference), [Plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference), [Plugin loading reference](https://code.claude.com/docs/en/plugins/loading), [Plugin commands reference](https://code.claude.com/docs/en/plugins/cli-reference), [Install and manage plugins](https://code.claude.com/docs/en/plugins/install), [Skills](https://code.claude.com/docs/en/skills), [MCP](https://code.claude.com/docs/en/mcp)
- Codex: [Build skills](https://learn.chatgpt.com/docs/build-skills), [Model Context Protocol](https://learn.chatgpt.com/docs/extend/mcp), [Package your plugin](https://developers.openai.com/plugins/build/plugins)
- Antigravity: [Rules](https://antigravity.google/docs/rules), [Skills](https://antigravity.google/docs/skills), [MCP](https://antigravity.google/docs/mcp), [Headless mode](https://antigravity.google/docs/cli/headless), [Permissions](https://antigravity.google/docs/permissions), [Plugins](https://antigravity.google/docs/plugins), and the documentation and changelog the CLI ships with (`agy changelog`)
- DeepSeek Harness 0.2.1-rc.2: [agent-instructions](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/context/agent-instructions/README.md), [skill-filesystem](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/skill/skill-filesystem/README.md), [mcp-client](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/mcp/mcp-client/README.md), [MCP limits](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/docs/subsystems/mcp.md#limits), [headless](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.1-rc.2/packages/bundle/headless/README.md), and the installed package's source
