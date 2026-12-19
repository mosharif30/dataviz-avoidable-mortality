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
