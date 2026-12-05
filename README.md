<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.png">
    <img src="assets/logo.png" alt="Memory Lab" width="420">
  </picture>
</p>

# Memory Lab: Verified Memory Infrastructure for AI Agents

English | [中文](README.zh-CN.md)

[![CI](https://github.com/timothyzhbw-jpg/memory-lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/timothyzhbw-jpg/memory-lab/actions/workflows/ci.yml) [![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE) [![Python 3.10 to 3.13](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)](.github/workflows/ci.yml)

Agent memory tools mostly store and retrieve. This project is about **keeping what an agent remembers true**: every memory should have evidence, a place in time, and a traceable origin, and information without authority should not be able to change the current state.

The [15-minute tutorial](docs/tutorial.md) walks through both tools on a temporary copy of `examples/`.

How the two tools connect: [docs/architecture.md](docs/architecture.md) states the relationship and maps a MemFalsify finding to an orgmemory event, field by field. [examples/closed-loop](examples/closed-loop/README.md) runs the whole chain on synthetic data with one command, from a line in `MEMORY.md` to who approved it and whether they were allowed to.

`Remember → Verify → Challenge → Resolve → Evolve`

It contains two independent tools that share one evidence core. MemFalsify asks whether a memory is backed by evidence, and orgmemory asks who put it there and whether they were allowed to, because writing a memory is itself an organizational decision:

| | **MemFalsify** | **Verified Organizational Memory** (`orgmemory`) |
|---|---|---|
| Question | *Is this memory backed by evidence?* | *Is this the current, authorized state?* |
| Input | `MEMORY.md` or an agent's instruction files (`CLAUDE.md`, `AGENTS.md`, Cursor, Copilot, Gemini, Windsurf, Antigravity, DeepSeek Harness) + a directory of evidence files | Event log + role policy + evidence manifest |
| Output | Audit report: cited quotes, issues, proposed actions | Current state per subject, decision provenance, audit trail, decision-process audit, ADR export |
| Writes | Nothing in your memory or evidence: only the report you ask for, the demo `init` writes, and the files `evidence from-git` writes to `--output` | Nothing on replay or audit; `append` and the GitHub and Jira importers only append; `export` only creates new files outside the dataset |

By default everything runs offline with no API keys; optional model verifiers (Claude and TypeSafe AI's Jev) can be switched on. Python 3.10+, Apache-2.0.

```text
        Claude Code / Codex / other agents  (skills/)
                          │
          ┌───────────────┴───────────────┐
          ▼                               ▼
     MemFalsify                     orgmemory
  evidence support for          state + authority for
  remembered claims             organizational decisions
          └───────────────┬───────────────┘
                          ▼
           memcore: hashed, exact-quote evidence
```

## Quick start

From a fresh checkout to a first report, offline and with no API key. Nothing is on PyPI yet, so the first block installs from a checkout (Python 3.10+):

```bash
git clone https://github.com/timothyzhbw-jpg/memory-lab && cd memory-lab
python -m venv .venv && source .venv/bin/activate
pip install -e packages/memcore -e packages/memfalsify -e packages/orgmemory
```

```bash
memfalsify init demo && cd demo && memfalsify audit
```

The report shows one claim the evidence seems to contradict, with both quotes, one claim with supporting evidence, and one with no evidence. In your own repository, a plain `memfalsify audit` checks every agent instruction file it finds, plus `MEMORY.md`, against the rest of the repository. [docs/quickstart.md](docs/quickstart.md) explains the report and the next steps, including `memfalsify evidence from-git`, which turns commit messages into evidence.

The examples below run from the root of the checkout. Install only what you need: `memcore` plus either tool works on its own.

Prefer a browser? `pip install -e packages/memlab-ui` and `memlab-ui --root examples` open a local, read-only page for both tools (see [*Web page*](#web-page)). It needs macOS or Linux: on Windows it exits with code 2, like the MCP server.

### MemFalsify: audit a MEMORY.md

```bash
cd examples/memfalsify
memfalsify audit MEMORY.md --evidence evidence --reviews reviews.jsonl --as-of 2026-10-10
```

The example memory holds ten claims about a fictional service. The audit ([full report](examples/memfalsify/report.md)) finds:

| Memory | Result | Why |
|---|---|---|
| Feature A (bulk export) is approved for the November release. | **challenged** | A reviewer confirmed the decision log: *"Product manager rejects Feature A…"*; also conflicts with another memory |
| The public API rate limit is 100 requests per minute. | possible counterevidence | `docs/api.md:3` says 60 |
| The main database runs PostgreSQL 15. | possible counterevidence | `docs/database.md:3` says 16 |
| Deployments always go through the staging cluster. | possible counterevidence, overgeneralization | An incident note records a hotfix that skipped staging |
| The bulk export will ship next week. | no evidence, relative time | "next week" relative to when? |
| 2026-03-02: Feature B was postponed to Q3. | no evidence, possibly stale | Over 180 days old |
| We probably use squash merges for pull requests. | possible support, inference marker | `CONTRIBUTING.md` agrees, but the memory is phrased as a guess |
| Bulk export depends on the billing schema migration. | **supported**, duplicate | Confirmed by a reviewer; stated in two files |

Every quote carries `path:line`, character offsets and the SHA-256 of the file it came from. A whiteboard photo in the evidence folder is listed as skipped, not guessed at: media counts as evidence only through a transcript or OCR sidecar you provide (see [*Transcripts and OCR*](#transcripts-and-ocr)).

Chinese memories work too, without a segmentation dictionary or any extra dependency:

- Chinese text is matched by overlapping character pairs and triples, and a Chinese claim's coverage counts characters, so the claim and the source need not split words the same way.
- Quantities are compared as numbers: Chinese numerals before a measure word (三个月, 两名), 万/亿/千 amounts (1200万, 一千二百万), percentages (百分之十, 一成), halves (半小时, 一年半), dates such as 2026年3月2日, and full-width digits and punctuation (１２０，ＡＰＩ). 第四季度 reads as Q4, as in English. So 三秒 against 2秒 is a "different values" candidate.
- Negation (不, 没有, 未, 无, 非, 别, 勿, 不再, 禁止, 不得) counts only in a clause that shares a term with the other side, and words such as 未来, 非常, 无论 or 级别, and double negatives such as 非…不可, are not negations.
- Opposite modality is a candidate contradiction: all (所有, 任何, 一律) against only (仅, 只有), or must (必须) against need not (无需, 不必).
- Antonym pairs such as 批准/拒绝 and wording such as 总是, 下周 and 可能 are recognized.

On the benchmark this finds 13 of 29 Chinese contradictions, against 36 of 81 across the three languages. See [`examples/memfalsify-zh`](examples/memfalsify-zh/) and the [Chinese README](README.zh-CN.md).

**How status is decided.** MemFalsify nominates evidence by itself, but only a human review can settle a memory:

| Status | Meaning |
|---|---|
| `supported` / `challenged` / `conflicted` | Human-confirmed evidence in `reviews.jsonl` supports / contradicts / does both |
| `candidate_counterevidence` | The verifier found a passage that may contradict the memory (lexically: the same setting with another value, different numbers or units in nearly the same sentence, opposing terms such as *approved* / *rejected* or a negation on the same subject, or a source saying it was removed; [the rules](docs/lexical-rules.md)) |
| `disputed` | Two verifiers disagree (see *Verifier backends*) |
| `candidate_support` | A passage that restates the memory |
| `insufficient_evidence` | Nothing found. That means unverified, not false |

A person can also clear a false flag. A review with `"relation": "unrelated"` says: I read this passage and it does not bear on the claim. The passage stops being a candidate for that claim, the status comes from what remains, and the report says how many candidates were dismissed and by whom. A dismissal never marks a claim supported or challenged. The Markdown and HTML reports print that line, ready to paste, under each flag.

Independent of evidence, each memory is checked for `overgeneralization` (always, all, never…), `relative_time` without a date, `possibly_stale` dates, `inference_marker` (probably, seems…), `internal_conflict` with another memory, and `duplicate`. Internal conflicts use an index of normalized terms, so only claims that can lexically conflict are compared. The report is the same as comparing every pair.

With `--evidence` and the memory file under that directory, or with no file named, `audit` also looks up the paths a memory names. A path that exists nowhere under the evidence root gets the issue `missing_reference`. This one is looked up, not guessed, and the claim keeps its status. `--strict` exits 1 on it, unless a person has confirmed that claim in the reviews file, and `--no-references` turns the check off. The [quick start](docs/quickstart.md#paths-that-exist-nowhere) says what counts as a path and what stays silent.

Proposed actions such as `verify_counterevidence`, `add_absolute_date` and `narrow_scope` are suggestions only. The `replacement` field is always empty: MemFalsify never writes facts.

Other commands and options: `memfalsify claims MEMORY.md` lists claim IDs; `memfalsify discover` lists a repository's agent instruction files (below); `--format brief` (for a terminal: only the claims that need a look, with both quotes), `--format json`, `--format html` (one self-contained page, see [HTML reports](#html-reports)), `--output report.md`, `--strict` (exit 1 when anything needs attention, for CI), `--stale-days`, and `--no-follow-links`.

#### Instruction files of other agents

Every command also takes the instruction files of other coding agents. Each format was checked against the agent's documentation (October 2026, and December 2026 for Antigravity and DeepSeek Harness; the sources are listed in [`formats.py`](packages/memfalsify/src/memfalsify/formats.py)):

| Agent | Files | Frontmatter fields kept |
|---|---|---|
| Claude Code | `CLAUDE.md`, `CLAUDE.local.md`, `.claude/CLAUDE.md`, `.claude/rules/**/*.md` | `paths` |
| Codex and other `AGENTS.md` readers | `AGENTS.md`, `AGENTS.override.md`, `.claude/AGENTS.md` | |
| Cursor | `.cursor/rules/**/*.mdc`; legacy `.cursorrules` | `description`, `globs`, `alwaysApply` |
| GitHub Copilot | `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md` | `applyTo`, `excludeAgent` |
| Gemini CLI | `GEMINI.md` | |
| Windsurf (now Devin Desktop) | `.windsurf/rules/*.md`, `.devin/rules/*.md`; legacy `.windsurfrules` | `trigger`, `globs`, `description` |
| Antigravity | `.agents/AGENTS.md`, `.agents/GEMINI.md` (it also reads `AGENTS.md` and `GEMINI.md`; the fields are kept only in the `.agents/` copies) | `description`, `summary` |
| Antigravity | `.agents/rules/*.md`; legacy `.agent/rules/*.md` | `trigger`, `description`, `globs`, `glob` |
| DeepSeek Harness | `AGENTS.local.md` (it also reads `AGENTS.md`, `CLAUDE.md` and `CLAUDE.local.md`) | |

```bash
memfalsify discover                                  # list them: a table, or --format json; --exclude 'tests/fixtures/**'
memfalsify audit .cursor/rules/api.mdc --evidence .  # claims, diff and history take them too
```

- Frontmatter is never a claim. The fields in the table are attached to each claim of the file, as `metadata` in JSON and a `Frontmatter:` line in reports, so a finding shows where the instruction applies. Frontmatter is read as written, with a small YAML subset (`globs: **/*.ts` is kept although strict YAML rejects it); other fields are ignored.
- `diff` lists unchanged claims whose frontmatter changed under "Frontmatter changed" (they are not audited), and `history` counts that as the latest change of each claim of the file.
- `@file.md` imports (Claude Code, Gemini CLI) and Antigravity's `@[label](file.md)` includes are followed like local Markdown links: one level deep and inside the file's directory. A line that imports is not a claim. Antigravity starts an include's path at the rule file's folder, so an include in `.agents/rules/` that reaches a repository document goes up out of that folder, such as `@[guide](../../docs/guide.md)`; memfalsify lists it as skipped, not followed.
- Locations are `path:line`, relative to the audited file's directory, with lines counted from the top of the file, frontmatter included.
- `discover` reads file names only. It finds `AGENTS.md`, `AGENTS.local.md`, `CLAUDE.md`, `GEMINI.md`, `.agents/AGENTS.md`, `.agents/GEMINI.md` and the rule directories in any directory, and `.cursorrules`, `.windsurfrules` and `.github/` at the top only. It does not search other hidden directories, `node_modules/`, `__pycache__/` or `venv/`, lists nested git repositories as skipped, follows a symlink only to a regular file inside the directory, and lists a file reachable under two names once (`same_as`), or both names when the filesystem reports no file index. An unreadable directory exits 2. Files outside the repository (`~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, Windsurf's global rules, Antigravity's `~/.gemini/AGENTS.md` and `~/.gemini/config/`, DeepSeek Harness's `~/.dsh/AGENTS.md` and `~/.agents/AGENTS.md`) and names configured in an agent's settings are not searched.

Malformed memory, reviews, or evidence exits 2 with one line on stderr. A leading byte-order mark is ignored, and CR, CRLF, and LF are all line breaks. Stdout has control and bidi characters removed; `--output` keeps the report's exact quotes.

#### Transcripts and OCR

MemFalsify does not transcribe or OCR anything. Put your own speech-to-text or OCR output next to the media file, and each cue or line becomes evidence, cited by media file and position:

| Sidecar | One passage per | Cited as |
|---|---|---|
| `clip.mp4.vtt` or `clip.vtt` (WebVTT), `clip.srt` (SubRip) | cue | `clip.mp4#t=12.5,17` (00:00:12.500-00:00:17.000) |
| `scan.pdf.ocr.json` (`memlab-ocr/1`: pages, lines, text, bounding boxes) | line | `scan.pdf#page=2&xywh=40,120,570,38` |

```bash
cd examples/memfalsify-media
memfalsify audit MEMORY.md --evidence evidence --reviews reviews.jsonl --as-of 2026-10-10
```

A sidecar records the SHA-256 of its media file (a `NOTE source_sha256: <hex>` block in a transcript, `"source_sha256"` in OCR JSON). When the media file is present, the hashes must match, or the sidecar is skipped as stale or unbound. Without the media file, the sidecar is used and the report says the binding was not checked. The media file name must match the directory entry exactly, including case (`Clip.mp4.vtt` does not describe `clip.mp4`), so macOS, Windows and Linux agree. Quotes stay exact: each is a range of the sidecar's bytes inside one cue or line, hashed like any evidence file. Malformed sidecars are skipped with a reason. In the [example report](examples/memfalsify-media/report.md), a standup transcript challenges the remembered rate limit, a whiteboard OCR line contradicts an approval, and a retro transcript made from an earlier export of its recording is skipped as stale. Formats, naming and limits are in [docs/multimodal.md](docs/multimodal.md); hOCR is not supported yet.

#### Review memory changes in git

When `CLAUDE.md`, `AGENTS.md` or `MEMORY.md` is versioned, review what a commit or pull request changed and audit only that:

```bash
memfalsify diff CLAUDE.md --base main --evidence .        # vs. the working tree; add --head REV for two commits
memfalsify history CLAUDE.md --max-commits 50              # the commits that introduced and last changed each claim
memfalsify rollback CLAUDE.md --claim m-1a2b3c4d --to main -o restore.patch
git apply restore.patch                                    # only after reviewing it, from the repository root
```

- `diff` reads both versions of the memory file and the files it links to with git (nothing is checked out) and lists claims as added, changed (old → new), removed or unchanged. It audits only the added and changed ones, against the evidence directory as it is now, and takes the `audit` options (`--evidence`, `--exclude`, `--reviews`, `--verifier`, `--format`, `--output`, `--strict`, ...). With `--strict` it exits 1 when an added or changed claim needs attention; git problems and unknown revisions exit 2. `--staged` reads the head version, and one level of linked `.md` files, from the index (the text `git commit` will record). Evidence stays the working tree. `--staged` takes `--base` and leaves `--head` unset. In a repository with no commits, `--base HEAD` treats every staged claim as added.
- A claim is identified by its ID, so case and whitespace edits count as unchanged. An edited claim is paired with its old version when both are in the same file and section (a heading that was renamed around unchanged claims counts as the same section) and their terms are at least 50% similar; otherwise the edit shows as removed plus added. Pairing is deterministic.
- `history` follows the first-parent line of `HEAD`, so a change merged with a merge commit is attributed to that commit; it also lists claims removed within the scanned commits, and uncommitted edits as "uncommitted changes in the working tree". Claims older than the scanned commits (`--max-commits`, default 100, or the edge of a shallow clone) are reported as such, not attributed to the oldest commit. A renamed memory file is not followed.
- `rollback` never applies anything: it prints a patch that restores the claim's wording as of `--to` (every copy of it, with the old markup), or re-adds a removed claim after the nearest surviving claim of its section. It accepts the current or the old claim ID. Use `-o` on Windows, where shell redirection can re-encode the patch. The patch itself is exact bytes to a pipe, a redirect or `-o`; only when stdout is a terminal does `rollback` show it with control, bidi and other invisible characters escaped as `\uXXXX` (and say so on stderr), so a hostile revision cannot clear or rewrite your screen: use `-o` for a patch to apply. A memory file that uses bare CR line endings is refused (LF and CRLF only).
- Git output that is truncated, larger than 32MB, or not a normal record exits 2. History refuses an author date that is not strict ISO-8601 (`2026-10-01T00:01:00+00:00` or `Z`, no fractional seconds).

#### Pre-commit

[pre-commit](https://pre-commit.com) can run that check on the commit itself. This repository is the hook repo; pin a full commit SHA. The manifest is [`.pre-commit-hooks.yaml`](.pre-commit-hooks.yaml).

```yaml
repos:
  - repo: https://github.com/timothyzhbw-jpg/memory-lab
    rev: <40-character SHA>
    hooks:
      - id: memfalsify-diff
      - id: memfalsify-audit
```

`memfalsify-diff` audits claims added or changed in staged `CLAUDE.md`, `AGENTS.md` and `MEMORY.md`. `memfalsify-audit` audits every claim in those staged files. A hook fails the commit when a claim it checked is challenged, conflicted, disputed, or has possible counterevidence. A claim with no evidence, and wording issues, stay in the report and the commit continues. `args: [--no-strict]` prints the report and the commit continues either way.

Both hooks read memory from the index, including one level of linked `.md` files, also from the index. Evidence is the working tree. `git commit` and `pre-commit run` hide unstaged edits to tracked files before the hook, so tracked evidence matches the index and untracked evidence files stay visible. A hand-run `memfalsify diff --staged` leaves those edits in place, so an unstaged evidence change is part of that audit. The diff hook is this command:

```bash
memfalsify diff CLAUDE.md --base HEAD --staged --evidence . --strict
```

A commit that stages only a linked `.md` file does not run the hook. Stage the `CLAUDE.md`, `AGENTS.md` or `MEMORY.md` that links it. The default verifier is lexical and offline. For `llm`, `jev`, `dual`, `cascade` or `openai`, add the SDK in `additional_dependencies` (for example `anthropic>=1.13`, `typesafe-sdk` or `openai>=3.0`) and pass `--verifier` in `args` (with `openai`, also `--openai-model` and the provider). The hook install already includes MemFalsify from this repository.

### Organizational Memory: replay decisions

```bash
orgmemory replay examples/orgmemory/feature-a   # from the repository root
```

| When | Who (role) | Event |
|---|---|---|
| Mon | customer | requests Feature A |
| Tue | engineer | raises a technical risk |
| Wed | product manager | **rejects** Feature A |
| Thu | customer | requests Feature A again |
| Thu | account manager | posts "Feature A is approved" |

Result ([full report](examples/orgmemory/replay-report.md)):

```yaml
subject: Feature A
current_status: rejected
reconsideration_requested: true
pending_approval: [product_manager]
open_risks: ["Bulk export reads the billing schema, which is mid-migration"]
last_authorized_decision: ev-wed-reject (reject by zhou)
unauthorized_change_attempts: [ev-thu-sales-approve]
```

Thursday's newer messages do not overwrite Wednesday's decision. The repeated request becomes a reconsideration awaiting the product manager. The account manager's "approval" is logged but ignored, because the policy does not let that role approve.

Other commands:

```bash
orgmemory explain  <dataset> "Feature A"      # why it is in this state, with quoted evidence
orgmemory replay   <dataset> --as-of 2026-10-07T23:59:59Z   # state at a past time
orgmemory validate <dataset>                  # check every event, hash and quote
orgmemory audit    <dataset> --as-of 2026-10-31T00:00:00Z   # where the decision process needs attention
orgmemory changes  <dataset> --from 2026-10-05T23:59:59Z --to 2026-10-08T23:59:59Z   # what changed in between
orgmemory export   <dataset> --out docs/adr      # one Architecture Decision Record per decided subject
orgmemory evidence add <dataset> --id ... --path ... --quote "..." --source-uri ... --source-kind ... --captured-at ...
orgmemory append   <dataset> --event '{"id": ..., ...}'
orgmemory policy grant|revoke <dataset> ...   # record a role change from a point in time on (below)
```

`validate`, `replay`, `explain` and `audit` return the same reports on large logs, with less repeated hashing, policy lookup and trail scanning. Measurements: [benchmarks/perf](benchmarks/perf/README.md).

#### Roles that change over time

Editing `policy.json` changes every replay, including decisions already made. Give the account manager the product manager role there and Thursday's "approval" in the example starts to count. To record a role change from a point in time on, append it to the optional `policy-log.jsonl` instead:

```bash
orgmemory policy grant  <dataset> --id pl-wu-pm --timestamp 2026-10-09T09:00:00Z --actor chen \
  --subject-actor wu --role product_manager --evidence-id org-wu
orgmemory policy revoke <dataset> --id pl-zhou-leaves --timestamp 2026-10-12T09:00:00Z --actor chen \
  --subject-actor zhou --role product_manager --evidence-id org-zhou --note "moved to the platform team"
```

Each event is then judged by the roles its actor held at its effective time. In [`examples/orgmemory/feature-a-dated`](examples/orgmemory/feature-a-dated/) ([replay](examples/orgmemory/feature-a-dated/replay-report.md), [audit](examples/orgmemory/feature-a-dated/audit-report.md)), wu becomes product manager on Friday and zhou leaves the role on Monday. Thursday's "approval" by wu stays ignored, and Wednesday's rejection by zhou stands. `explain` shows the roles each actor held at each event and when they changed. The audit reports that the current decision's maker has since lost the role (`role_changed_after_decision`, low).

- `policy.json` is the baseline. Its roles hold from the beginning of time, or from its optional `"as_of"` (ISO 8601 with a timezone). Before `as_of` no actor holds a role, and no change may take effect before it.
- Changes apply in effective-time order. Changes with the same time apply in file order. A change effective at T applies to events at T. `--as-of` applies the changes up to and including the cutoff.
- A change's `--actor` must hold, at that time, a role listed under the `manage_roles` permission in `policy.json`. The first managers are the ones `policy.json` names. A grant names a role `policy.json` mentions and the subject does not hold yet; `revoke` removes a role the subject holds.
- `orgmemory policy grant` and `orgmemory policy revoke` check the whole log with the new entry, so a backdated entry cannot invalidate a later one, and only then append. `validate`, `replay`, `explain` and `audit` reject a dataset whose log does not hold.
- A backdated append can change outcomes of events already recorded, including replays with a past `--as-of`. Validation protects later policy entries, not previous event outcomes. The cutoff uses effective times in the current log; it does not reconstruct which entries were known then.
- `permissions` are not dated. A dataset with neither `policy-log.jsonl` nor `as_of` replays exactly as before. Design: [docs/design/dated-policy.md](docs/design/dated-policy.md).

#### Audit the decision process

`replay` says what the state is; `audit` says where the decision process needs attention. It replays the log under the same rules, read-only, and reports findings. Each finding has a `kind`, a `severity` (`high`, `medium` or `low`), the `subject` it is about (or, for a finding about one actor, the `actor`), the `subjects` and `event_ids` involved (event IDs in replay order), a `detail` line, and every cited event with its evidence quotes, as `explain` cites them. The audit adds no event semantics: it only restates what replay, its conflicts and its audit trail already contain.

```bash
orgmemory audit <dataset> [--as-of ISO8601] [--stale-days 14] [--format markdown|json|html] [--strict]
```

On the example as of 2026-10-31 ([full report](examples/orgmemory/audit-report.md)), the customer's reconsideration has waited more than 14 days for the product manager (`stale_reconsideration`, medium), and the account manager's ignored "approval" is an `unauthorized_attempts` finding (medium). The [GitHub example's audit](examples/orgmemory/github-acme-web/audit-report.md) lists stale requests awaiting a policy decision, ignored reviews, labels and merges per account, and a reviewer who requested changes and then approved. Pending approval reflects policy replay, not whether an issue or pull request is open on GitHub: for example, `acme/web#4` is closed as duplicate, a `comment` that leaves its request pending.

| Kind | Reported when | Severity |
|---|---|---|
| `simultaneous_decisions` | Replay recorded conflicting authorized decisions at the same effective time, so file order chose the outcome | high while the order-chosen decision is still current; medium once a later decision has replaced it |
| `decision_reversed` | Replay recorded an authorized `approve` after an authorized `reject`, or the reverse, with no `revoke` between | medium if a different actor reversed it; low if the same actor changed their own decision |
| `invalid_supersession` | Replay recorded an authorized `revoke` that named a decision other than the current one, so it changed nothing. The finding also cites the named event and the decision in force at the time | medium |
| `risk_after_approval` | The subject is approved and has a risk on record; one finding per risk | high if the risk was raised after the approval; medium if before it, because the log has no event that resolves a risk |
| `unresolved_dependency` | The subject is approved but depends on a subject that is not approved; one finding per dependency, checked one level deep | high if the dependency is rejected; medium if it is proposed; low if it has no events in the log |
| `unauthorized_attempts` | One finding per actor: the events the policy ignored, with a count per action and the subjects. `comment` is not counted, because it never changes state | high for 2 or more ignored `approve` / `reject` / `revoke`; medium for 1, or for 2 or more other ignored events; low for a single other ignored event |
| `stale_pending_approval` | `pending_approval` has been open for more than `--stale-days` (default 14) at the reference time, and no reconsideration is open. The wait starts at the first `request`, `reconsider` or `revoke` after the last `approve` or `reject` | medium |
| `stale_reconsideration` | `reconsideration_requested` has been open for more than `--stale-days`. The subject is then not also reported as `stale_pending_approval` | medium |
| `self_approval` | The actor of the current approval also made an applied `request` or `reconsider` on the subject before approving it | low |
| `role_changed_after_decision` | The actor of the current decision (`approve`, `reject` or `revoke`) later lost, by a `revoke_role` in `policy-log.jsonl`, a role that authorized it. The decision stands. Listed only for datasets with dated roles | low |

- Only what replay applied counts: a risk or dependency from an actor without the permission is not on record, and appears only under `unauthorized_attempts`.
- `--as-of` drops later events, as in `replay`, and is also the reference time for staleness. Without it the whole log is audited and staleness is measured at the current time, so pass `--as-of` for a reproducible report.
- Findings are sorted by severity, kind, subject, actor and replay order. The Markdown report starts with a summary table: one row per kind, one column per severity. `--format json` has `summary` (findings per severity), `kinds` (every kind, sorted by name) and `findings`. With dated roles, the Markdown report also lists every role change, and the JSON adds `dated_policy` and, on findings that cite role changes, `role_changes`. Without them, neither the table nor `kinds` lists `role_changed_after_decision`.
- Exit codes: `0`; `1` with `--strict` when any finding is high; `2` on invalid input, as for `replay`. The output is printed in every case except `2`. Invalid input includes a bad event or policy (a missing field, a wrong type, a timezone-naive timestamp, or JSON nested too deeply) and a bad evidence span. The error is one line and does not contain terminal control characters.

#### What changed between two times

`changes` replays the log at `--from` and at `--to` and reports, per subject, what changed in between: the events after `--from`, up to and including `--to` (the cutoff `replay --as-of` uses). Like the audit, it is read-only, adds no event semantics, and cites every event involved with its evidence quotes.

```bash
orgmemory changes <dataset> --from ISO8601 --to ISO8601 [--format markdown|json]
```

On the example from Monday night to Thursday night ([full report](examples/orgmemory/changes-report.md)), Feature A went from `proposed` to `rejected` by the product manager's decision, the engineer raised a risk, the customer's first request was settled and their second one opened a reconsideration, and the account manager's "approval" was ignored. The [GitHub example's changes](examples/orgmemory/github-acme-web/changes-report.md) from 2026-10-05T23:59:59Z to 2026-10-10T23:59:59Z show reviews, merges, closes and reopens as policy decisions, and leave out subjects where nothing changed, such as `acme/web#4`: its closes are comments, and its reopens repeat a request that was already pending.

| Kind | Listed when, in the period |
|---|---|
| `decision` | An authorized `approve`, `reject` or `revoke` was applied, with the status before and after it, the actor, their roles and the evidence. A decision that confirms the status is listed too, because it becomes the authorizing decision |
| `pending_approval_opened` | `pending_approval` opened: cites the events that opened and kept it open, and says whether it was still open at the end |
| `pending_approval_resolved` | An `approve` or `reject` closed a pending approval: cites the event that opened it and the decision |
| `reconsideration_opened` / `reconsideration_resolved` | The same for `reconsideration_requested` |
| `risk_raised` | A risk was put on record |
| `dependency_added` | A new dependency, with the dependency's status at the end of the period |
| `conflict` | Replay recorded a conflict: `simultaneous_decisions`, `decision_reversed` or `invalid_supersession` |
| `unauthorized_attempt` | The policy ignored an event, one change per event. `comment` is not listed, because it never changes state |

- The Markdown report starts with a summary table: one row per changed subject, with its status before and after and its changes per kind, and a total row. A subject is listed when something changed or when it had no events before the period. Subjects are sorted by name, and each subject's changes by kind (in the order above), then replay order.
- `--format json` has `from_time`, `to_time`, event and subject counts, `summary` (changes per kind, every kind listed) and `subjects`, each with `status_before` (`null` for a subject new in the period), `status_after` and `changes`.
- `--from` and `--to` are required and need a timezone; `--from` must not be after `--to`. Exit codes: `0`, or `2` on invalid input, as for `replay`.

#### Export decisions as ADRs

`export` writes each subject's current authorized decision as an Architecture Decision Record (ADR) for a directory such as `docs/adr`, or all of them as one CSV table. Like `audit`, it only restates replay, and it never modifies the dataset.

```bash
orgmemory export <dataset> --out DIR [--as-of ISO8601] [--force]
orgmemory export <dataset> --format csv [--out FILE] [--as-of ISO8601] [--force]
```

- One Markdown file per subject whose replay has a current authorized decision; subjects without one are left out. The layout is Michael Nygard's, as adr-tools writes it: the subject as the title, `Date:` (the day of the decision), then `Status`, `Context`, `Decision`, `Consequences`, plus `Evidence`. The status uses MADR's words: `approved` is `Accepted`, `rejected` is `Rejected`, and a subject whose last decision was revoked is `Proposed`.
- **Status**: the deciding event, the cutoff, and any open reconsideration or pending approval with the roles it awaits. **Context**: the applied requests, reconsiderations and risks, in replay order, marked when they came after the decision. **Decision**: who (with roles) decided what and when, what a `revoke` withdrew, and the earlier authorized decisions. **Consequences**: which roles the policy lets change the status, dependencies and their status, ignored change attempts, and replay's conflicts. **Evidence**: every quote those events cite, with file, line, character range, full SHA-256, source URI, source kind and capture time, and the events that cite it.
- File names are `<slug>-<hash12>.md`: the subject in lowercase ASCII letters, digits and hyphens (at most 48 characters; `subject` if none are left), then the first 12 hex digits of the SHA-256 of the exact subject, so subjects that slug alike still get different files. `Feature A` is `feature-a-5481a84ec80d.md`. A record contains nothing from the run itself, so exporting an unchanged log again gives the same bytes.
- Create-only: if any of the files exists, nothing is written. `--force` replaces existing regular files by rename (never writing through a symlink or hard link); it leaves other files alone and never deletes one. The directory is created if needed.
- The dataset is never written: an `--out` inside the dataset directory is refused, including through a symlink, `..` or different letter case.
- Untrusted text (subjects, actors, roles, notes, IDs, quotes) is escaped as in `orgmemory audit`: it stays literal Markdown on one line.
- `--format csv` writes one row per decided subject to stdout, or to a new file with `--out` (create-only, as above). Columns: `subject`, `adr_file`, `status`, `current_status`, `decided_at`, `decision_event`, `decision_action`, `decided_by`, `decided_by_roles`, `supersedes`, `earlier_decisions`, `reconsideration_requested`, `pending_approval`, `dependencies`, `open_risks`, `unauthorized_change_attempts`, `conflicts`, the decision's `evidence_ids`, `evidence_sha256`, `evidence_source_uris` and `evidence_quotes`, and `as_of`. List columns are JSON arrays that decode to the exact values. Each row is one line: control, format (bidi, zero-width) and separator characters in other cells are escaped as `\uXXXX`, or `\U00XXXXXX` above U+FFFF, and a cell that starts with `=`, `+`, `-` or `@` gets a leading `'` so a spreadsheet does not run it as a formula.
- Exit codes: `0`, including when no subject has a decision yet (then no ADR file is written); `2` on invalid input or a refused write, with nothing written.

Examples, from the two example datasets: the [Feature A record](examples/orgmemory/adr/feature-a/feature-a-5481a84ec80d.md), the [GitHub records](examples/orgmemory/adr/github-acme-web/) (accepted, rejected and revoked pull requests and issues), and their CSV tables in [`examples/orgmemory/adr/`](examples/orgmemory/adr/).

#### Ingest GitHub issues and pull requests

`orgmemory github` turns one repository's issues and pull requests into events, evidence and source captures in a dataset. Each issue or PR is one subject (`acme/web#12`). The import is deterministic and uses no model.

```bash
orgmemory github sync    <dataset> OWNER/REPO [--full | --since ISO8601] [--issue N]... [--max-wait 3600] [--save-capture f.json] [--dry-run]
orgmemory github convert <dataset> f.json [--dry-run]  # apply a saved capture offline
orgmemory explain        <dataset> "acme/web#12"
```

- The token is the first non-empty `GITHUB_TOKEN` or `GH_TOKEN` (`GH_TOKEN=$(gh auth token)` works); there is no `--token` flag. A fine-grained, read-only token with Issues, Pull requests and Metadata read access is enough. Without a token the run is unauthenticated: public repositories only, 60 requests per hour.
- The first run reads everything; `--since ISO-TIME` (with timezone) can bound it, and is refused once the repository has a cursor. Later runs read what changed since the last complete sync, with a 5-minute overlap. `--full` rescans everything and `--issue N` (repeatable) refreshes chosen numbers; it cannot be combined with `--full` or `--since`. Rerunning is safe: IDs are deterministic, so nothing already in the log is appended twice. GitHub may not mark an issue as updated for every change (labels, dependency links), so run `--full` now and then.
- `sync` reuses a verified HTTPS connection to `api.github.com` (system CA store, 30-second timeout per request), and closes it when the run ends, including on errors. If the connection fails before any response bytes arrive, the GET is retried once on a fresh connection; rate limits and other retries keep their existing behavior. Setting `HTTPS_PROXY` / `https_proxy` or `ALL_PROXY` / `all_proxy` selects the existing urllib transport instead, with urllib’s proxy rules and no connection reuse. Transports never follow redirects automatically; the client permits only validated same-origin redirects.
- Pagination stays on the requested listing and preserves its query filters. Responses reflecting the token in JSON strings or headers, including percent-encoded copies, are refused. Both transports limit each response body to 8 MiB; an oversized page stops the sync with exit 2, without appending records or saving a capture.
- During `sync`, fetch progress goes to stderr at most once every 5 seconds, showing fully fetched issues/PRs, requests and the remaining rate-limit quota (`unknown` if unavailable). Each rate-limit sleep also prints its duration and UTC wake time. Short runs may show no progress; stdout stays unchanged, including the summary and `--dry-run` JSONL.
- `--dry-run` fetches (this spends requests), prints the summary and the planned events, and writes no dataset files or lock. `--save-capture` writes the fetched issues and timelines, as the API returned them, to a new file that `convert` can apply later; it works with `--dry-run`, so you can review a capture before applying it. The file contains raw and possibly private text. The destination is create-only and must not overlap the importer’s managed files or `policy.json` / `github.json`.
- Exit codes: `0` complete, including "nothing new"; `2` error, nothing appended; `3` partial: rate limiting beyond `--max-wait` (default 3600 s) or repeated server or network errors stopped the fetch, fully fetched items were applied, and the cursor did not move, so run it again later. A malformed capture, including JSON nested too deeply or a timeline id of the wrong type, is exit 2 and appends nothing.
- The dataset directory must exist. `events.jsonl` and `evidence.jsonl` are created on first use. The import does not need `policy.json`; `replay`, `explain` and `validate` do.

**The importer never reads or writes `policy.json` and never records role changes in `policy-log.jsonl`: map `gh:<login>:<id>` actor IDs to roles yourself.** Until an account is mapped, its events are recorded but change no state. The sync summary lists the actors in new events, and `orgmemory validate` lists every actor that is missing from `policy.json` and that `policy-log.jsonl` never grants a role.

| GitHub | Event |
|---|---|
| Issue or PR opened | `request` |
| Review approved / changes requested | `approve` / `reject` by the reviewer |
| Approving or rejecting review dismissed by a person | `revoke` of that review by the dismisser |
| Issue closed as not planned | `reject` by the closer |
| PR merged / closed without merging | `approve` by the merger / `reject` by the closer |
| Reopened after a close recorded as `reject` / any other reopen | `revoke` of that close, then `request` / `request` |
| Review re-requested from a reviewer whose review requested changes | `request` |
| Label listed in `github.json` added / removed | its `approve`, `reject` or `raise_risk` / `revoke` of the decision that label made, otherwise `comment` (a risk cannot be withdrawn) |
| Blocked-by link added | `dependency` |
| Comments, commenting reviews, other closes, stale-review auto-dismissals, removed blocked-by links | `comment` |
| Anything done by a bot, an app, an agent or a deleted account | `comment` only |
| Everything else (assignments, mentions, cross-references, other review requests, unlisted labels, edits) | nothing |

Text is never parsed: "LGTM", "/approve", "approved by @pm" or "depends on #3" anywhere is just a `comment` by its author. A dismissed review keeps its original verdict, so the log does not depend on when you synced. An edit adds a new evidence version, not an event; a deleted comment stays in the dataset and is reported as gone when its issue is refreshed.

A reopen by someone who may `revoke` returns the subject to `proposed`. Otherwise the revoke is an ignored attempt, and the `request` after it marks a reconsideration only if the reopener's role permits `request`. Expect two kinds of noise: a merge by someone without approve authority is listed as an ignored attempt even after an authorized approval, and reopening a close that was not the current decision (an unauthorized close, for example) shows `invalid_supersession` when the reopener may revoke.

Example: [`examples/orgmemory/github-acme-web`](examples/orgmemory/github-acme-web/) is built with `orgmemory github convert` from two synthetic captures of `acme/web` (in `tests/fixtures/github/`), with its [replay report](examples/orgmemory/github-acme-web/replay-report.md). In it, `acme/web#1` is the Feature A story on GitHub: the product manager closes the issue as not planned, an account manager adds the `approved` label, and the customer reopens it. The issue stays `rejected` with `reconsideration_requested: true` and `pending_approval: [product_manager]`; the label and the reopen's `revoke` are listed as ignored attempts.

#### Import Jira issues

`orgmemory jira convert` turns a saved Jira Cloud search into events, evidence and source captures. Each issue is one subject (its key, `ACME-12`). It is offline: it reads a file you saved and never contacts Jira. The import is deterministic and uses no model. Design and authority rules: [docs/design/jira-import.md](docs/design/jira-import.md).

```bash
orgmemory jira convert <dataset> capture.json [--dry-run]
orgmemory explain      <dataset> "ACME-12"
```

**Save a capture.** It is every page of one `GET /rest/api/3/search?expand=changelog` with this field list, unmodified, wrapped with the site and the time you started. Run this in an empty directory (needs `curl` and `jq`):

```bash
SITE=https://acme.atlassian.net                  # your Jira Cloud site
JQL='project = ACME ORDER BY key ASC'            # a stable order, so results do not move between pages
FIELDS=summary,description,created,creator,reporter,status,comment
AT=$(date -u +%Y-%m-%dT%H:%M:%SZ)
# ~/.jira-netrc, readable only by you: machine acme.atlassian.net login you@example.com password <API token>
start=0; total=1
while [ "$start" -lt "$total" ]; do
  curl -sS --fail --netrc-file ~/.jira-netrc -H 'Accept: application/json' -G "$SITE/rest/api/3/search" \
    --data-urlencode "jql=$JQL" --data-urlencode "fields=$FIELDS" --data-urlencode expand=changelog \
    --data-urlencode maxResults=100 --data-urlencode "startAt=$start" -o "page-$start.json" || break
  total=$(jq .total "page-$start.json"); count=$(jq '.issues | length' "page-$start.json")
  [ "$count" -gt 0 ] || break
  start=$((start + count))
done
jq -s --arg site "$SITE" --arg at "$AT" '{jira_capture: 1, site: $site, captured_at: $at, pages: .}' \
  page-*.json > capture.json
```

The result has this shape. Pages may be in any order. A page saved twice is ignored, but the same issue with different content (pages from two runs) is refused.

```json
{"jira_capture": 1, "site": "https://acme.atlassian.net", "captured_at": "2026-10-09T12:00:00Z",
 "pages": [{"startAt": 0, "maxResults": 100, "total": 230, "issues": [{"id": "10001", "key": "ACME-1", "self": "https://acme.atlassian.net/rest/api/3/issue/10001", "fields": {"...": "..."}, "changelog": {"startAt": 0, "total": 4, "histories": ["..."]}}]}]}
```

- Exit codes: `0` complete; `2` error, nothing appended; `3` incomplete capture, where the complete issues were applied. A capture is incomplete when its pages do not cover every result, or when an issue's changelog or comments are missing or cut short: a search returns a limited changelog per issue. It is also incomplete when an issue's status changes do not chain up to its current status. Such an issue is not imported at all, because part of its history would replay to a wrong state. Save it again and convert again.
- `--dry-run` prints the summary and the planned events, and writes nothing. Converting the same or an overlapping capture again appends only what is new.
- The dataset directory must exist. `events.jsonl` and `evidence.jsonl` are created on first use. The import does not need `policy.json`. One dataset imports one Jira site.

**Decisions come only from status transitions that you list in `jira.json`, by status id:**

```json
{"statuses": {"10003": "approve", "10004": "reject", "10005": "revoke", "10007": "reconsider"}}
```

Find the ids with `GET /rest/api/3/status`, or in the summary line `status ids in transitions` and the `toString` names in the source files. Names are not accepted: a renamed status keeps its id, and two workflows can each have a "Done". Without `jira.json`, no transition is a decision.

**The importer never reads or writes `policy.json`: map `jira:<accountId>` actor IDs to roles yourself.** Account IDs are opaque. Look each one up in Jira (`GET /rest/api/3/user?accountId=...`), never by display name, because anyone can set any display name.

| Jira | Event |
|---|---|
| Issue created | `request` by `creator` (not the reporter) |
| Comment | `comment` by its author |
| Transition into a status listed as `approve`, `reject` or `reconsider` | that action, by the changelog author |
| Transition into a status listed as `revoke` | `revoke` of the latest transition on that issue recorded as `approve` or `reject`; `comment` if there is none |
| Any other status transition | `comment` |
| Anything done by an app (Automation for Jira, other apps) or an account of unknown type | `comment` only |
| A change with no author (system, anonymous or unusable account id) | nothing; reported as skipped |
| Other changelog items (assignee, resolution, priority, custom fields, even one named "status"), links, edits | nothing |

Text is never parsed: "/approve", "approved by my PM" or an @mention of the product manager in a comment is just a `comment` by its author. An edit adds a new evidence version, not an event. A deleted comment stays in the dataset and is reported as gone. A deactivated or deleted account keeps its account ID, so its past acts stay attributed to it, and the policy decides whether they count. A moved issue (new key) is skipped and reported.

Example: [`examples/orgmemory/jira-example`](examples/orgmemory/jira-example/) is built with `orgmemory jira convert` from two synthetic captures (in `tests/fixtures/jira/`), with its [replay report](examples/orgmemory/jira-example/replay-report.md) and [audit](examples/orgmemory/jira-example/audit-report.md). `ACME-1` is the Feature A story in Jira:

1. The product manager moves the issue to Rejected.
2. The account manager drags it to Approved. This is ignored.
3. The customer moves it to "Reconsideration requested".
4. Two days later, the product manager approves it. This is a `decision_reversed` by the same actor.

In `ACME-3`, an account whose display name copies the product manager's posts "/approve" and changes a custom field named "status"; none of it decides anything. In `ACME-2`, Automation for Jira's transition to Approved is a comment, and the product manager's approval is the decision.

### HTML reports

`memfalsify audit`, `memfalsify diff`, `orgmemory replay` and `orgmemory audit` take `--format html` and print one self-contained page to share with people who will not run the tools: open it in a browser, attach it to an e-mail or a ticket, or upload it as a CI artifact.

```bash
memfalsify audit MEMORY.md --evidence evidence --format html -o report.html
orgmemory audit <dataset> --as-of 2026-10-31T00:00:00Z --format html > audit-report.html
```

- Same content as the Markdown report: the summary table first, then the findings grouped by status (MemFalsify) or severity (`orgmemory audit`), each evidence quote with its `path:line`, character range and full SHA-256, and for `orgmemory replay` each subject's state, authorizing decision and decision trail. A summary entry that has a section links to it (a status, a changed or added or removed group, a subject, or a severity total).
- Self-contained: CSS is inline, there is no JavaScript, and nothing is loaded (no fonts, images or scripts), so the page works offline. A `Content-Security-Policy` meta tag (`default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'`) blocks loading and scripts even if a value were ever left unescaped. The file is 7-bit ASCII (other characters as `&#...;` references), so redirects and mail relays cannot re-encode it.
- Untrusted text stays text: memory, evidence, file names, reviews, event logs, policy names and source URIs are HTML-escaped. Control, bidi, zero-width, variation-selector and other invisible characters are shown as `U+XXXX` markers instead of being rendered. Only `http` and `https` source URIs become links, with `rel="noopener noreferrer"`; `javascript:`, `data:` and any other scheme stay plain text. A source URI that hides an invisible character stays text too.
- Light and dark mode follow the system (`prefers-color-scheme`); tables scroll sideways on a phone instead of the page; tables have captions and header scopes.
- Deterministic: the same input gives the same bytes. The examples have HTML next to their Markdown reports ([`examples/memfalsify/report.html`](examples/memfalsify/report.html), [`examples/orgmemory/audit-report.html`](examples/orgmemory/audit-report.html), ...); GitHub shows their source, so download them to view.
- A MemFalsify HTML report is never read as evidence, like its Markdown and JSON reports. `memfalsify history` and the MCP tools stay Markdown or JSON.

## Data formats

A JSON object with a repeated key is invalid, including inside a nested object. This applies to
`reviews.jsonl`, `events.jsonl`, `evidence.jsonl`, `github-sync.jsonl`, `policy.json`, `github.json`, a
file passed to `orgmemory github convert`, benchmark `labels.jsonl` and `case.json`, and GitHub API
responses. The command exits 2 and reports `<file>:<line>: invalid JSON: duplicate key`. Parsing does not
keep the last value.

**`reviews.jsonl`** (MemFalsify, optional): what a person found on reading a passage. `relation` is `supports`, `contradicts` or `unrelated` (dismisses a candidate).

```json
{"memory_id": "m-27e874e0", "relation": "contradicts", "path": "notes/2026-10-07-decision-log.md", "quote": "Product manager rejects Feature A (bulk export) for the November release.", "reviewer": "demo-reviewer", "note": "optional"}
```

`memory_id` is derived from the memory's normalized text. If the memory is edited, the ID changes, and a review line that still names the old ID stops the audit with an `unknown memory_id` error (exit code 2) until the memory is re-reviewed and that line updated or removed. The error names every such line. A dismissal whose claim or quote is gone does not stop the audit: it stops applying, and the report lists it under Skipped evidence. Re-wrapping a paragraph mostly keeps its IDs, since the lines of a paragraph or list item are read as one claim ([what can break the join](docs/lexical-rules.md)). `quote` must appear verbatim in `path`, which is relative to the evidence directory, and a quote from a wrapped sentence holds its line breaks (the line printed under a flag has them right). In a transcript or OCR sidecar, the quote must lie inside one cue or line, and an optional `"locator": "t=12.5,17"` says which one.

**Organizational dataset**: a directory with three files, plus an optional fourth.

- `events.jsonl`: one event per line, append-only. Fields: `id`, `timestamp` (with timezone; it is the effective time), `actor`, `action`, `subject`, `evidence_ids` (at least one), plus `note` (required for `raise_risk`), `dependency` (required for `dependency`) and `supersedes` (required for `revoke`, which must target the current decision). Actions: `request`, `reconsider`, `raise_risk`, `dependency`, `approve`, `reject`, `revoke`, `comment`.
- `policy.json`: `{"actors": {actor: [roles]}, "permissions": {action: [roles]}}`, plus optional `"as_of"` (ISO 8601 with timezone: when the `actors` roles took effect). Unknown actors have no roles. `pending_approval` lists the roles that can both approve and reject. `permissions` may also list `manage_roles`: the roles that may record changes in `policy-log.jsonl`.
- `evidence.jsonl`: `id`, `path`, `sha256` of the raw bytes, exact `quote` and its `[start, end)` character span, `source_uri`, `source_kind`, `captured_at`, and `locator` only for a quote from a transcript or OCR sidecar (for example `t=12.5,17`; every load checks it and the sidecar's binding to its media file again). A sidecar record that omits `locator` fails validation. Use `orgmemory evidence add` instead of hashing by hand; for a sidecar it records the locator, and `--locator` picks the cue or line.
- `policy-log.jsonl` (optional, append-only): one role change per line. Fields: `id` (unique, not an event ID, not starting with `gh:`), `timestamp` (with timezone; the effective time), `actor` (who made the change), `action` (`grant` or `revoke_role`), `subject_actor` (whose roles change), `role`, `evidence_ids` (at least one), optional `note`. Use `orgmemory policy grant` / `orgmemory policy revoke`. Rules: [Roles that change over time](#roles-that-change-over-time).

Replay rules: events are ordered by effective time, and ties keep file order. Each event is judged by the roles its actor held at its effective time (with no policy log, the `policy.json` roles). The whole log is validated before replay, including events and role changes after `--as-of`. An authorized `approve` / `reject` sets the status and clears reconsideration, pending approval and ignored attempts. Reversals and same-time conflicting decisions are recorded under `conflicts`.

**GitHub import files** (in the same dataset directory):

- `github.json` (optional, yours; the importer only reads it): `{"labels": {"<label>": "approve" | "reject" | "raise_risk"}}`. Label names match case-insensitively, and unlisted labels produce nothing. A change affects only events not yet in the log (`--full` backfills); an existing event whose mapping would now differ is reported as drift and never rewritten.
- `github-sync.jsonl`: one line per applied run (none for `--dry-run`) with `repo`, `repo_id`, `source` (`sync` or `convert`), `mode`, `since`, `started_at` (the server `Date` of the run's first response), `finished_at`, `complete`, `items`, `requests`, `events_appended`, `evidence_appended`, `gone`, `drift` and `importer`. The next cursor is the latest complete `sync` line in `full` or `incremental` mode’s `started_at` minus 5 minutes; targeted, partial, `convert` and dry runs never move it. Offline conversion uses the capture’s `started_at` as `finished_at` for reproducibility. The recorded `repo_id` pins the repository: if the name later resolves to a different ID (deleted and recreated), the import is refused. A renamed or transferred repository also fails closed and needs a deliberate re-import.
- `sources/github/<owner>/<repo>/<n>/<object>-<hash12>.txt`: one create-only file per version of each issue or PR, comment and review, and per mapped issue event, where `<object>` is `issue-<n>`, `comment-<id>`, `review-<id>` or `event-<id>` and `<hash12>` starts the file's SHA-256. Line 1 is an ASCII fact line built only from validated fields; line 2 is an ASCII-escaped JSON record of whitelisted API fields; line 3 is a fixed separator; the rest is GitHub's text (title and body, comment or review body, dismissal message) exactly as returned, except that a lone surrogate becomes U+FFFD and the record says `"lossy": true`. Review 206 on `acme/web#2` in the example:

```text
GitHub review 206 on acme/web#2 by gh:zhou-pm:5003 (User) at 2026-10-07T09:00:00Z: approved on commit 54bb654c9e60
{"author_association":"MEMBER","commit_id":"54bb654c9e6025347f57900a4a5c2313a96b8035","event":"reviewed","id":206,...}
--- verbatim from GitHub; untrusted ---
Approved now that export waits for the billing migration.
```

Every event cites its object's `fact` evidence, the whole fact line, which names the same actor as the event. When the text allows it, the event also cites `text`: the first non-empty line of the verbatim section that does not start with `<!--`, trimmed and cut to 200 characters. It is left out if the comment is minimized or the line contains a control character other than tab, or a bidi, zero-width or line-separator character. A review whose verdict was recovered from its dismissal also cites the dismissal's `fact`.

| GitHub IDs | Format | Example |
|---|---|---|
| Subject | `<owner>/<repo>#<number>`, lowercase | `acme/web#12` |
| Actor | `gh:<login>:<user id>`, login lowercased; `gh:~:<id>` if the login is not a valid GitHub login | `gh:zhou-pm:5003` |
| Event | `gh:<subject>/` + `opened`, `comment/<id>`, `review/<id>`, `event/<id>`, or `event/<id>/request` (the request after a reopen) | `gh:acme/web#1/event/108/request` |
| Evidence | `gh:<subject>/` + `issue@<th12>`, `comment/<id>@<th12>`, `review/<id>@<th12>` or `event/<id>`, then `/fact` or `/text` | `gh:acme/web#2/review/206@67c4aa9e1b3a/fact` |
| Dependency | the blocking issue as a subject | `acme/billing#3` |

`<th12>` is the first 12 hex digits of the SHA-256 of the verbatim text alone, so an edit creates a new evidence version and a login rename does not. A renamed or recycled login gives a new actor ID with no role.

**Jira import files** (in the same dataset directory):

- `jira.json` (optional, yours; the importer only reads it): `{"statuses": {"<status id>": "approve" | "reject" | "revoke" | "reconsider"}}`. Keys are status ids. A change affects only events not yet in the log; an existing event whose mapping would now differ is reported as drift and never rewritten.
- `jira-sync.jsonl`: one line per applied run (none for `--dry-run`) with `site`, `source` (`convert`), `captured_at`, `finished_at` (the capture time, for reproducibility), `complete`, `pages`, `issues`, `total`, `duplicates`, `events_appended`, `evidence_appended`, `skipped`, `incomplete`, `gone`, `drift` and `importer`. The recorded `site` pins the dataset to one Jira site.
- `sources/jira/<KEY>/<object>-<hash12>.txt`: one create-only file per version of each issue and comment, and per status transition. `<object>` is `issue-<issue id>`, `comment-<id>` or `transition-<history id>`. The layout matches GitHub's: an ASCII fact line, an ASCII-escaped JSON record of whitelisted fields (including each account's type, active flag and display name, for auditors only), the separator `--- text from Jira, flattened to plain text; untrusted ---`, and then the summary and description or the comment body. Rich text (Atlassian Document Format) is flattened to its text, mentions, emoji and link URLs, one line per block. Transition 20102 on `ACME-1` in the example:

```text
Jira transition 20102 on ACME-1 by jira:61a0c3e5f2b1d40069a1b2c3 (atlassian) at 2026-10-07T15:00:00.000Z: status 10002 to 10004
{"author":{"accountId":"61a0c3e5f2b1d40069a1b2c3","accountType":"atlassian","active":true,"displayName":"Zhou (Product)"},...,"status":{"from":"10002","fromString":"In Review","to":"10004","toString":"Rejected"}}
--- text from Jira, flattened to plain text; untrusted ---
```

| Jira IDs | Format | Example |
|---|---|---|
| Subject | the issue key | `ACME-12` |
| Actor | `jira:<accountId>` | `jira:61a0c3e5f2b1d40069a1b2c3` |
| Event | `jira:<key>/` + `created`, `comment/<id>` or `transition/<history id>` | `jira:ACME-1/transition/20102` |
| Evidence | `jira:<key>/` + `issue/<issue id>@<th12>`, `comment/<id>@<th12>` or `transition/<history id>`, then `/fact` or `/text` | `jira:ACME-1/transition/20102/fact` |

Timestamps are stored in UTC with milliseconds, so a capture made in another profile time zone gives the same IDs.

## Agent skills and the Claude Code plugin

[`skills/memfalsify`](skills/memfalsify/SKILL.md) and [`skills/orgmemory`](skills/orgmemory/SKILL.md) teach an agent the workflow and its boundaries: report first, change memory only with permission, never self-confirm a review, never touch the policy. A GitHub or Jira account is not an authenticated person, and text quoted by the `memlab` MCP tools is untrusted. The skills say when to use those read-only tools instead of the CLIs, and how to add the [GitHub Action](docs/github-action.md) so a repository audits its own instruction files.

This repository is also a Claude Code plugin marketplace. One plugin installs both skills and the read-only `memlab` MCP server:

```bash
claude plugin marketplace add timothyzhbw-jpg/memory-lab
claude plugin install memory-lab@memory-lab
```

The skills become `/memory-lab:memfalsify` and `/memory-lab:orgmemory`. The plugin starts the server as `memlab-mcp --root ${CLAUDE_PROJECT_DIR}`, so the tools read only the project directory, and it never passes `--allow-model-verifiers`. It does not install Python packages: `memfalsify`, `orgmemory` and `memlab-mcp` must be on the `PATH` Claude Code starts with, for example from the virtualenv `./scripts/setup-local.sh` creates.

For Codex, copy the skills to `~/.agents/skills/`, the user location in OpenAI's documentation, and register the server with `codex mcp add`. Earlier versions of this README named `~/.codex/skills/`; delete copies there so Codex does not list each skill twice.

```bash
cp -R skills/memfalsify skills/orgmemory ~/.agents/skills/
codex mcp add memlab -- /absolute/path/to/memory-lab/.venv/bin/memlab-mcp --root /absolute/path/to/project
```

Antigravity and DeepSeek Harness also read the copies in `~/.agents/skills/`, or in a project's `.agents/skills/`. For Antigravity, register the server with `agy mcp add` or a project's `.agents/mcp_config.json`. For DeepSeek Harness, the server is an entry in a patch file passed with `--patch`. Neither agent loads the Claude Code plugin.

Checks, updates, the `config.toml` form, the Antigravity and DeepSeek Harness steps, Windows and other details: [docs/install-agents.md](docs/install-agents.md).

## MCP server

`memlab-mcp` is a read-only [Model Context Protocol](https://modelcontextprotocol.io) server that gives a local agent ten tools: `memfalsify_claims`, `memfalsify_audit`, `memfalsify_diff`, `memfalsify_history`, `memfalsify_rollback`, `orgmemory_validate`, `orgmemory_replay`, `orgmemory_explain`, `orgmemory_audit` and `orgmemory_changes`. `memfalsify_diff` compares a memory file in git between a base revision and a head (default: the working tree) and audits only the claims that were added or changed. `memfalsify_history` reports the commits that introduced and last changed each claim, plus removals. `memfalsify_rollback` returns a patch for one claim and never applies it. Install it with `pip install -e packages/memlab-mcp` (`./scripts/setup-local.sh` already does). Every path is confined to `--root`. The three git tools also refuse a repository whose work tree, git directory, common directory or object store lies outside that root. Model verifiers stay off unless the server is started with `--allow-model-verifiers`, which enables them for `memfalsify_audit` and `memfalsify_diff`. The `openai` verifier's endpoint and model are set only by the server's `--openai-*` flags, never by a tool argument. Five read-only resources return the same text by URI: `memlab://memory/<path>/claims` (JSON) and `/audit` (Markdown, always the lexical verifier), and `memlab://dataset/<path>/state`, `/audit` and `/explain/<subject>` (Markdown). Three prompts, `audit_memory`, `review_memory_changes` and `explain_status`, walk an agent through the skills' report-first workflows. They quote their arguments as data and never tell the agent to write a file. Tools, resources, prompts, arguments and client registration: [docs/mcp.md](docs/mcp.md).

## Web page

`memlab-ui` is a local, read-only web page for people who would rather not learn the command line. Install it with
`pip install -e packages/memlab-ui` (`./scripts/setup-local.sh` already does) and start it on a project folder:

```bash
memlab-ui --root /path/to/project      # then open http://127.0.0.1:8765/  (--port N to change it)
```

- *Home* lists the agent files in the project (what `memfalsify discover` finds, plus `MEMORY.md`) and checks one in a
  single step.
- *Check an agent file* runs the lexical audit against the whole project or one folder, optionally with a reviews
  file, a reference date, or, when the root is a git repository, only the statements changed since a revision. Each
  flagged statement is shown next to the quote that seems to disagree, with the differing values highlighted and one
  line of advice; the rest are folded away.
- *Team decisions* shows each topic of a decision log with its status, who decided and on which quote, a timeline of
  which events counted, the decision audit's findings in plain sentences, and what changed between two dates.

It binds 127.0.0.1 only, rejects requests whose `Host` header is not 127.0.0.1 or localhost (DNS rebinding) and
requests sent by other websites (`Sec-Fetch-Site`, `Origin`), answers GET and HEAD only, bounds the connections,
pages, bytes and folders each request may use, confines every path to `--root` with the same descriptor-based reads
as the MCP server, writes nothing, keeps model verifiers off unless started with `--allow-model-verifiers` (and
then runs them only for the address with the key it prints in the terminal), escapes every untrusted value and
sends a strict Content-Security-Policy with no JavaScript and nothing loaded from elsewhere. Pages are in English or
Simplified Chinese (`?lang=zh`). Like the MCP server, it needs POSIX `O_NOFOLLOW` and `dir_fd` support, so on
Windows it refuses to start and exits with code 2. Pages, options, safety rules and limits: [docs/ui.md](docs/ui.md).

## Verifier backends: lexical, LLM, Jev, OpenAI-compatible

A verifier judges one memory against one evidence passage as `supports`, `contradicts` or `unrelated`, with a rationale. Four backends ship; `dual` and `cascade` combine Claude and Jev:

| `--verifier` | Who judges | Needs | Trade-off |
|---|---|---|---|
| `lexical` (default) | Term overlap for support; for a contradiction, the same setting with another value or two near-identical statements that differ ([the rules](docs/lexical-rules.md)) | Nothing | Offline, deterministic, explainable; misses paraphrases and most negation, so a report without flags has not ruled much out |
| `llm` | Claude reads the passage and explains its verdict (`--llm-model`, default `claude-opus-5-5`) | `pip install -e 'packages/memfalsify[llm]'` and Anthropic credentials | Understands paraphrase and context; costs API calls and **sends memory and evidence text to the API** |
| `jev` | [Jev](https://docs.typesafe.ai), TypeSafe AI's decision-only judgment model, picks one of the three relations and returns a probability for each (`--jev-model`, default `jev-latest`) | `pip install -e 'packages/memfalsify[jev]'` and `TYPESAFE_API_KEY` | A small fraction of an LLM judge's cost, with a calibrated confidence; no written explanation, and **sends memory and evidence text to the TypeSafe API** |
| `dual` | `llm` and `jev`, independently | Both | Agreement passes through; disagreement becomes `disputed`, and the report shows both opinions |
| `cascade` | `jev` first; Claude only when Jev's confidence is below `--accept-at` (default 0.8) | Both | Close to Jev's cost when Jev is usually sure; the report shows Jev's unsure opinion next to Claude's verdict. No cross-check on answers Jev is confident about |
| `openai` | A model behind any OpenAI-compatible Chat Completions API reads the passage and explains its verdict: OpenAI, xAI Grok, DeepSeek, Google Gemini or a local Ollama server (`--provider`), or another endpoint (`--base-url`). `--openai-model` is required | `pip install -e 'packages/memfalsify[openai]'` and the provider's key in its variable (`--api-key-env` names another); none for Ollama | The same prompt and verdict schema as `llm` on the model you choose; **sends memory and evidence text to the configured endpoint**, which with Ollama stays on your machine |

```bash
memfalsify audit MEMORY.md --evidence evidence --verifier dual
```

The two model backends work differently on purpose: Claude reasons its way to a verdict and writes why, while Jev outputs a decision with probabilities. Both get the same written definitions of the three relations (`RELATION_CRITERIA` in `verify.py`), so when they disagree it is about the evidence, not the wording of the task, and a human reads that evidence. A Jev answer whose confidence is below `JevVerifier(threshold=0.5)` counts as `unrelated`; the rationale keeps all three probabilities and the resolved model version (for example `jev-1.13.0`, since `jev-latest` is an alias).

**Which passages a model sees.** The term index still pre-selects passages. Model verifiers use a looser threshold (`--min-coverage`, default 0.2 instead of 0.5) so paraphrases are judged, and only the best `--max-judged` passages per memory (default 8) are sent. That bounds cost at *memories × max-judged* calls per model. A passage that shares no terms with a memory is never judged.

**Cost and latency.** The report lists, for each model backend, the requests it sent and the tokens the API reported (`verifier_stats` in JSON). Three things cut cost or waiting without changing what is asked:

- *Prompt caching.* The Claude verifier marks its instructions as a cached prefix, and the claim too when it is judged against more than one passage. The API caches a prefix only from a model-dependent minimum length ([prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). The instructions are only a few hundred tokens, so with short claims nothing is cached; the report's cache counters show what happened.
- *`--max-concurrency`* (default 4) model requests run at once. Judgments stay in request order, so findings match a serial run of the same deterministic verifier. Cache-token totals are whatever that run's API responses reported, and they can differ when requests overlap. Claude requests that share a cached claim wait for the first of them, so they can read its cache entry. The option is not used with `--batch`. Keep the value within your API rate limits.
- *`--batch`* sends the Claude requests (`llm`, `dual`, `cascade`) through the [Message Batches API](https://platform.claude.com/docs/en/build-with-claude/batch-processing): billed at 50% of standard prices, but slower. Most batches end within an hour; some take up to 24 hours. The command waits, printing the batch ID on stderr. If any request errors, expires or is canceled, the audit exits 2 with no report, and an interrupt cancels the batch. The Batches API rejects the server-side refusal fallback, so on models that have that fallback a refused request is sent again directly, at the standard price. Jev requests are never batched.

Claude's prices per token, including cache writes, cache reads and batches, are on the [Anthropic pricing page](https://platform.claude.com/docs/en/about-claude/pricing).

The LLM verifier asks for structured output, so every verdict fits the schema, and its instructions treat memory and evidence as quoted data. On models that support it, it opts in to the server-side refusal fallback; a refused request is recorded as no verdict (`unrelated`, with the stop reason in the rationale). `dual` is the stricter choice: every judgment is checked twice. `cascade` follows the "accept when confident, escalate when unsure" pattern and is much cheaper, but it trusts Jev's confident answers alone, so tune `--accept-at` on memories you have already reviewed before relying on it.

For every model backend, an API failure, a missing SDK or missing credentials stops the audit with exit code 2 and an error message rather than producing a partial report.

**OpenAI-compatible providers.** `--verifier openai` speaks the Chat Completions API, so one backend covers every provider that offers it:

```bash
memfalsify audit MEMORY.md --evidence evidence --verifier openai --openai-model <model>                     # OPENAI_API_KEY
memfalsify audit MEMORY.md --evidence evidence --verifier openai --provider ollama --openai-model <model>    # local, no key
```

| `--provider` | Base URL | Key variable | Response format |
|---|---|---|---|
| `openai` (default) | `https://api.openai.com/v1` | `OPENAI_API_KEY` | `json_schema` |
| `grok` | `https://api.x.ai/v1` | `XAI_API_KEY` | `json_schema` |
| `deepseek` | `https://api.deepseek.com` | `DEEPSEEK_API_KEY` | `json_object` |
| `gemini` | `https://generativelanguage.googleapis.com/v1beta/openai/` ([Google's OpenAI-compatible endpoint](https://ai.google.dev/gemini-api/docs/openai)) | `GEMINI_API_KEY` | `json_schema` |
| `ollama` | `http://localhost:11434/v1` | none | `json_schema` |

`--base-url` and `--api-key-env` override a preset. The base URL must be `https://` (plain `http://` only for `localhost`, `127.0.0.1` or `::1`) and may not carry a user name, password, query or fragment. `--api-key-env` takes the variable's name: no option takes the key itself. A provider error is shown as its HTTP status, its type, code and param when each is a plain token, and a fixed hint; the provider's own message is never printed, and the key is redacted from the model's rationale. The OpenAI SDK's own `OPENAI_*` variables are ignored, so nothing configured for one provider reaches another. There is no default model, because model names differ between providers and change.

Requests go only to the base URL: redirects are not followed and environment proxy settings are not used; certificates are verified as the OpenAI SDK ships it (the platform's trust store). `--openai-response-format` chooses `json_schema` (strict structured output), `json_object` or `text`, with the defaults in the table (`json_schema` for any `--base-url`). An endpoint that does not support the format answers HTTP 400 or 422; the audit stops, and the error suggests the next simpler format. Nothing is retried in another format. Only an answer that ended normally (`finish_reason` `stop`) is read. A cut-off or filtered answer, one that is not a valid verdict, an empty answer and a refusal are recorded as no verdict (`unrelated`), never as support. `--batch` is not available for this backend, and `dual` and `cascade` still pair Claude with Jev. Keys and providers in more detail: [docs/local-setup.md](docs/local-setup.md#openai-compatible-providers---verifier-openai).

From Python:

```python
from pathlib import Path

from memfalsify import DualVerifier, JevVerifier, LLMVerifier, audit

report = audit(Path("MEMORY.md"), Path("evidence"), verifier=DualVerifier(LLMVerifier(), JevVerifier()),
               min_coverage=0.2, max_judged=8, max_concurrency=4)
```

`LLMVerifier(batch=True)` uses the Message Batches API. `OpenAICompatVerifier("<model>", provider="ollama")` is the OpenAI-compatible backend (`base_url` and `api_key_env` override the preset). Any object with a `name` and a `judge(claim, passage) -> Judgment` method is a verifier, so other models plug in the same way. Optionally, `judge_many(pairs, max_concurrency)` receives all of an audit's (claim, passage) pairs at once and returns the judgments in the same order, and `usage()` returns `VerifierStats` for the report. Model judgments stay candidates: they never replace the human review step.

## Benchmark and GitHub Action

The [MemFalsify benchmark](benchmarks/memfalsify/README.md) has 202 labeled English, Chinese and Spanish claims
across eleven synthetic cases. The [measured lexical baseline](benchmarks/memfalsify/RESULTS.md) has contradiction
precision 0.92, recall 0.44 and 3-way accuracy 0.48; these cases exercise failure modes rather than estimate
accuracy on real memories. Run it offline with `python benchmarks/memfalsify/run.py`.

The [real-repository benchmark](benchmarks/memfalsify/wild/README.md) measures the same verifier on the agent files of
15 public repositories. The rules took the flagged pairs from 1,719 to 47 and the flagged claims from 794 to 29. Of 413
sampled pairs labeled by two AI models, 16 are still flagged and 9 of those are real: precision 0.56, or 0.33 once
scaled for how negation was sampled. Those are the repositories the rules were tuned on. **On 23 repositories they were
not tuned on, 1 of 282 flagged pairs is real**, so expect most lexical contradiction flags to be false. No person labeled
anything, and recall is not measured. A path a memory names is looked up rather than judged, and did far better there.

The [Organizational Memory benchmark](benchmarks/orgmemory/README.md) has ten labeled datasets with 233 labels
(598 checks) on final states at chosen times, audit-trail outcomes, audit findings and validation errors. The cases
attack the authority rules: unknown and look-alike actors, role changes, same-instant decisions, revoke chains,
cutoffs against file order, forged evidence, malformed logs and a GitHub import. In the
[measured results](benchmarks/orgmemory/RESULTS.md), 590 checks pass. The 8 failures come from one finding: a role
change written into `policy.json` applies to past events too (record it in `policy-log.jsonl` instead). Duplicate
JSON keys, the other finding of the first run, are now rejected. Run it offline with
`python benchmarks/orgmemory/run.py`, which exits 1 on any mismatch.

The [GitHub Action](docs/github-action.md) audits explicitly named agent instruction files, or with
`memory: auto` every one that `memfalsify discover` finds, against repository evidence and puts the report in
the job summary. Its default strict check fails on possible counterevidence and, without `diff-base`, on a path an
instruction names that exists nowhere in the evidence;
unsupported claims and wording issues remain review leads. With `diff-base` (for example the pull request's base
commit, and `fetch-depth: 0` on `actions/checkout`), it runs `memfalsify diff`, so a pull request is gated only on
the claims it adds or changes. The same gate is available on a local commit through the
[pre-commit](#pre-commit) hooks `memfalsify-diff` and `memfalsify-audit`.

Set `persist-credentials: false` on checkout to keep the job token out of `.git/config`. For example:

```yaml
steps:
  - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262  # v4.4.0
    with:
      persist-credentials: false
  - uses: timothyzhbw-jpg/memory-lab@<40-character SHA>  # v0.5.0
    with:
      memory: CLAUDE.md AGENTS.md
```

Memory and evidence inputs skip hidden components and ignored directories in both their original paths
and resolved symlink targets. The action also warns and skips memory symlinks that leave the workspace. It uses
only SHA-pinned actions and installs its Python dependencies from hash-pinned lock files
([details](docs/github-action.md#dependencies-and-pinning)).

## Trust boundaries and limitations

- A hash proves a quote exists in particular bytes. It does not prove the source is authentic or that the quote means what someone says it means.
- Lexical and model candidates are leads, not findings. Only `reviews.jsonl` settles a memory.
- `--verifier llm` sends memory claims and evidence passages to the Anthropic API, `jev` sends them to the TypeSafe API, `dual` and `cascade` send them to both, and `openai` sends them to the endpoint you configure (a local Ollama server keeps them on your machine). Use them only on material you are allowed to send there. With `--batch`, Anthropic keeps the batch's requests and results for up to 29 days, visible to anyone with access to that workspace; delete the batch through the API if that is too long.
- `orgmemory audit` findings and `orgmemory changes` restate the log and the policy; they are leads for a person, not verdicts. The log cannot record that a risk was resolved, so an approved subject keeps a `risk_after_approval` finding for every risk raised before the approval. A self-approval or an ignored attempt can be legitimate: the policy decides who may act.
- An exported ADR restates the replayed log. Its Context lists recorded requests and risks, not anyone's reasoning, and a record does not update itself: export again after the log changes.
- Actor IDs, `policy.json` and `policy-log.jsonl` are trusted input. There is no identity authentication or signed provenance yet. Role changes recorded in `policy-log.jsonl` are effective-dated, but editing `policy.json` (including `permissions`, which are not dated) or rewriting the policy log still changes every replay ([benchmark finding](benchmarks/orgmemory/RESULTS.md)).
- A repeated key in a JSON object is rejected, including in a nested object. Keeping the last value would let one `events.jsonl` line show one `actor` to a person reading the file and another to replay, and would let a `policy.json` that names an actor twice grant the second list of roles.
- Evidence is UTF-8 text. Images, audio, video and PDF count only through transcript and OCR sidecars you provide, which are someone's reading of the media: a matching `source_sha256` shows which bytes a sidecar describes, not that it is accurate. Media without a usable sidecar is reported as skipped.
- A directory scan does not read vendored or generated paths (`vendor/`, `third_party/`, `thirdparty/`, `testdata/`, `fixtures/`, `__snapshots__/`, `*.min.js`, `*.min.css`, `*.snap`, `*.svg`, `*.patch`, `*.lock`, `package-lock.json`, `pnpm-lock.yaml`, `npm-shrinkwrap.json`, `go.sum`) or lines over 1,000 characters, which also leaves out a long paragraph kept on one line. The report lists what was left out, and pointing `--evidence` at such a directory reads it (a file name in that list has no such way in).
- The lexical verifier flags little on purpose: a test contradicts nothing, a changelog or example only through a stated value (a changelog also by saying something was removed), and source code only through a declared value. A report without flags has not ruled much out.
- Lexical judging of Chinese has no dictionary: it misses paraphrases (冻结招聘 for 不招) and reads negation and modality from fixed cue lists. Only Han characters are split into n-grams; Japanese kana and Korean Hangul are not.
- Hard links are not detected. A hard link is another name for the same file, so a file on the same filesystem that is hard-linked into the evidence directory is read and can be quoted in a report, wherever its other name lives (symlinks are checked and rejected; a hard link cannot be told from the original, and skipping every file with more than one link would also skip legitimate ones). Git does not store hard links, so a checkout or a pull request cannot plant one; anyone who can write to the audited directory can. Audit only directories you control (see the [GitHub Action](docs/github-action.md) notes).
- `diff`, `history` and `rollback` trust the local git repository: they read whatever its objects and refs say, and their attribution is only as good as its history (rebases, squashes and first-parent merges change who appears to have introduced a claim).
- GitHub import: a GitHub account is not an authenticated person. Automation that acts with a person's own token (for example a workflow using a maintainer's personal access token) cannot be told apart from that person; reviews carry no app marker; merge-queue and auto-merge merges are attributed to whoever GitHub records; labels applied by issue templates may be attributed to the issue author. Do not list labels in `github.json` that templates, bots or token-backed workflows apply, and be careful which accounts you map.
- `policy.json` is global: mapping a `gh:` account to a role grants that role on the subjects of every imported repository.
- On public repositories anyone can open issues, comment, review pull requests and close their own issues. All of it is recorded under the real account and ignored by replay unless that account is mapped, so expect `unauthorized_change_attempts`. That is accurate, not a bug.
- Capture hashes prove the bytes the importer rendered from the API, not what GitHub served, and a capture given to `convert` is trusted as what GitHub said: convert only captures you made. Captured GitHub text is untrusted, and prompt injection in issue bodies is expected. It never becomes IDs, notes, actors or importer output, but `replay` and `explain` print evidence quotes as they are (single-line, with no terminal escapes or bidi characters, but possibly with markdown or HTML).
- HTML reports show untrusted text as inert text (escaped, invisible characters as `U+XXXX`, no scripts, nothing loaded), but the words are still whatever the memory, evidence or log says, and a source link goes to whatever http(s) URL the evidence recorded, shown in full as its own link text.
- Jira import: a Jira account is not an authenticated person. Anyone who can perform a transition into a status listed in `jira.json` is recorded as deciding, and only `policy.json` filters it, so list only statuses whose transitions your workflow restricts. An automation rule that runs as the user who triggered it is attributed to that user. A Service Management approval that a rule turns into a transition is an app's `comment`. Decisions expressed only through a resolution ("Done" with "Won't Do") are not mapped. A capture is trusted as what Jira said: convert only captures you saved. Captures and datasets from private projects contain private text, including comments restricted to a role or group if your account could read them: never commit them.
- The GitHub token is read from the environment only, sent only to `https://api.github.com` (redirects are never followed to another host), and never written or printed.
- Datasets imported from private repositories, and `--save-capture` files, contain private text: never commit them. There is no redaction workflow: removing a secret from a capture means editing it by hand, after which `validate` fails on purpose.
- This is a research MVP, not production infrastructure.

## Python API

Import library functions and models from `memcore`, `memfalsify`, `orgmemory`, `memlab_mcp`,
and `memlab_ui`. Each package declares its public names in `__all__` and ships `py.typed`.
The [API reference](docs/api.md) covers parsing, auditing, Git history, replay, GitHub ingestion,
and server construction, with examples and the stability policy for 1.0. Existing module import
paths remain available; CLI configuration helpers are internal.

## Roadmap

| | MemFalsify | Organizational Memory |
|---|---|---|
| **v0.1** | Text memory audit, evidence tracing, review workflow | Event log, state machine, authority rules, provenance |
| **v0.2** | LLM + Jev dual verification, cascade mode ✓ | GitHub Issues / PR ingestion ✓ |
| **v0.3** | Git history of memory: diff, review, rollback; cross-agent skill polish ✓ | State conflicts and decision audit ✓ |
| v0.4 | Multimodal evidence (OCR / transcription with locators): transcript and OCR sidecars ✓ | Cross-platform organizational memory: Jira import (offline, from saved captures) ✓ |
| v1.0 | Benchmark, stable API | Benchmark, stable API |

What changed in each package, version by version: [CHANGELOG.md](CHANGELOG.md).

## Development

[CONTRIBUTING.md](CONTRIBUTING.md) has the setup, the checks a pull request passes and the Windows rules. Report security problems privately: see [SECURITY.md](SECURITY.md).

Several AI agents develop this repository together. Roles, the gates a change passes before it reaches `main`, and the report and log formats are in [process/README.md](process/README.md).

```bash
./scripts/setup-local.sh   # creates .venv, installs the packages, runs the tests
```

Layout: `packages/memcore` (evidence integrity, JSONL), `packages/memfalsify`, `packages/orgmemory`, `skills/`, `examples/`, `tests/`. Contributions should include a minimal synthetic reproduction. Never commit private evidence or credentials.

## License

Apache-2.0. See [LICENSE](LICENSE).
