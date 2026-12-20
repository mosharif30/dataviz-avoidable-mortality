"""Rebuild every file in ai-usage/sessions/<user>/ from its own Claude Code transcript,
with the redaction of .claude/hooks/ai_usage_log.py, then check each file.

Transcripts are looked for in ~/.claude/projects/*/ (a session started from another
folder, such as 2da4cc1c from the home folder, has its transcript there). Every session
of this project's transcript folder is rebuilt too, so a new session gets its file.

For each file the script prints, without printing any address:
  - full e-mail addresses left (any address, by the hook's own e-mail pattern);
  - for each address whose part before the @ is redacted (git user.email, then every value
    of the git config key ai-usage.redact-email): that part found on its own (the hook's
    pattern) and found anywhere, even inside a longer word;
  - home paths left (the home folder, and its form in Claude Code folder names);
  - the number of "## Prompt N" headings and the number of real prompts in the transcript,
    counted here without the hook's code: user entries that are text, not a tool result,
    not a context summary, not a meta entry, not automatic (origin.kind is missing or
    "human") and not a slash command.

Usage (from the repo root):  python src/rebuild_session_logs.py [--check-only]
Exit code 1 if any count that must be zero is not zero, or the prompt counts differ.
"""

import glob
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / ".claude" / "hooks" / "ai_usage_log.py"
PROJECTS = Path.home() / ".claude" / "projects"


def load_hook():
    spec = importlib.util.spec_from_file_location("ai_usage_log", HOOK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        return "\n".join(parts) if parts else None
    return None


def real_prompts(transcript):
    n = 0
    with open(transcript, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if not isinstance(e, dict) or e.get("type") != "user":
                continue
            if e.get("isCompactSummary") or e.get("isMeta"):
                continue
            origin = e.get("origin")
            kind = origin.get("kind") if isinstance(origin, dict) else None
            if kind not in (None, "human"):
                continue
            text = text_of((e.get("message") or {}).get("content"))
            if text is None:
                continue
            if re.match(r"\s*<(command-name|local-command-stdout|local-command-caveat)>", text):
                continue
            n += 1
    return n


def transcripts(hook, user):
    """id8 -> transcript path: this project's transcripts, and one for each session file."""
    found = {}
    project_dir = PROJECTS / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    for path in sorted(project_dir.glob("*.jsonl")):
        found[hook.short_id(path.stem)] = path
    for md in sorted(Path(hook.sessions_dir(user)).glob("*_*.md")):
        id8 = md.stem.split("_")[-1]
        if id8 not in found:
            match = sorted(glob.glob(str(PROJECTS / "*" / (id8 + "*.jsonl"))))
            found[id8] = Path(match[0]) if match else None
    return found


def main():
    check_only = "--check-only" in sys.argv
    hook = load_hook()
    user = hook.git_user_name()
    found = transcripts(hook, user)
    if not check_only:
        for id8, path in sorted(found.items()):
            if path is not None:
                hook.save_session(str(path), path.stem, user, force=True)
    addresses = hook.redact_emails()
    labels = ["git user.email"] + ["ai-usage.redact-email %d" % i for i in range(1, len(addresses))]
    home = str(Path.home())
    home_forms = [home, re.sub(r"[^A-Za-z0-9]", "-", home)]
    print("%s session files in ai-usage/sessions/%s" % ("Checked" if check_only else "Rebuilt", user))
    print("Addresses whose part before the @ is redacted: %d (%s)" % (len(addresses), ", ".join(labels)))
    head = ["file", "full e-mails"]
    for label in labels:
        head += ["%s: on its own" % label, "%s: anywhere" % label]
    head += ["home paths", "prompts in file", "prompts in transcript"]
    print(" | ".join(head))
    bad = []
    for md in sorted(Path(hook.sessions_dir(user)).glob("*_*.md")):
        text = md.read_text(encoding="utf-8")
        id8 = md.stem.split("_")[-1]
        row = [md.name, len(hook._EMAIL.findall(text))]
        for address in addresses:
            local = address.split("@")[0]
            own = sum(len(p.findall(text)) for p, _ in hook.email_user_patterns(address))
            row += [own, text.lower().count(local.lower())]
        row.append(sum(text.count(h) for h in home_forms))
        headings = hook.prompt_heading_numbers(text)
        row.append(len(headings))
        path = found.get(id8)
        row.append(real_prompts(path) if path else "no transcript")
        print(" | ".join(str(x) for x in row))
        if any(row[1:-2]) or row[-2] != row[-1] or headings != list(range(1, len(headings) + 1)):
            bad.append(md.name)
    print("All counts zero and prompt counts equal: %s" % ("yes" if not bad else "NO: " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
