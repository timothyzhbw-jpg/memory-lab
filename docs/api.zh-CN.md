# 公开 Python API

[English](api.md) | 中文

从 `memcore`、`memfalsify`、`orgmemory`、`memlab_mcp`、`memlab_ui` 包根导入。`memcore` 的发行包名为
`memlab-core`，`memlab_mcp` 为 `memlab-mcp`，`memlab_ui` 为 `memlab-ui`。每个包通过明确的 `__all__` 列出公开名称，
wheel 中包含 `py.typed`。支持 Python 3.10+。

## 稳定性与语义化版本

公开 Python API 是各包 `__all__` 中的名称、文档中的签名、模型公开字段与方法及文档中的异常。
继承的 `model_dump`、`model_validate`、`model_dump_json` 等方法遵循 Pydantic 自己的契约。
新代码使用包根导入。原定义模块路径继续可用，引用同一对象。各发行包独立拥有 `__version__`。

这是拟定的 1.0 API。0.x 次版本仍可能改变行为，补丁版本做兼容修复。
从 1.0 开始，各发行包独立遵循语义化版本：补丁版本兼容修复、次版本兼容新增、不兼容修改要求
主版本升级。1.0 冻结公开名称、签名与默认值、模型字段名／类型、序列化枚举值、文档中的返回类型
与异常、只读／仅新建的保证。模型回答、模型可用性、生成报告的具体措辞不在冻结范围。

公开名称、参数或字段在删除或不兼容替换前至少经历一个完整次版本的弃用期。
弃用的可调用对象在使用时发出 `DeprecationWarning`，名称与字段在访问／使用时适用地发出警告。
发行说明与此文档会说明替代方案。例如在 1.2 弃用的 API 在 1.3 仍可用，删除要求 2.0。
此次修改没有新增弃用项。

明确内部实现：不在 `__all__` 中的名称、下划线辅助函数、CLI 模块／app 与选项枚举、
`build_verifier`、`preselection`、默认模型常量、报告标题与格式化函数、分词／排序、Git 对象存储
辅助函数、GitHub 映射上下文／锁／游标／apply 内部流程、MCP 工作区与工具注册类，以及网页界面的
请求处理、工作区与页面模块。原有路径保留，但无稳定性承诺。CLI、MCP 与网页界面另有文档。
偶然暴露的子模块属性不是公开导出；原定义模块导入为 `from memfalsify.audit import audit`，
推荐的可调用函数导入为 `from memfalsify import audit`。

## 使用约定

安装所需包后从仓库根目录运行示例。文件路径用 `Path`，组织记忆时间戳必须带时区。
证据偏移以 Unicode 字符计数，哈希覆盖原始字节；完整性不能证明来源真实。
`confined_reads` 需要 POSIX 支持，不支持时抛出 `ValueError`，上下文外保持普通读取行为。
`make_span` 信任给定文本／摘要；`locate_quote`、`verify_entry`、`load_manifest` 读取并检查文件。

记忆 `audit` 默认词法验证、`follow_links=True`、`stale_days=180`、`max_candidates=3`、
`min_coverage=0.5`、`max_judged=None`，无排除项。`exclude=("private/**",)` 排除证据。
`audit_claims` 要求 `memory_file`、`files_read`、`memory_paths` 关键字，可用 `only` 限定输出。
只有人工 `Review` 能确定支持／反对，模型仍是候选。自定义 `Verifier` 提供 `name: str` 和
`judge(claim: str, passage: str) -> Judgment`。包导入不导入 `anthropic`、`typesafe_sdk` 或 `openai`；
构造模型验证器需要 `[llm]`／`[jev]`／`[openai]` 扩展与凭据或注入客户端。`DualVerifier` 保留分歧；
`CascadeVerifier` 在首个判断置信度不足时升级。模型审计显式传入 `min_coverage=0.2, max_judged=8`
与 CLI 预筛选一致。模型失败为 `VerifierError`；证据错误为 `memcore.EvidenceError`；
无效输入为 `ValueError`（包括 Pydantic 验证错误），文件 I/O 可能抛出 `OSError`。
审计不修改记忆。

`memory_diff` 默认比较 base 与工作区，仅用当前证据审计新增／修改项，支持 audit 的时间／
覆盖率／判断次数选项，不含 `max_candidates`／`only`。`memory_history` 默认沿第一父提交链
扫描 100 个提交，报告浅克隆／截断，不跟随文件重命名。`rollback_patch` 默认跟随链接，仅生成
字节或 None，不应用补丁。Git 错误为 `HistoryError`／`GitError`。

`Dataset` 构造时验证引用；有角色变更日志（policy_log）时，还验证每次角色变更在生效时是否获得授权。
`Dataset.load` 可指定 directory、events、policy、evidence、policy_log 路径，默认目录 `.`；没有
`policy-log.jsonl` 表示角色不带生效时间。它核验完整清单，包括 as_of 之后的记录。`replay` 遵守权限，
按参与者在事件生效时持有的角色判断每个事件，未授权事件保留在轨迹中。
组织审计默认 `stale_days=14`，参考时间依次取 as_of、now、当前 UTC。验证错误为 `ValueError`
或 `memcore.EvidenceError`，I/O 可能抛出 `OSError`。回放、解释与审计不写文件。

GitHub `convert` 是纯映射，无 I/O：原始抓取字典、已有事件 ID 映射、证据 ID 集合、`GithubConfig`
输入，`Plan` 输出。计划中的 `Capture` 是渲染后的源文件，不是原始抓取字典。
`run_convert` 默认写入，默认时钟取抓取开始时间；`run_sync` 用提供的 `Client` 抓取并导入，
默认增量同步、当前 UTC 时钟。full、since、issues 互斥。两者返回 `Summary`，须检查 complete，
暂时停止可能产生部分导入。导入仅新建、不修改策略。`dry_run=True` 跳过数据集写入；显式指定
save_capture 仍保存抓取，无写入预览时省略它。永久抓取失败为 `GitHubError`，无效输入为
`ValueError`，证据错误为 `memcore.EvidenceError`，I/O 为 `OSError`。默认传输仅向 GitHub API
来源发送凭据并拒绝重定向，自定义 `Transport` 须保持该边界。`Client.get/get_json/pages`
是低层请求方法，其中 `Stopped` 表示暂时停止。

`create_server` 注册只读工具，不启动传输。需要安装 `memlab-mcp`、现有根目录与 POSIX 支持，
否则抛出 `ValueError`。返回服务器的服务 API 由 MCP SDK 定义。

## 示例

### 证据与限制读取

```python
from pathlib import Path
from memcore import confinement_supported, confined_reads, locate_quote, read_file_text

root = Path("examples/memfalsify/evidence").resolve()
span = locate_quote(root, "docs/database.md", "PostgreSQL 16")
print(span.location, span.sha256)
if confinement_supported():
    with confined_reads(root):
        print(read_file_text(root / "docs/database.md"))
```

### 记忆审计

```python
from datetime import date
from pathlib import Path
from memfalsify import LexicalVerifier, audit, parse_memory, to_markdown

memory = Path("examples/memfalsify/MEMORY.md")
claims, files = parse_memory(memory)
report = audit(memory, Path("examples/memfalsify/evidence"),
               reviews=Path("examples/memfalsify/reviews.jsonl"),
               verifier=LexicalVerifier(), as_of=date(2026, 10, 10))
print(to_markdown(report))
print(report.model_dump_json(indent=2))
```

### Git 历史与回滚（需要本地仓库）

```python
from pathlib import Path
from memfalsify import diff_to_markdown, memory_diff, memory_history, rollback_patch

# Requires a Git repository containing this memory file and revision.
memory = Path("MEMORY.md")
changes = memory_diff(memory, base="HEAD~1", evidence_root=Path("evidence"))
print(diff_to_markdown(changes))
history = memory_history(memory, max_commits=50)
# Substitute a claim ID from the memory/history report.
restoration = rollback_patch(memory, claim="m-1a2b3c4d", to="HEAD~1")
# restoration.patch is UTF-8 bytes or None; review before applying externally.
```

### 组织记忆

```python
from pathlib import Path
from orgmemory import Dataset, audit, audit_markdown, explain, replay, validate

dataset = Dataset.load(Path("examples/orgmemory/feature-a"))
validate(dataset.events, dataset.evidence)
result = replay(dataset)
print(explain(result, "Feature A"))
print(audit_markdown(audit(dataset)))
```

### 离线转换（需要自己的抓取与现有目录）

```python
from pathlib import Path
from orgmemory import run_convert

# Use a capture you recorded yourself and an existing dataset directory.
preview = run_convert(Path("dataset"), Path("capture.json"), dry_run=True)
print(preview.lines())
# Omit dry_run=True for a create-only import.
```

### GitHub 同步（执行时联网）

```python
from pathlib import Path
from orgmemory import Client, PersistentTransport, run_sync, token_from_env

# This example performs network requests when executed.
with PersistentTransport() as transport:
    client = Client(transport, token_from_env(), max_wait=60)
    summary = run_sync(Path("dataset"), "owner/repo", client, dry_run=True)
    print(summary.complete, summary.events_appended)
```

### 构建 MCP 服务器

```python
from pathlib import Path
from memlab_mcp import create_server

server = create_server(root=Path("examples"), allow_model_verifiers=False)
# Start serving separately through the installed MCP SDK or CLI.
```

### 构建本地网页界面

```python
from pathlib import Path
from memlab_ui import create_server

server = create_server(root=Path("examples"), port=0)
print(server.server_address)  # ('127.0.0.1', <a free port>)
server.server_close()  # or server.serve_forever() to answer requests
```

需要安装 `memlab-ui`。`create_server` 只绑定 127.0.0.1；`host` 为其他值、根目录不是目录或平台不支持
POSIX 限制读取时抛出 `ValueError`，端口无法绑定时抛出 `OSError`。返回尚未开始服务的标准库
`ThreadingHTTPServer`。页面、安全规则与命令行见 [ui.zh-CN.md](ui.zh-CN.md)。

## 导出参考

下表列出所有公开名称。模型字段以类型定义为准，可通过 Pydantic `model_fields` 查看；
Change、Rollback、Capture、Plan、Summary 使用 dataclass 字段。完整函数签名列在表后。
签名中的 _now 表示当前 UTC，是内部默认实现，不是公开名称。


### `memcore`

| API | 用途 |
|---|---|
| `memcore.EvidenceError` | 证据缺失、被修改或越界时抛出的 ValueError。 |
| `memcore.EvidenceSpan` | 不可变的精确引用：路径、SHA-256、字符偏移、行号、可选的来源信息，以及转写稿或 OCR 旁车文件段落的 MediaRef；citation 给出 `clip.mp4#t=12.5,17` 或 `路径:行号`。 |
| `memcore.ManifestEntry` | 经过验证的 evidence.jsonl 记录，包含 ID、必填的来源信息，以及仅用于转写稿或 OCR 旁车文件引用的 locator。 |
| `memcore.MediaRef` | 不可变的旁车文件段落在媒体文件中的位置：kind（transcript 或 ocr）、媒体路径或 None、locator（t=起,止 或 page=N&xywh=X,Y,W,H），以及媒体文件在场且匹配时的 SHA-256。 |
| `memcore.Sidecar` | 已解析并绑定到媒体文件的转写稿或 OCR 旁车文件：媒体路径和 media_sha256（不在场时为 None）、units（带 start、end、locator 的字幕条目或文本行），以及返回 MediaRef 的 ref(unit)。 |
| `memcore.SidecarError` | 旁车文件格式错误、过期、未绑定或有歧义时抛出的 ValueError；消息不回显文件内容。 |
| `memcore.__version__` | 已安装发行包的版本字符串。 |
| `memcore.append_jsonl` | 将一个字典以 UTF-8/LF JSONL 追加写入；父目录须已存在。 |
| `memcore.confined_reads` | 固定根目录、在读取时防止符号链接竞态的上下文管理器；不支持的平台抛出 ValueError。 |
| `memcore.confinement_root` | 返回当前限制读取的根目录；无上下文时返回 None。 |
| `memcore.confinement_supported` | 检查 POSIX O_NOFOLLOW 与 dir_fd 是否可用。 |
| `memcore.line_of` | 返回 Unicode 字符偏移所在的行号，从 1 开始。 |
| `memcore.load_json` | 从 str 或 bytes 解析一个 JSON 值；格式错误、对象键重复、非 UTF-8 字节和嵌套过深都抛出 ValueError。 |
| `memcore.load_manifest` | 验证全部记录并返回 ID → EvidenceSpan；路径相对于清单所在目录。 |
| `memcore.load_sidecar` | 解析旁车文件的已解码文本并绑定到媒体文件；媒体文件在场时必须与记录的 source_sha256 一致。siblings 和 hashes 是可选的目录列表和哈希缓存。 |
| `memcore.locate_quote` | 定位根目录下 UTF-8 文件中的首个逐字匹配引用；在旁车文件中引用必须位于同一个字幕条目或同一行内（给出 locator 时为该位置），引用会记录 MediaRef。可选来源参数传给 EvidenceSpan。 |
| `memcore.make_span` | 用文本、摘要及 [start, end) Unicode 偏移构建引用；不读取文件或计算哈希。 |
| `memcore.open_text` | 只读文本上下文管理器；默认 UTF-8，遵守 confined_reads。 |
| `memcore.read_file_bytes` | 从 Path 读取字节，遵守当前 confined_reads 上下文。 |
| `memcore.read_file_text` | 从 Path 读取文本；默认编码 UTF-8，遵守 confined_reads。 |
| `memcore.read_jsonl` | 迭代返回（从 1 开始的行号、字典）；忽略空行，拒绝无效记录。 |
| `memcore.read_text` | 读取根目录内的相对证据路径，返回（原始字节的 SHA-256、UTF-8 文本）。 |
| `memcore.resolve_inside` | 解析根目录内的相对路径；拒绝绝对路径与符号链接越界。 |
| `memcore.sha256_bytes` | 返回字节的十六进制 SHA-256 摘要。 |
| `memcore.sidecar_format` | 对旁车文件名（.vtt、.srt、.ocr.json）返回 "vtt"、"srt" 或 "ocr"，否则返回 None。 |
| `memcore.verify_entry` | 在根目录下核验 ManifestEntry 并返回验证后的引用。 |
| `memcore.walk_files` | 返回（目录、可修改的子目录列表、文件列表）；支持剪枝与 OSError 回调。限制读取时目录为 Path，普通 os.walk 时为字符串。 |

```python
append_jsonl(path: Path, record: dict) -> None
confined_reads(root: Path) -> Iterator[None]
confinement_root() -> Path | None
confinement_supported() -> bool
line_of(text: str, offset: int) -> int
load_json(data: str | bytes) -> Any
load_manifest(manifest: Path) -> dict[str, EvidenceSpan]
load_sidecar(root: Path, relative: str, text: str, siblings: Iterable[str] | None=None, hashes: dict[Path, str] | None=None) -> Sidecar
locate_quote(root: Path, relative: str, quote: str, locator: str | None=None, **provenance: Any) -> EvidenceSpan
make_span(relative: str, digest: str, text: str, start: int, end: int, **provenance: Any) -> EvidenceSpan
open_text(path: Path, encoding: str='utf-8') -> AbstractContextManager[TextIO]
read_file_bytes(path: Path) -> bytes
read_file_text(path: Path, encoding: str='utf-8') -> str
read_jsonl(path: Path) -> Iterator[tuple[int, dict]]
read_text(root: Path, relative: str) -> tuple[str, str]
resolve_inside(root: Path, relative: str) -> Path
sha256_bytes(data: bytes) -> str
sidecar_format(name: str) -> str | None
verify_entry(entry: ManifestEntry, root: Path) -> EvidenceSpan
walk_files(path: Path, onerror: Callable[[OSError], None] | None=None) -> Iterator[tuple[str | Path, list[str], list[str]]]
```

### `memfalsify`

| API | 用途 |
|---|---|
| `memfalsify.ATTENTION` | 严格审计计数的冻结状态集合：challenged、conflicted、candidate_counterevidence、disputed。 |
| `memfalsify.AuditReport` | 只读审计结果，包含发现、状态计数、各模型后端的 API 用量（verifier_stats）、跳过的证据、局限，以及 dismissed：按审核人统计的人工排除候选数（没有时 JSON 里不出现这个字段）。 |
| `memfalsify.AuditSet` | 审计一个目录的结果：选中的文件、汇总的状态计数、按顺序每个文件一份 AuditReport，以及查找文件时跳过的位置（not_searched）。不带 MEMORY 参数的 `memfalsify audit --format json` 输出的就是它。 |
| `memfalsify.CascadeVerifier` | 构造参数为 first、second、accept_at=0.8；首个验证器置信度不足时升级。judge_many 先让 first 判断全部片段，再让 second 判断其中没把握的；usage() 合并两个后端的用量。 |
| `memfalsify.Change` | 不可变比较结果：类型、新旧 Claim、相似度及移动标记。 |
| `memfalsify.Claim` | 解析后的记忆，包含稳定 ID、文本、路径、行号、章节、重复位置，以及所在文件格式规定的 frontmatter 元数据（例如 Cursor 规则的 globs）。 |
| `memfalsify.ClaimChange` | 可序列化的差异项，包含新旧 ClaimVersion 与可选审计状态。 |
| `memfalsify.ClaimHistory` | 当前记忆的引入提交、最后修改及可选的被替换版本。 |
| `memfalsify.ClaimVersion` | 某修订中的记忆文本与位置；of(claim) 从 Claim 构建。 |
| `memfalsify.CommitInfo` | 用于溯源的提交标识、时间、作者及主题。 |
| `memfalsify.DiffReport` | 修订比较及新增／修改记忆的审计；attention 统计严格状态。 |
| `memfalsify.DualVerifier` | 用 first 与 second 构造；不一致时返回 disputed 并保留双方意见。judge_many 让每个后端各判断一遍；usage() 合并两个后端的用量。 |
| `memfalsify.EvidenceFinding` | 候选或人工确认的关系、理由、各验证器意见及证据引用。关系 unrelated 只出现在 Finding.dismissed 里。 |
| `memfalsify.Finding` | 单条记忆的状态、证据、问题、建议操作、所在文件的 frontmatter 元数据，以及 dismissed：人工排除的文字（没有时 JSON 里不出现这个字段）。 |
| `memfalsify.GitError` | HistoryError 子类，带经过清理的 summary 与底层诊断消息。 |
| `memfalsify.HistoryError` | Git 历史操作无效或不可用时的 ValueError。 |
| `memfalsify.HistoryReport` | 当前及已删除记忆的来源、已扫描提交和扫描局限。 |
| `memfalsify.Issue` | 措辞、时间、冲突、重复或路径缺失问题，包含类型与详情。 |
| `memfalsify.JevVerifier` | 构造参数为 model、可选 SDK client、threshold=0.5；仅构造时导入 typesafe_sdk。usage() 报告请求数和 token 数。 |
| `memfalsify.Judgment` | 关系、理由、验证器名称、可选置信度及嵌套意见。 |
| `memfalsify.LLMVerifier` | 构造参数为 model、可选 client、effort="low"、fallbacks=None，以及仅限关键字的 batch=False（Message Batches API）、progress 和 sleep；仅构造时导入 anthropic。缓存提示前缀；judge_many 和 usage() 供审计使用。 |
| `memfalsify.LexicalVerifier` | 离线验证器；覆盖阈值 related=0.6、support=0.75。 |
| `memfalsify.MemoryFormat` | 不可变的智能体指令文件格式：名称（例如 cursor-rule）、读取它的智能体，以及作为记忆元数据保留的 frontmatter 字段。 |
| `memfalsify.OpenAICompatVerifier` | 构造参数为 model（必填）、provider="openai"（预设的 base URL 和密钥变量：openai、grok、deepseek、gemini、ollama）、覆盖用的 base_url 和 api_key_env（变量名，绝不是密钥本身）、可选 client，以及仅限关键字的 response_format（json_schema、json_object 或 text；provider 为 deepseek 且使用预设 URL 时默认 json_object，否则为 json_schema（deepseek 加上显式 base_url 时也是））；仅构造时导入 openai，并从指定的环境变量读取密钥。无法使用的回答记为无判断（unrelated）；服务商的错误文本从不显示。usage() 报告请求数和 token 数。 |
| `memfalsify.Proposal` | 建议操作及原因；replacement 始终为 None。 |
| `memfalsify.Relation` | Literal 类型：supports、contradicts、unrelated、disputed。 |
| `memfalsify.RemovedClaim` | 已删除记忆版本及删除该记忆的提交。 |
| `memfalsify.Review` | 人读过一段文字后的判断：记忆 ID、关系（supports、contradicts，或 unrelated：排除一条候选，不把记忆标成任何一边）、路径、引用、审核人及可选备注。 |
| `memfalsify.Revision` | 修订标签、解析后的提交（工作区为 None）及读取的文件。 |
| `memfalsify.Rollback` | 补丁结果：字节或 None，以及消息；不应用补丁。 |
| `memfalsify.Skipped` | 被跳过的证据路径及原因。 |
| `memfalsify.Status` | 七种审计状态值的 Literal 类型。 |
| `memfalsify.Verifier` | 协议：name: str 及 judge(claim: str, passage: str) → Judgment。如果实现了可选的 judge_many(pairs, max_concurrency) 和 usage() → list[VerifierStats]，审计会使用它们。 |
| `memfalsify.VerifierError` | SDK、凭据不可用或模型判断失败时的 RuntimeError。 |
| `memfalsify.VerifierStats` | 单个模型后端的 API 用量：请求数、批量请求数、输入和输出 token，以及提示缓存的写入和读取（不支持缓存时为 None）。 |
| `memfalsify.__version__` | 已安装发行包的版本字符串。 |
| `memfalsify.audit` | 解析记忆并用可选的证据与人工审核记录进行审计；不修改记忆。max_concurrency 限制同时进行的验证器调用数（默认 1）。记忆文件位于 evidence_root 之内时，check_references（默认 True）会加上 missing_reference 问题。 |
| `memfalsify.audit_claims` | 审计已解析的记忆；only= 限定输出，但审核与冲突检查仍使用全部记忆。memory_paths 不作为证据。 |
| `memfalsify.audit_directory` | 审计一个目录里 discover 找到的每个指令文件和顶层的 MEMORY.md，对照 evidence_root（默认就是这个目录），按路径排序；一个都没有时返回 files 为空的 AuditSet。多个文件里相同的记忆只报告一次。check_references 见 audit。不修改记忆。 |
| `memfalsify.audit_staged` | 用工作区里的证据审计 git 暂存区（index）中记忆文件的每条记忆（链接的 .md 文件也从暂存区读取）；不修改记忆。 |
| `memfalsify.claim_id` | 返回规范化文本的记忆 ID。 |
| `memfalsify.compare` | 按 ID、章节及词语相似度确定性比较两组 Claim。 |
| `memfalsify.detect` | 按精确且区分大小写的文件名和所在目录（CLAUDE.md、AGENTS.md、GEMINI.md、.cursor/rules/*.mdc、.github/copilot-instructions.md 等）返回路径的 MemoryFormat；其他文件按普通 Markdown 处理。 |
| `memfalsify.diff_to_markdown` | 将 DiffReport 渲染为 Markdown。 |
| `memfalsify.history_to_markdown` | 将 HistoryReport 渲染为 Markdown。 |
| `memfalsify.judge_all` | 按顺序判断（记忆、片段）对：验证器有 judge_many 时交给它，否则每次最多并发 max_concurrency 个 judge 调用。 |
| `memfalsify.load_reviews` | 根据记忆 ID 映射验证人工审核记录及其逐字引用；传入 skipped= 时，被输入路径策略排除的审核证据记录到该列表而不是抛出异常，记忆或引文已不在的排除记录也一样。 |
| `memfalsify.memory_diff` | 比较 base 与 head、工作区，或 staged=True 时的 git 暂存区，只用当前证据审计新增或修改的记忆。 |
| `memfalsify.memory_history` | 沿 HEAD 第一父提交链溯源记忆；max_commits 默认 100。 |
| `memfalsify.parse_memory` | 返回（去重后的记忆、已读文件）；follow_links=True 跟随记忆目录内的本地 Markdown 链接。名字像 Markdown、实际却是指向非 Markdown 文件的符号链接（例如 `AGENTS.md -> mcp_config.json`）会被输入路径策略排除（`memcore.paths.NOT_MARKDOWN`）。传入 skipped= 时，被输入路径策略排除的记忆文件或链接文件记录到该列表而不读取。 |
| `memfalsify.parse_text` | 解析给定文本与显示路径，返回（记忆、链接目标和 @file.md 导入），不读取文件；跳过 frontmatter，fmt（默认普通 Markdown）决定保留哪些元数据字段。 |
| `memfalsify.resolve_commit` | 在仓库目录内将经过验证的修订解析为提交 ID。 |
| `memfalsify.rollback_patch` | 生成恢复 to 修订中记忆措辞的补丁；接受旧 ID 或当前 ID。 |
| `memfalsify.to_markdown` | 把 AuditReport 渲染为 Markdown；scrub=True 时还会去掉引用的记忆和证据文本中的终端控制符和双向文本控制符。 |

```python
audit(memory_file: Path, evidence_root: Path | None=None, reviews: Path | None=None, verifier: Verifier | None=None, as_of: date | None=None, stale_days: int=180, follow_links: bool=True, max_candidates: int=3, min_coverage: float=0.5, max_judged: int | None=None, exclude: Iterable[str]=(), max_concurrency: int=1, check_references: bool=True) -> AuditReport
audit_claims(claims: list[Claim], *, memory_file: str, files_read: list[str], memory_paths: Iterable[Path], evidence_root: Path | None=None, reviews: Path | None=None, verifier: Verifier | None=None, as_of: date | None=None, stale_days: int=180, max_candidates: int=3, min_coverage: float=0.5, max_judged: int | None=None, exclude: Iterable[str]=(), only: Iterable[str] | None=None, max_concurrency: int=1) -> AuditReport
audit_directory(directory: Path=Path('.'), evidence_root: Path | None=None, reviews: Path | None=None, verifier: Verifier | None=None, as_of: date | None=None, stale_days: int=180, follow_links: bool=True, max_candidates: int=3, min_coverage: float=0.5, max_judged: int | None=None, exclude: Iterable[str]=(), max_concurrency: int=1, progress: Callable[[str], None] | None=None, check_references: bool=True) -> AuditSet
audit_staged(memory_file: Path, *, follow_links: bool=True, evidence_root: Path | None=None, reviews: Path | None=None, verifier: Verifier | None=None, as_of: date | None=None, stale_days: int=180, min_coverage: float=0.5, max_judged: int | None=None, exclude: Iterable[str]=()) -> AuditReport
claim_id(text: str) -> str
compare(base: list[Claim], head: list[Claim]) -> list[Change]
detect(path: str | PurePath) -> MemoryFormat
diff_to_markdown(report: DiffReport) -> str
history_to_markdown(report: HistoryReport) -> str
judge_all(verifier: Verifier, pairs: Sequence[tuple[str, str]], max_concurrency: int=1) -> list[Judgment]
load_reviews(path: Path, evidence_root: Path | None, claims: dict[str, Claim], *, skipped: list[Skipped] | None=None) -> dict[str, list[EvidenceFinding]]
memory_diff(memory_file: Path, base: str, head: str | None=None, *, follow_links: bool=True, evidence_root: Path | None=None, reviews: Path | None=None, verifier: Verifier | None=None, as_of: date | None=None, stale_days: int=180, min_coverage: float=0.5, max_judged: int | None=None, exclude: Iterable[str]=(), max_concurrency: int=1, staged: bool=False) -> DiffReport
memory_history(memory_file: Path, max_commits: int=100, follow_links: bool=True) -> HistoryReport
parse_memory(memory_file: Path, follow_links: bool=True, *, skipped: list[Skipped] | None=None) -> tuple[list[Claim], list[Path]]
parse_text(text: str, display: str, fmt: MemoryFormat=MARKDOWN) -> tuple[list[Claim], list[str]]
resolve_commit(directory: Path, rev: str) -> str
rollback_patch(memory_file: Path, claim: str, to: str, follow_links: bool=True) -> Rollback
to_markdown(report: AuditReport, *, scrub: bool=False) -> str
```

### `orgmemory`

| API | 用途 |
|---|---|
| `orgmemory.Action` | 八种事件操作的 Literal 类型。 |
| `orgmemory.AuditFinding` | 决策流程发现，包含类型、严重程度、议题、事件、引用，以及它引用的角色变更（仅限带生效时间的角色）。 |
| `orgmemory.AuditReport` | 只读决策流程报告，包含回放计数、发现、严重程度和类型计数；角色带生效时间时还有 dated_policy。 |
| `orgmemory.Capture` | 渲染后的源文件字节、相对路径及清单项；不是原始抓取字典。 |
| `orgmemory.Change` | 一个议题在某段时间内的一项变化：类型（决定、待审批或复议的开启与了结、风险、依赖、冲突、未授权尝试）、说明、决定前后的状态，以及引用的事件。 |
| `orgmemory.ChangesReport` | 只读报告：from_time（不含）到 to_time（含）之间发生了什么变化，包括事件与议题计数、各类型变化数和每个议题的变化。 |
| `orgmemory.CitedEvent` | 事件元数据及其精确证据引用。 |
| `orgmemory.Client` | 用 transport 与 token 构造；可选 max_wait=3600、sleep、clock、progress。get/get_json/pages 发起限制来源的请求。 |
| `orgmemory.Conflict` | 记录同刻决策、决策反转或无效替代。 |
| `orgmemory.Dataset` | 由事件、Policy、已验证证据和可选的 policy_log（PolicyChange 列表）构造；load(directory=...) 读取并验证数据集文件，存在 policy-log.jsonl 时也会读取。 |
| `orgmemory.DatedPolicy` | 回放或审计中带生效时间的角色：policy.json 的 as_of 基线（或 None），以及截止时间前已应用的 RoleChange 记录。 |
| `orgmemory.Decision` | 授权决策、参与者角色、时间及证据引用。 |
| `orgmemory.DecisionRecord` | 以架构决策记录（ADR）表示的一个议题的当前授权决定：ADR 状态、当前状态、该决定及更早的决定、背景事件、未结请求、依赖、被忽略的尝试、冲突、可改变它的角色，以及所有提到的事件。 |
| `orgmemory.Dependency` | DecisionRecord 中的一项依赖：议题、其当前状态（没有事件时为 None）以及声明它的依赖事件。 |
| `orgmemory.Event` | 已验证的事件，包含带时区时间、参与者、操作、议题及证据 ID。 |
| `orgmemory.FetchProgress` | 可选的节流进度报告器，支持注入 clock 与 stream；update/rate_limit 报告进度。 |
| `orgmemory.GitHubError` | GitHub 永久失败，带可选 HTTP 状态。 |
| `orgmemory.GithubConfig` | github.json 标签到操作的配置；key(name) 不区分大小写查找标签。 |
| `orgmemory.PendingChange` | 被忽略的未授权决策尝试及原因。 |
| `orgmemory.PersistentTransport` | 可复用 HTTPS 传输／上下文管理器；timeout=30，支持注入 connection_factory/env，close() 释放资源。 |
| `orgmemory.Plan` | 纯转换结果，包含事件、抓取文件、引用、漂移、跳过项及计数。 |
| `orgmemory.Policy` | 参与者角色（从可选的 as_of 起生效的基线）与动作权限（包括 manage_roles）；roles/allows/permitted/decision_roles 提供权限检查。 |
| `orgmemory.PolicyChange` | 不可变的 policy-log.jsonl 记录：id、带时区的时间戳、actor、grant 或 revoke_role、subject_actor、role、证据 ID 和可选的 note。 |
| `orgmemory.RecordEvent` | DecisionRecord 提到的 CitedEvent，附带 note、dependency、supersedes 目标，以及它是否发生在决定之后。 |
| `orgmemory.ReplayResult` | 各议题状态与事件审计轨迹，可按 as_of 截止；只有角色带生效时间时才有 dated_policy。 |
| `orgmemory.Risk` | 风险事件、参与者及备注。 |
| `orgmemory.RoleChange` | 回放实际应用的一条角色变更：谁在何时改变了谁的角色、操作者当时的角色、变更前后的角色，以及引用的证据。 |
| `orgmemory.Stopped` | 暂时停止抓取；高层 sync 可能返回不完整的 Summary。 |
| `orgmemory.SubjectChanges` | 一个议题在该时间段前后的状态（之前没有事件时为 None）及其变化。 |
| `orgmemory.SubjectState` | 当前授权状态、风险、依赖、待批准项、决策及冲突。 |
| `orgmemory.Summary` | GitHub 导入的抓取／计划、追加计数、游标及完整性；lines() 返回显示文本。 |
| `orgmemory.TrailEntry` | 单个回放事件的结果及前后状态。 |
| `orgmemory.Transport` | 可调用类型，输入 URL 与请求头，返回（HTTP 状态、响应头、字节）。 |
| `orgmemory.__version__` | 已安装发行包的版本字符串。 |
| `orgmemory.adr_markdown` | 把一个 DecisionRecord 渲染为 Markdown 格式的 ADR：Status、Context、Decision、Consequences，以及带逐字引用和完整哈希的 Evidence。 |
| `orgmemory.audit` | 通过回放审计 Dataset；as_of/now 选择参考时间，stale_days 默认 14。 |
| `orgmemory.audit_markdown` | 将决策流程 AuditReport 渲染为 Markdown。 |
| `orgmemory.changes` | 在 start 和 end 两个时间点回放 Dataset，按议题报告 start 之后到 end（含）为止的事件带来的变化；不写文件。 |
| `orgmemory.changes_markdown` | 把 ChangesReport 渲染为 Markdown：先是汇总表，再是每个议题的变化及引用证据。 |
| `orgmemory.convert` | 将原始抓取字典、已有事件／证据 ID 及 GithubConfig 纯映射为 Plan；无 I/O。 |
| `orgmemory.decision_records` | 回放 Dataset（可只到 as_of 为止），返回（回放的议题数，每个有当前授权决定的议题一个 DecisionRecord）；不写文件。 |
| `orgmemory.decisions_csv` | 把 DecisionRecord 渲染为一张 CSV 表（每条记录一行，电子表格公式会被中和）。 |
| `orgmemory.explain` | 从 ReplayResult 渲染某个议题的状态与决策来源。 |
| `orgmemory.load_events` | 解析事件 JSONL，验证错误带行号。 |
| `orgmemory.load_policy_log` | 解析 policy-log.jsonl，验证错误会标出行号。 |
| `orgmemory.replay` | 按权限策略确定性回放已验证 Dataset，可指定带时区的 as_of 截止时间。 |
| `orgmemory.run_convert` | 离线应用保存的抓取结果，仅新建；dry_run 预览而不写入。 |
| `orgmemory.run_sync` | 通过提供的 Client 抓取并导入 GitHub；支持 full/since/issues、save_capture 与 dry_run。 |
| `orgmemory.to_markdown` | 将 ReplayResult 渲染为 Markdown。 |
| `orgmemory.token_from_env` | 从 env 读取首个非空 GITHUB_TOKEN 或 GH_TOKEN；省略 env 时读取 os.environ。 |
| `orgmemory.urllib_transport` | 构建限制来源的传输；默认 opener 拒绝重定向，timeout=30。 |
| `orgmemory.validate` | 在完整日志范围内检查事件 ID 唯一性、证据引用与取代目标，以及角色变更日志的 ID（唯一、不与事件 ID 相同、不以 gh: 开头）和证据。 |

```python
adr_markdown(record: DecisionRecord) -> str
audit(dataset: Dataset, as_of: Optional[datetime]=None, stale_days: int=14, now: Optional[datetime]=None) -> AuditReport
audit_markdown(report: AuditReport) -> str
changes(dataset: Dataset, start: datetime, end: datetime) -> ChangesReport
changes_markdown(report: ChangesReport) -> str
convert(capture: dict, existing: dict[str, Event], evidence_ids: set[str], config: GithubConfig) -> Plan
decision_records(dataset: Dataset, as_of: Optional[datetime]=None) -> tuple[int, list[DecisionRecord]]
decisions_csv(records: list[DecisionRecord]) -> str
explain(result: ReplayResult, subject: str) -> str
load_events(path: Path) -> list[Event]
load_policy_log(path: Path) -> list[PolicyChange]
replay(dataset: Dataset, as_of: datetime | None=None) -> ReplayResult
run_convert(dataset: Path, capture_path: Path, *, dry_run: bool=False, now: Callable[[], datetime] | None=None) -> Summary
run_sync(dataset: Path, repo: str, client: Client, *, full: bool=False, since: datetime | None=None, issues: list[int] | None=None, save_capture: Path | None=None, dry_run: bool=False, now: Callable[[], datetime]=_now) -> Summary
to_markdown(result: ReplayResult) -> str
token_from_env(env: Mapping[str, str] | None=None) -> str | None
urllib_transport(opener: urllib.request.OpenerDirector | None=None, timeout: float=30) -> Transport
validate(events: list[Event], evidence: dict[str, EvidenceSpan], policy_log: Iterable[PolicyChange]=()) -> None
```

### `memlab_mcp`

| API | 用途 |
|---|---|
| `memlab_mcp.__version__` | 已安装发行包的版本字符串。 |
| `memlab_mcp.create_server` | 构建只读 MCPServer，root="."、allow_model_verifiers=False；不启动服务。要求支持 POSIX 限制读取。openai_model、openai_provider、openai_base_url、openai_api_key_env 和 openai_response_format 配置 openai 验证器（即服务器的 --openai-* 参数），工具参数无法更改；值不合法时抛出 ValueError。 |

```python
create_server(root: Path | str='.', allow_model_verifiers: bool=False, openai_model: Optional[str]=None, openai_provider: Optional[str]=None, openai_base_url: Optional[str]=None, openai_api_key_env: Optional[str]=None, openai_response_format: Optional[str]=None) -> MCPServer
```

### `memlab_ui`

| API | 用途 |
|---|---|
| `memlab_ui.__version__` | 已安装发行包的版本字符串。 |
| `memlab_ui.create_server` | 把只读网页界面绑定到 127.0.0.1，root="."、port=0（空闲端口）、allow_model_verifiers=False；不启动服务。拒绝其他主机。要求支持 POSIX 限制读取。 |

```python
create_server(root: Path | str='.', port: int=0, allow_model_verifiers: bool=False, host: str='127.0.0.1') -> ThreadingHTTPServer
```
