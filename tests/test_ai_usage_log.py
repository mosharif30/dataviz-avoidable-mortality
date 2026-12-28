"""Tests for the AI-usage logging hook (.claude/hooks/ai_usage_log.py): prompt numbering and redaction."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "ai_usage_log.py"
_spec = importlib.util.spec_from_file_location("ai_usage_log", HOOK)
hook = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hook)

CLEAR = ("<command-name>/clear</command-name>\n            <command-message>clear</command-message>\n"
         "            <command-args></command-args>")


def user(text, ts, **extra):
    return {"type": "user", "timestamp": ts, "message": {"role": "user", "content": text}, **extra}


def assistant(text, ts):
    return {"type": "assistant", "timestamp": ts,
            "message": {"role": "assistant", "model": "claude-opus-5-5",
                        "content": [{"type": "text", "text": text}]}}


@pytest.mark.parametrize("text,expected", [
    (CLEAR, "/clear"),
    ("/clear", "/clear"),
    ("<command-name>/code-review</command-name>", None),  # a skill command is a real request
    ("please /clear the cache", None),
    ("commit and push", None),
])
def test_not_prompt_command(text, expected):
    assert hook.not_prompt_command(text) == expected


def test_render_does_not_number_clear(tmp_path):
    transcript = tmp_path / "t.jsonl"
    entries = [
        user("<local-command-caveat>caveat</local-command-caveat>", "2026-12-14T18:28:05Z", isMeta=True),
        user(CLEAR, "2026-12-14T18:28:05Z"),
        user("Write src/download_eurostat.py", "2026-12-14T18:28:25Z", origin={"kind": "human"}),
        assistant("Done.", "2026-12-14T18:29:00Z"),
        user("commit and push", "2026-12-14T18:30:00Z", origin={"kind": "human"}),
    ]
    transcript.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
    md = hook.render_session(str(transcript), "abcd1234-0000", "tester")
    assert "## Command /clear, not a prompt (" in md
    assert hook.prompt_heading_numbers(md) == [1, 2]
    assert "- Prompts: 2\n" in md
    assert md.index("Write src/download_eurostat.py") > md.index("## Prompt 1 (")


def command(name):
    return "<command-name>%s</command-name>\n<command-message>%s</command-message>" % (name, name[1:])


@pytest.mark.parametrize("name", ["/login", "/model"])  # /model: known only by its output
@pytest.mark.parametrize("tag", ["local-command-stdout", "local-command-stderr"])
def test_render_does_not_number_local_command_or_its_output(tmp_path, name, tag):
    transcript = tmp_path / "t.jsonl"
    entries = [
        user("<local-command-caveat>caveat</local-command-caveat>", "2026-12-28T15:46:28Z", isMeta=True),
        user(command(name), "2026-12-28T15:46:28Z"),
        user("<%s>Finished</%s>" % (tag, tag), "2026-12-28T15:46:28Z"),
        user("Write the merge log", "2026-12-28T15:46:43Z", origin={"kind": "human"}),
        assistant("Done.", "2026-12-28T15:50:00Z"),
    ]
    transcript.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
    md = hook.render_session(str(transcript), "abcd1234-0000", "tester")
    assert "## Command %s, not a prompt (" % name in md
    assert "## Command output, not a prompt (" in md and "Finished" in md  # still in the log
    assert hook.prompt_heading_numbers(md) == [1]
    assert "- Prompts: 1\n" in md
    assert md.index("Write the merge log") > md.index("## Prompt 1 (")


def test_render_numbers_a_skill_command(tmp_path):
    transcript = tmp_path / "t.jsonl"
    entries = [
        user(command("/code-review"), "2026-12-28T15:46:28Z"),
        user("Review the current diff", "2026-12-28T15:46:28Z", isMeta=True),
        assistant("Reviewed.", "2026-12-28T15:50:00Z"),
    ]
    transcript.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
    assert hook.prompt_heading_numbers(hook.render_session(str(transcript), "abcd1234-0000", "tester")) == [1]


def test_session_with_only_clear_has_no_file(tmp_path):
    transcript = tmp_path / "t.jsonl"
    transcript.write_text(json.dumps(user(CLEAR, "2026-12-14T18:28:05Z")) + "\n", encoding="utf-8")
    assert hook.render_session(str(transcript), "abcd1234-0000", "tester") is None


def tool_call(command, ts, tool_id="t1"):
    return {"type": "assistant", "timestamp": ts,
            "message": {"role": "assistant", "model": "claude-opus-5-5",
                        "content": [{"type": "tool_use", "id": tool_id, "name": "Bash",
                                     "input": {"command": command}}]}}


def tool_output(text, ts, tool_id="t1"):
    return {"type": "user", "timestamp": ts,
            "message": {"role": "user",
                        "content": [{"type": "tool_result", "tool_use_id": tool_id, "content": text}]}}


def test_fence_is_longer_than_any_backtick_run():
    assert hook.fence("plain").splitlines()[0].strip() == "```"
    assert hook.fence("a ``` b").splitlines()[0].strip() == "````"
    assert hook.fence("x\n`````\ny").splitlines()[0].strip() == "``````"


def test_quoted_prompt_headings_are_not_read_as_prompts(tmp_path):
    # A tool output that quotes a session file: it holds ``` fences and "## Prompt" lines.
    quoted = (
        "<!-- ai-usage-log v4 -->\n"
        "## Prompt 1 (2026-12-19 20:46:30 +0100)\n\n"
        "```bash\nls\n```\n"
        "## main...origin/main\n"
        "## Prompt 7 (2026-12-19 21:00:00 +0100)\n"
    )
    transcript = tmp_path / "t.jsonl"
    entries = [
        user("Show the session file", "2026-12-19T19:46:00Z", origin={"kind": "human"}),
        tool_call("head ai-usage/sessions/x.md", "2026-12-19T19:46:05Z"),
        tool_output(quoted, "2026-12-19T19:46:06Z"),
        assistant("Here it is.", "2026-12-19T19:46:10Z"),
        user("commit and push", "2026-12-19T19:50:00Z", origin={"kind": "human"}),
    ]
    transcript.write_text("\n".join(json.dumps(e) for e in entries) + "\n", encoding="utf-8")
    md = hook.render_session(str(transcript), "abcd1234-0000", "tester")

    # Like a plain `grep '^## Prompt'`: only the two real prompts, numbered 1, 2.
    headings = [line for line in md.splitlines() if line.startswith("## Prompt")]
    assert len(headings) == 2
    assert [int(h.split()[2]) for h in headings] == [1, 2]
    assert hook.prompt_heading_numbers(md) == [1, 2]
    assert "- Prompts: 2\n" in md
    # The quoted text is still in the file, inside a fence longer than its ``` runs.
    assert "   ## Prompt 7 (2026-12-19 21:00:00 +0100)" in md
    assert "   ````\n   <!-- ai-usage-log v4 -->" in md


# --------------------------------------------------------------------------- #
# Home folder redaction
# --------------------------------------------------------------------------- #
def encoded(path):
    """Folder name Claude Code makes from a path: every non-alphanumeric char -> '-'."""
    return "".join(c if c.isascii() and c.isalnum() else "-" for c in path)


def sample_with_home(home):
    return (
        "cd %s/projects/repo && ls\n"
        "transcript: %s/.claude/projects/%s/abc.jsonl\n"
        "folders: %s-projects-repo and %s\n"
        "end of path: %s"
    ) % (home, home, encoded(home), encoded(home), encoded(home), home)


def test_redact_removes_system_home_in_both_forms():
    home = os.path.expanduser("~").rstrip("/\\")
    out = hook.redact(sample_with_home(home))
    assert home not in out
    assert encoded(home) not in out
    assert "~/projects/repo" in out
    assert "~/.claude/projects/-home-[user]/abc.jsonl" in out or os.name == "nt"
    assert "-home-[user]-projects-repo" in out


def test_redact_removes_given_home_in_both_forms():
    home = "/home/sample.user"
    pats = hook.home_patterns(home)
    out = hook.redact(sample_with_home(home), pats)
    assert home not in out
    assert encoded(home) not in out  # "-home-sample-user"
    assert out.count("~") == 3
    assert out.count("-home-[user]") == 3


def test_redact_keeps_longer_names_and_ignores_root_home():
    pats = hook.home_patterns("/home/sample")
    assert hook.redact("/home/sample2/x -home-sample2-x", pats) == "/home/sample2/x -home-sample2-x"
    assert hook.redact("/home/sample/x", pats) == "~/x"
    assert hook.home_patterns("/") == []
    assert hook.home_patterns("") == []


# --------------------------------------------------------------------------- #
# Part before the @ of the git e-mail address
# --------------------------------------------------------------------------- #
def test_redact_email_user_part_on_its_own():
    pats = hook.email_user_patterns("sample.user@example.org")
    text = ("grep -c 'sample.user' f; grep 'sample\\.user' f; grep 'sample\\.use' f; "
            "mail sample.user@example.org; a sample.username b; xsample.user; tool.user")
    out = hook.redact(text, home_pats=[], email_user_pats=pats)
    assert out == ("grep -c '[email-user]' f; grep '[email-user]' f; grep '[email-user]' f; "
                   "mail [redacted]; a sample.username b; xsample.user; tool.user")


def test_email_user_patterns_ignore_short_or_missing():
    assert hook.email_user_patterns("abc@example.org") == []
    assert hook.email_user_patterns("") == []


def test_redact_hides_the_real_git_email_user_part():
    email = hook._git_email()
    if "@" not in email or len(email.split("@")[0]) < 4:
        pytest.skip("no git user.email with a part before the @ of 4 or more characters")
    local = email.split("@")[0]
    text = "cmd '%s' and %s and '%s' and %s." % (local, email, local.replace(".", "\\."), local[:6])
    out = hook.redact(text, home_pats=[])
    assert local not in out and local[:6] not in out and email not in out
    assert out.count("[email-user]") == 3 and out.count("[redacted]") == 1


def test_redact_email_user_parts_of_two_addresses():
    pats = [p for e in ("first.person@example.org", "fperson.second@example.net")
            for p in hook.email_user_patterns(e)]
    out = hook.redact("a 'first.person' b fperson\\.second c first.personal", home_pats=[], email_user_pats=pats)
    assert out == "a '[email-user]' b [email-user] c first.personal"


def test_redact_emails_reads_the_config_key(monkeypatch):
    values = {("user.email",): ["git.person@example.org\n"],
              ("--get-all", "ai-usage.redact-email"): ["other.person@example.org", "git.person@example.org"]}
    monkeypatch.setattr(hook, "_git_config", lambda *a: values.get(a, []))
    assert hook.redact_emails() == ["git.person@example.org", "other.person@example.org"]
