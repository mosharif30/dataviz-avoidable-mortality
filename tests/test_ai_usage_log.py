"""Tests for the AI-usage logging hook (.claude/hooks/ai_usage_log.py): prompt numbering."""

import importlib.util
import json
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
