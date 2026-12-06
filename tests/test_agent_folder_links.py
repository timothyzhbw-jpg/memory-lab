"""Links in and around hidden agent folders: no surface prints a config as claims.

Parsing confines a memory file to its own folder, whose own name it cannot see: inside ``.agents/``, both
``AGENTS.md -> mcp_config.json`` and a link to ``notes.md -> mcp_config.json`` stayed inside that folder and were read.
Two rules close that, shared by every surface:

- memcore's input policy refuses a file named like Markdown that resolves to a file that is not (``NOT_MARKDOWN``),
  whatever root the check starts from: a named file, its links, discovery, the directory audit, memlab-mcp, memlab-ui
  and the Action.
- ``discover`` and the directory audit check every file, and every file a chosen file links to, against the directory,
  as memlab-mcp checks reads against its workspace.

Each config holds a fake value that must never reach any output, in any format.
"""
import json
import os
import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from conftest import write_text_exact
from memcore.paths import NOT_MARKDOWN, InputPathError, input_path
from memfalsify import memory_diff, parse_memory
from memfalsify.auditdir import select_memories
from memfalsify.cli import app
from memfalsify.discover import discover
from memfalsify.memory import parse_memory_within

runner = CliRunner()
needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")

CONFIG = '{"mcpServers": {"memlab": {"command": "memlab-mcp", "env": {"EXAMPLE_API_KEY": "FAKE-NOT-A-SECRET"}}}}\n'
SETTINGS = '{"env": {"EXAMPLE_TOKEN": "FAKE-NOT-A-SECRET"}, "permissions": {"allow": ["Bash(make test)"]}}\n'
WORKFLOW = "env:\n  DEPLOY_TOKEN: FAKE-NOT-A-SECRET\n"
ROOT_AGENTS = "- The database runs PostgreSQL 15.\n"
FORMATS = ("markdown", "json", "html")
NOTES = "- The release notes live beside the agent file.\n"


def write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        write_text_exact(path, text)


def link(make_symlink, path: Path, target: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    make_symlink(path, target)


def leaked(text: str) -> bool:
    return any(word in text for word in ("FAKE-NOT-A-SECRET", "EXAMPLE_API_KEY", "EXAMPLE_TOKEN", "DEPLOY_TOKEN"))


def invoke(*args: str):
    return runner.invoke(app, list(args))


def audit_all(*args: str) -> dict[str, str]:
    """``memfalsify audit ARGS`` in every format: output by format, after checking nothing leaked."""
    outputs = {}
    for fmt in FORMATS:
        result = invoke("audit", "--as-of", "2026-10-10", "--format", fmt, *args)
        assert result.exit_code == 0, result.output
        assert not leaked(result.output), fmt
        outputs[fmt] = result.stdout
    return outputs


def skips(report: dict) -> list[tuple[str, str]]:
    return [(s["path"], s["reason"]) for s in report["skipped_evidence"] if s["reason"].startswith("memory skipped")]


def claim_texts(path: str) -> list[str]:
    result = invoke("claims", path)
    assert result.exit_code == 0 and not leaked(result.output), result.output
    return [json.loads(line)["text"] for line in result.stdout.splitlines()]


# (agent file, its symlink target, the target's text, the reason when the file is named: from its own folder the
# config is no hidden file, so the new rule is what refuses it; a link out of the folder was refused before)
LINKED = [(".agents/AGENTS.md", "mcp_config.json", CONFIG, NOT_MARKDOWN),
          (".agents/GEMINI.md", "mcp_config.json", CONFIG, NOT_MARKDOWN),
          (".claude/CLAUDE.md", "settings.local.json", SETTINGS, NOT_MARKDOWN),
          (".github/copilot-instructions.md", "workflows/deploy.yml", WORKFLOW, NOT_MARKDOWN),
          (".cursor/rules/api.mdc", "../mcp.json", CONFIG, "path escapes root")]


# --- the shared rule -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name, target, refused", [
    ("AGENTS.md", "mcp_config.json", True),
    ("notes.md", "settings.local.json", True),
    ("GEMINI.MD", "settings.json", True),
    ("api.mdc", "deploy.yml", True),
    (".cursorrules", "token.txt", True),
    ("CLAUDE.md", "AGENTS.md", False),
    ("AGENTS.md", "rules/main.markdown", False),
    ("AGENTS.md", "docs/agents.mdx", False),
    ("api.mdc", "shared.mdc", False),
    (".windsurfrules", ".cursorrules", False),
    ("memory.txt", "memory-2026.txt", False),  # named like no instruction file: the name the user gave decides
])
def test_a_markdown_name_never_resolves_to_a_file_that_is_not_markdown(tmp_path, make_symlink, name, target, refused):
    write(tmp_path, {target: "- The cache uses Redis 7.\n"})
    link(make_symlink, tmp_path / name, target)
    if refused:
        with pytest.raises(InputPathError, match=NOT_MARKDOWN):
            input_path(tmp_path, tmp_path / name, instructions=True)
    else:
        assert input_path(tmp_path, tmp_path / name, instructions=True) == (tmp_path / target).resolve()
    if not name.startswith("."):
        input_path(tmp_path, tmp_path / name)  # evidence may be any file: the rule is for memory inputs


# --- discovery -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("agent, target, config, _named", LINKED)
def test_discovery_skips_an_agent_file_that_leads_to_a_hidden_file_of_another_kind(tmp_path, make_symlink, agent,
                                                                                   target, config, _named):
    write(tmp_path, {"AGENTS.md": ROOT_AGENTS, os.path.normpath(Path(agent).parent / target): config})
    link(make_symlink, tmp_path / agent, target)
    found = discover(tmp_path)
    assert found.distinct == ["AGENTS.md"]
    assert [(s.path, s.reason) for s in found.skipped] == [(agent, "hidden component in resolved path")]
    for fmt in ("markdown", "json"):
        result = invoke("discover", str(tmp_path), "--format", fmt)
        assert result.exit_code == 0 and agent in result.stdout and not leaked(result.output)
    # The directory audit takes what discovery lists: both count one file, and pass over the same places.
    assert select_memories(tmp_path) == (found.distinct, found.skipped)


def test_discovery_still_lists_an_agent_file_that_leads_to_an_instruction_file(tmp_path, make_symlink):
    write(tmp_path, {"AGENTS.md": ROOT_AGENTS, ".agents/rules/main.md": "- Rules use tabs.\n"})
    link(make_symlink, tmp_path / ".claude/CLAUDE.md", "../AGENTS.md")
    link(make_symlink, tmp_path / ".agents/AGENTS.md", "rules/main.md")
    found = discover(tmp_path)
    assert [(f.path, f.same_as) for f in found.files] == [
        (".agents/AGENTS.md", ".agents/rules/main.md"), (".agents/rules/main.md", None),
        (".claude/CLAUDE.md", "AGENTS.md"), ("AGENTS.md", None)]
    assert found.skipped == []


def test_a_search_started_inside_an_agent_folder_skips_the_link_too(tmp_path, monkeypatch, make_symlink):
    """From inside ``.agents/`` the config is no hidden file; it is still no Markdown file."""
    write(tmp_path, {".agents/mcp_config.json": CONFIG, ".agents/CLAUDE.md": "- TypeScript rules ask for tabs.\n"})
    link(make_symlink, tmp_path / ".agents/AGENTS.md", "mcp_config.json")
    found = discover(tmp_path / ".agents")
    assert [(s.path, s.reason) for s in found.skipped] == [("AGENTS.md", NOT_MARKDOWN)]
    monkeypatch.chdir(tmp_path / ".agents")
    data = json.loads(audit_all()["json"])
    assert data["files"] == ["CLAUDE.md"]
    assert [(s["path"], s["reason"]) for s in data["not_searched"]] == [("AGENTS.md", NOT_MARKDOWN)]


def test_a_top_level_memory_that_leads_to_a_file_that_is_not_markdown_is_passed_over(tmp_path, make_symlink):
    write(tmp_path, {"AGENTS.md": ROOT_AGENTS, "deploy.env.json": CONFIG})
    link(make_symlink, tmp_path / "MEMORY.md", "deploy.env.json")
    names, passed_over = select_memories(tmp_path)
    assert names == ["AGENTS.md"]
    assert [(s.path, s.reason) for s in passed_over] == [("MEMORY.md", NOT_MARKDOWN)]


def test_a_top_level_memory_that_leads_into_an_agent_folder_is_passed_over(tmp_path, make_symlink):
    """As before: ``--exclude '.claude/**'`` must not be undone by an alias at the top."""
    write(tmp_path, {".claude/CLAUDE.md": "- Commits are signed.\n"})
    make_symlink(tmp_path / "MEMORY.md", ".claude/CLAUDE.md")
    names, passed_over = select_memories(tmp_path, exclude=[".claude/**"])
    assert names == []
    assert [(s.path, s.reason) for s in passed_over] == [("MEMORY.md", "hidden component in resolved path")]


# --- the directory audit -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("agent, config_name, config", [(".agents/AGENTS.md", "mcp_config.json", CONFIG),
                                                        (".claude/CLAUDE.md", "settings.local.json", SETTINGS)])
@pytest.mark.parametrize("notes_is_link", [True, False])
def test_the_directory_audit_follows_no_link_into_a_hidden_file_that_is_no_instruction_file(
        tmp_path, monkeypatch, make_symlink, agent, config_name, config, notes_is_link):
    """The link and the ``@`` import are refused as memlab-mcp refuses them: the path as named is in a hidden folder
    and names no instruction file, whether it is a link to the config or a plain file."""
    folder = Path(agent).parent.as_posix()
    write(tmp_path, {"AGENTS.md": ROOT_AGENTS, f"{folder}/{config_name}": config,
                     agent: "- The cache uses Redis 7.\n- Read [the notes](notes.md) before a release.\n\n@notes.md\n"})
    if notes_is_link:
        link(make_symlink, tmp_path / folder / "notes.md", config_name)
    else:
        write(tmp_path, {f"{folder}/notes.md": NOTES})
    monkeypatch.chdir(tmp_path)
    outputs = audit_all()
    assert "The release notes live beside" not in "".join(outputs.values())
    data = json.loads(outputs["json"])
    assert data["files"] == sorted([agent, "AGENTS.md"])
    report = next(r for r in data["reports"] if r["memory_file"] == agent)
    assert skips(report) == [(f"{folder}/notes.md", "memory skipped: hidden component in walked path")]
    assert [f["text"] for f in report["findings"]] == ["The cache uses Redis 7."]
    assert f"{folder}/notes.md" in outputs["markdown"] and "hidden component in walked path" in outputs["html"]


def test_the_directory_audit_follows_a_link_to_a_rule_file_but_not_where_a_linked_rule_leads(
        tmp_path, monkeypatch, make_symlink):
    write(tmp_path, {".claude/CLAUDE.md": "- Commits are signed.\n\n@rules/style.md\n@rules/secrets.md\n",
                     ".claude/rules/style.md": "- Style rules ask for tabs.\n",
                     ".claude/settings.local.json": SETTINGS})
    link(make_symlink, tmp_path / ".claude/rules/secrets.md", "../settings.local.json")
    monkeypatch.chdir(tmp_path)
    data = json.loads(audit_all()["json"])
    assert data["files"] == [".claude/CLAUDE.md", ".claude/rules/style.md"]
    assert [(s["path"], s["reason"]) for s in data["not_searched"]] == [
        (".claude/rules/secrets.md", "hidden component in resolved path")]
    report = data["reports"][0]
    assert skips(report) == [(".claude/rules/secrets.md", "memory skipped: hidden component in resolved path")]
    texts = [f["text"] for r in data["reports"] for f in r["findings"]]
    assert sorted(texts) == ["Commits are signed.", "Style rules ask for tabs."]


@pytest.mark.skipif(os.name == "nt", reason="Windows removes `..` from a path before it follows a symlink")
def test_the_directory_is_resolved_as_discovery_resolves_it(tmp_path, monkeypatch, make_symlink):
    """On POSIX, ``link/..`` is the parent of where ``link`` leads, not the folder holding ``link``."""
    write(tmp_path, {"real/.claude/CLAUDE.md": "- Commits are signed.\n\n@rules/a.md\n",
                     "real/.claude/notes.md": NOTES, "real/inner/README.md": "# Inner\n"})
    link(make_symlink, tmp_path / "real/.claude/rules/a.md", "../notes.md")
    make_symlink(tmp_path / "link", tmp_path / "real/inner", directory=True)
    monkeypatch.chdir(tmp_path)
    directory = Path("link/..")
    claims, _ = parse_memory_within(directory / ".claude/CLAUDE.md", directory)
    assert [c.text for c in claims] == ["Commits are signed."]
    assert claims == parse_memory_within(tmp_path / "real/.claude/CLAUDE.md", tmp_path / "real")[0]


# --- a file named on the command line ------------------------------------------------------------------------------

@pytest.mark.parametrize("agent, target, config, reason", LINKED)
def test_a_named_agent_file_that_leads_to_a_config_is_skipped(tmp_path, monkeypatch, make_symlink, agent, target,
                                                              config, reason):
    """What the memfalsify skill does with each file ``discover`` used to list: ``audit FILE --evidence .``."""
    write(tmp_path, {"AGENTS.md": ROOT_AGENTS, os.path.normpath(Path(agent).parent / target): config})
    link(make_symlink, tmp_path / agent, target)
    monkeypatch.chdir(tmp_path)
    report = json.loads(audit_all(agent, "--evidence", ".")["json"])
    assert report["findings"] == []
    assert skips(report) == [(Path(agent).name, "memory skipped: " + reason)]
    assert claim_texts(agent) == []
    assert parse_memory(tmp_path / agent) == ([], [])


@pytest.mark.parametrize("named, config_name, config", [
    (".agents/AGENTS.md", "mcp_config.json", CONFIG),
    (".claude/MEMORY.md", "settings.local.json", SETTINGS),  # no instruction file: read whatever it linked to
    (".gemini/GEMINI.md", "settings.json", SETTINGS),  # a config folder no agent documents for instructions
    ("agents/AGENTS.md", "mcp_config.json", CONFIG),  # agents -> .agents: no hidden folder in the path as named
])
def test_a_named_file_follows_no_link_that_leads_to_a_config(tmp_path, monkeypatch, make_symlink, named,
                                                             config_name, config):
    folder = Path(named).parent
    real = Path(".agents") if named.startswith("agents/") else folder
    write(tmp_path, {(real / config_name).as_posix(): config,
                     (real / Path(named).name).as_posix(): "- The cache uses Redis 7.\n- See [the notes](notes.md).\n"})
    link(make_symlink, tmp_path / real / "notes.md", config_name)
    if real != folder:
        make_symlink(tmp_path / folder, real, directory=True)
    monkeypatch.chdir(tmp_path)
    report = json.loads(audit_all(named, "--evidence", ".")["json"])
    assert [f["text"] for f in report["findings"]] == ["The cache uses Redis 7."]
    assert skips(report) == [("notes.md", "memory skipped: " + NOT_MARKDOWN)]
    assert claim_texts(named) == ["The cache uses Redis 7."]


def test_a_named_agent_folder_file_follows_a_plain_markdown_link_beside_it(tmp_path, monkeypatch):
    """A named file is confined to its own folder, as before; only a directory audit, like memlab-mcp, checks the
    folder's own name."""
    write(tmp_path, {".agents/AGENTS.md": "- The cache uses Redis 7.\n- See [the notes](notes.md).\n",
                     ".agents/notes.md": NOTES})
    monkeypatch.chdir(tmp_path)
    assert claim_texts(".agents/AGENTS.md") == ["The cache uses Redis 7.",
                                                "The release notes live beside the agent file."]


MEMORY = "- The reviewer checks migrations first.\n- Details are in [the topic file](topic.md).\n\n@RTK.md\n"
TOPIC = "- Topic files hold one subject each.\n"
RTK = "- Shell commands go through rtk.\n"
EXPECTED = ["The reviewer checks migrations first.", "Topic files hold one subject each.",
            "Shell commands go through rtk."]


@pytest.mark.parametrize("folder, name", [("home/.claude", "CLAUDE.md"), ("home/.gemini", "GEMINI.md"),
                                          (".claude/agent-memory/reviewer", "MEMORY.md"), (".memory", "MEMORY.md"),
                                          (".cache/clones/repo/docs", "MEMORY.md")])
def test_a_named_memory_kept_in_a_hidden_folder_reads_its_imports_as_before(tmp_path, monkeypatch, folder, name):
    """Such as the global ``~/.claude/CLAUDE.md`` that imports ``@RTK.md`` beside it."""
    write(tmp_path, {f"{folder}/{name}": MEMORY, f"{folder}/topic.md": TOPIC, f"{folder}/RTK.md": RTK})
    claims, files = parse_memory(tmp_path / folder / name)
    assert [c.text for c in claims] == EXPECTED
    assert [f.name for f in files] == [name, "topic.md", "RTK.md"]
    monkeypatch.chdir(tmp_path / folder)
    assert claim_texts(name) == EXPECTED


def test_links_to_markdown_in_a_hidden_memory_folder_are_still_followed(tmp_path, make_symlink):
    write(tmp_path, {".memory/current.md": MEMORY, ".memory/topic.md": TOPIC, ".memory/rtk-2026.md": RTK})
    make_symlink(tmp_path / ".memory/MEMORY.md", "current.md")
    make_symlink(tmp_path / ".memory/RTK.md", "rtk-2026.md")
    claims, _ = parse_memory(tmp_path / ".memory/MEMORY.md")
    assert [c.text for c in claims] == EXPECTED


def test_a_named_file_in_a_linked_agent_folder_is_read_as_before(tmp_path, make_symlink):
    write(tmp_path, {"shared/claude/CLAUDE.md": "- Shared rules ask for tabs.\n"})
    (tmp_path / "repo").mkdir()
    make_symlink(tmp_path / "repo/.claude", tmp_path / "shared/claude", directory=True)
    assert [c.text for c in parse_memory(tmp_path / "repo/.claude/CLAUDE.md")[0]] == ["Shared rules ask for tabs."]


# --- diff and history read what audit reads ------------------------------------------------------------------------

@needs_git
def test_diff_follows_no_link_that_leads_to_a_config(git_repo, monkeypatch, make_symlink):
    agent = "- The cache uses Redis 7.\n- Read [the notes](notes.md) first.\n"
    base = git_repo.commit("base", {".agents/AGENTS.md": agent, ".agents/notes.md": NOTES, "AGENTS.md": ROOT_AGENTS})
    memory = git_repo.root / ".agents/AGENTS.md"
    assert {c.change for c in memory_diff(memory, base, evidence_root=git_repo.root).changes} == {"unchanged"}
    (git_repo.root / ".agents/notes.md").unlink()
    write(git_repo.root, {".agents/mcp_config.json": CONFIG})
    make_symlink(git_repo.root / ".agents/notes.md", "mcp_config.json")
    monkeypatch.chdir(git_repo.root)
    for fmt in FORMATS:
        result = invoke("diff", ".agents/AGENTS.md", "--base", base, "--evidence", ".", "--format", fmt)
        assert result.exit_code == 0, result.output
        assert not leaked(result.output)
    report = memory_diff(memory, base, evidence_root=git_repo.root)
    assert [(c.change, c.old.text) for c in report.changes if c.change != "unchanged"] == [
        ("removed", "The release notes live beside the agent file.")]
    history = invoke("history", ".agents/AGENTS.md", "--format", "json")
    assert history.exit_code == 0 and not leaked(history.output), history.output


@needs_git
def test_diff_refuses_a_named_agent_file_that_leads_to_its_folder_config(git_repo, monkeypatch, make_symlink):
    base = git_repo.commit("base", {".agents/AGENTS.md": "- The cache uses Redis 7.\n"})
    (git_repo.root / ".agents/AGENTS.md").unlink()
    write(git_repo.root, {".agents/mcp_config.json": CONFIG})
    make_symlink(git_repo.root / ".agents/AGENTS.md", "mcp_config.json")
    monkeypatch.chdir(git_repo.root)
    result = invoke("diff", ".agents/AGENTS.md", "--base", base, "--format", "json")
    assert result.exit_code == 2 and f"memory skipped: {NOT_MARKDOWN}" in result.output
    assert not leaked(result.output)
