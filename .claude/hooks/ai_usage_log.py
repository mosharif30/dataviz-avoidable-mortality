#!/usr/bin/env python3
"""Record every Claude Code session of this project in ai-usage/sessions/.

The course requires every use of AI to be declared, with the full conversation
available from the repo. The hooks in .claude/settings.json call this script:

    ai_usage_log.py prompt   (UserPromptSubmit) append the prompt, with its
                             timestamp, to the session file right away.
    ai_usage_log.py stop     (Stop) rewrite the session file from the Claude Code
                             transcript, then save every other session of this
                             project that is missing or out of date.

Output file: ai-usage/sessions/<git user.name>/<date>_<first 8 chars of session id>.md

Standard library only (Python 3.7+), works on Windows, macOS and Linux.
It must never block work: it prints nothing on stdout, catches every error and
always exits with code 0. Errors are appended to a log file in the system
temp directory (see ERROR_LOG).
"""

import datetime
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import traceback

FORMAT_VERSION = 8  # bump to force every session file to be regenerated
MAX_TOOL_INPUT_CHARS = 3000
MAX_TOOL_OUTPUT_CHARS = 3000
ERROR_LOG = os.path.join(tempfile.gettempdir(), "claude-ai-usage-hook.log")
MARKER_RE = re.compile(r"<!-- ai-usage-log v(\d+) transcript-bytes=(\d+) -->")

# Project root = two levels above this file (.claude/hooks/ai_usage_log.py).
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# --------------------------------------------------------------------------- #
# Redaction
# --------------------------------------------------------------------------- #
REDACTED = "[redacted]"
_URL_CREDENTIALS = re.compile(r"(\b[A-Za-z][A-Za-z0-9+.-]*://[^\s:/@]+):([^\s@/]+)@")
_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
_SECRET_ASSIGNMENT = re.compile(
    r"(?i)(\b[\w.-]*(?:password|passwd|pwd|passphrase|secret|token|api[_-]?key|access[_-]?key)"
    r"[\w.-]*[\"']?\s*[:=]\s*[\"']?)"
    r"(?!\[redacted\])([^\s\"',;)}\]]+)"
)
_BEARER = re.compile(r"(?i)(\bbearer\s+)(?!\[redacted\])[A-Za-z0-9._~+/=-]{8,}")
HOME_REPLACEMENT = "~"
ENCODED_HOME_REPLACEMENT = "-home-[user]"


def home_patterns(home):
    """(pattern, replacement) pairs that hide a home folder such as /home/<user>.

    Two forms are covered:
    - the path itself, e.g. /home/<user> (and C:/Users/<user> next to
      C:\\Users\\<user> on Windows), replaced with "~";
    - the folder name Claude Code makes from a path under ~/.claude/projects,
      where every character that is not a letter or digit becomes "-",
      e.g. -home-<user>, replaced with "-home-[user]".
    A match must not run on into a longer name: /home/<user>2 is left alone.
    A home folder that is empty or the file system root is ignored.
    """
    home = (home or "").rstrip("/\\")
    if len(home.strip("/\\")) < 2:
        return []
    end = r"(?![A-Za-z0-9_])"
    paths = sorted({home, home.replace("\\", "/")}, key=len, reverse=True)
    pairs = [(re.compile(re.escape(p) + end), HOME_REPLACEMENT) for p in paths]
    encoded = re.sub(r"[^A-Za-z0-9]", "-", home)
    pairs.append((re.compile(re.escape(encoded) + end), ENCODED_HOME_REPLACEMENT))
    return pairs


def _system_home():
    try:
        return os.path.expanduser("~")
    except Exception:
        return ""


_HOME_PATTERNS = home_patterns(_system_home())

EMAIL_USER_REPLACEMENT = "[email-user]"


def email_user_patterns(email):
    """Patterns that hide the part before the @ of an e-mail address when it appears on
    its own (not inside a longer word or name): as written, with its dots or other separators
    escaped with a backslash (as in a regular expression), and its first 6 or more
    characters (a search for a piece of it). The longest form is tried first.
    A part before the @ shorter than 4 characters is ignored (too common)."""
    local = (email or "").strip().split("@")[0]
    if len(local) < 4:
        return []
    def form(text):  # every non-alphanumeric character may be escaped with a backslash
        return "".join(re.escape(c) if c.isalnum() else r"\\?" + re.escape(c) for c in text)
    prefixes = [local[:n] for n in range(len(local), min(6, len(local)) - 1, -1)]
    pattern = r"(?<![A-Za-z0-9._%+\\-])(?:" + "|".join(form(x) for x in prefixes) + r")(?![A-Za-z0-9_])(?!\\?[._%+-][A-Za-z0-9])"
    return [(re.compile(pattern), EMAIL_USER_REPLACEMENT)]


def _git_config(*args):
    try:
        result = subprocess.run(
            ["git", "config"] + list(args), cwd=PROJECT_ROOT, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=5,
        )
        return result.stdout.decode("utf-8", errors="replace").splitlines()
    except Exception:
        return []


def _git_email():
    """The git e-mail address (user.email), read at run time; never written in this file."""
    lines = _git_config("user.email")
    return lines[0].strip() if lines else ""


def redact_emails():
    """The addresses whose part before the @ is hidden: the git user.email and every value
    of the git config key ai-usage.redact-email (for another address of the same person,
    added by the user with: git config --global --add ai-usage.redact-email ADDRESS)."""
    found = [_git_email()] + [x.strip() for x in _git_config("--get-all", "ai-usage.redact-email")]
    return [e for i, e in enumerate(found) if e and e not in found[:i]]


_EMAIL_USER_PATTERNS = None


def _email_user_patterns():
    global _EMAIL_USER_PATTERNS
    if _EMAIL_USER_PATTERNS is None:
        _EMAIL_USER_PATTERNS = [p for e in redact_emails() for p in email_user_patterns(e)]
    return _EMAIL_USER_PATTERNS


def redact(text, home_pats=None, email_user_pats=None):
    """Replace the home folder with ~ (or -home-[user] in Claude Code folder
    names), emails and plain-text passwords/secrets with [redacted], and the part
    before the @ of the git e-mail address (and of the addresses in the git config
    key ai-usage.redact-email) with [email-user]."""
    for pattern, replacement in (_HOME_PATTERNS if home_pats is None else home_pats):
        text = pattern.sub(lambda _m, r=replacement: r, text)
    text = _URL_CREDENTIALS.sub(r"\1:" + REDACTED + "@", text)
    text = _EMAIL.sub(REDACTED, text)
    for pattern, replacement in (_email_user_patterns() if email_user_pats is None else email_user_pats):
        text = pattern.sub(lambda _m, r=replacement: r, text)
    text = _SECRET_ASSIGNMENT.sub(r"\1" + REDACTED, text)
    text = _BEARER.sub(r"\1" + REDACTED, text)
    return text


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def log_error():
    try:
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write("--- %s argv=%s\n" % (datetime.datetime.now().isoformat(), sys.argv[1:]))
            f.write(traceback.format_exc() + "\n")
    except Exception:
        pass


def parse_timestamp(value):
    """ISO timestamp from the transcript (UTC, 'Z') -> aware local datetime, or None."""
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone()
    except ValueError:
        return None


def format_time(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S %z")


def now_local():
    return datetime.datetime.now().astimezone()


def git_user_name():
    name = ""
    try:
        result = subprocess.run(
            ["git", "config", "user.name"], cwd=PROJECT_ROOT, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=5,
        )
        name = result.stdout.decode("utf-8", errors="replace").strip()
    except Exception:
        pass
    name = name or os.environ.get("USER") or os.environ.get("USERNAME") or "unknown"
    return re.sub(r"[^\w.-]+", "_", name).strip("._") or "unknown"


def short_id(session_id):
    return re.sub(r"[^\w-]", "", session_id)[:8] or "unknown"


QUOTE_INDENT = "   "  # 3 spaces: the most CommonMark allows before a fence


def fence(text, lang=""):
    """Fenced code block for quoted text (tool inputs and outputs).

    - The fence is one backtick longer than the longest run of backticks in the
      text (and at least three), so backticks inside cannot close it early.
    - The fence and every line of the text are indented by 3 spaces. CommonMark
      removes that indentation when rendering, so the block looks the same, but
      no quoted line starts at column 0: a quoted "## Prompt 1 (...)" line cannot
      be mistaken for a real heading, even by a plain `grep '^## Prompt'`.
    """
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    marks = "`" * max(3, longest + 1)
    body = "\n".join(QUOTE_INDENT + line if line else "" for line in text.rstrip("\n").split("\n"))
    return "%s%s%s\n%s\n%s%s" % (QUOTE_INDENT, marks, lang, body, QUOTE_INDENT, marks)


_PROMPT_HEADING = re.compile(r"## Prompt (\d+) \(")
_FENCE_OPEN = re.compile(r" {0,3}(`{3,})")
_FENCE_CLOSE = re.compile(r" {0,3}(`{3,})\s*")


def prompt_heading_numbers(markdown):
    """Numbers of the real '## Prompt N (' headings, skipping fenced code blocks.

    Tool inputs and outputs are fenced, so a session file printed inside a tool
    output must not be counted as prompts of this session.
    """
    numbers = []
    open_fence = 0  # length of the backtick run that opened the current block
    for line in markdown.splitlines():
        if open_fence:
            close = _FENCE_CLOSE.fullmatch(line)
            if close and len(close.group(1)) >= open_fence:
                open_fence = 0
            continue
        opening = _FENCE_OPEN.match(line)
        if opening:
            open_fence = len(opening.group(1))
            continue
        heading = _PROMPT_HEADING.match(line)
        if heading:
            numbers.append(int(heading.group(1)))
    return numbers


def shorten(text, limit):
    if len(text) <= limit:
        return text
    head = int(limit * 0.7)
    tail = limit - head
    omitted = len(text) - head - tail
    return "%s\n\n... [%d characters omitted] ...\n\n%s" % (text[:head], omitted, text[-tail:])


def write_atomic(path, text):
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", suffix=".md", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        try:
            os.chmod(tmp, 0o644)  # mkstemp creates 0600; use normal file permissions
        except OSError:
            pass
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def sessions_dir(user):
    return os.path.join(PROJECT_ROOT, "ai-usage", "sessions", user)


def first_timestamp(transcript_path):
    try:
        with open(transcript_path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                if isinstance(entry, dict) and entry.get("type") in ("user", "assistant"):
                    dt = parse_timestamp(entry.get("timestamp"))
                    if dt:
                        return dt
    except OSError:
        pass
    return None


def session_file_path(user, session_id, transcript_path=None):
    """Reuse the existing file for this session if any, else <start date>_<id8>.md."""
    directory = sessions_dir(user)
    sid8 = short_id(session_id)
    existing = sorted(glob.glob(os.path.join(glob.escape(directory), "*_%s.md" % glob.escape(sid8))))
    if existing:
        return existing[0]
    start = (first_timestamp(transcript_path) if transcript_path else None) or now_local()
    return os.path.join(directory, "%s_%s.md" % (start.strftime("%Y-%m-%d"), sid8))


def file_header(session_id, user):
    return (
        "# AI usage log: Claude Code session `%s`\n\n"
        "- Author (git user.name): %s\n"
        "- Tool: Claude Code\n"
        "- Session ID: `%s`\n"
    ) % (short_id(session_id), user, session_id)


# --------------------------------------------------------------------------- #
# Transcript -> Markdown
# --------------------------------------------------------------------------- #
def load_entries(transcript_path):
    entries = []
    with open(transcript_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if (
                isinstance(entry, dict)
                and entry.get("type") in ("user", "assistant")
                and isinstance(entry.get("message"), dict)
                and not entry.get("isSidechain")
                and not entry.get("isMeta")
            ):
                entries.append(entry)
    return entries


def tool_result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))
                else:
                    parts.append("[%s content]" % block.get("type", "non-text"))
        return "\n".join(parts)
    return "" if content is None else str(content)


def render_tool_use(block):
    name = block.get("name", "tool")
    params = block.get("input")
    lines = ["**Tool: %s**" % name]
    if not isinstance(params, dict):
        params = {"input": params}
    for key, value in params.items():
        if not isinstance(value, str):
            value = json.dumps(value, ensure_ascii=False, indent=2)
        if "\n" in value or len(value) > 200 or "`" in value:
            lang = "bash" if (name == "Bash" and key == "command") else ""
            lines.append("- %s:\n\n%s" % (key, fence(shorten(value, MAX_TOOL_INPUT_CHARS), lang)))
        else:
            lines.append("- %s: `%s`" % (key, value))
    return "\n".join(lines)


def render_tool_result(block):
    text = tool_result_text(block.get("content")).strip()
    label = "Tool error output" if block.get("is_error") else "Tool output"
    if not text:
        return "*%s: (empty)*" % label
    return "*%s:*\n\n%s" % (label, fence(shorten(text, MAX_TOOL_OUTPUT_CHARS)))


def user_prompt_text(content):
    """Text of a real user prompt, or None when the entry only holds tool results."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        parts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))
                else:
                    parts.append("[%s attached]" % block.get("type", "content"))
        return "\n\n".join(parts)
    return None


def automatic_origin(entry, text):
    """Kind of an automatic (not human) user turn, such as a background-task
    notification, or None for a real prompt.

    In the transcript, real prompts have origin.kind == "human"; automatic turns
    have another kind (e.g. "task-notification"). The UserPromptSubmit hook gets
    only the text, so the text prefix is checked as a fallback.
    """
    origin = entry.get("origin") if isinstance(entry, dict) else None
    kind = origin.get("kind") if isinstance(origin, dict) else None
    if kind and kind != "human":
        return kind
    if text.lstrip().startswith("<task-notification>"):
        return "task-notification"
    return None


def automatic_title(kind):
    return "Automatic message: %s, not a prompt" % kind


# Claude Code commands that are not requests to Claude. In the transcript a
# command is a user entry starting with "<command-name>/clear</command-name>";
# the UserPromptSubmit hook may get the bare text "/clear". Any other command that
# Claude Code runs itself is recognised by its output, the next user entry (see
# local_command). A skill command such as /code-review has no such output: it is a
# request to Claude and is numbered as a prompt.
NOT_PROMPT_COMMANDS = {"/clear", "/login", "/logout"}
_COMMAND_OUTPUT = re.compile(r"\s*<local-command-(?:stdout|stderr)>")
_COMMAND_NAME = re.compile(r"\s*<command-name>\s*(/[^<\s]*)\s*</command-name>")


def not_prompt_command(text):
    """Name of a command that must not be numbered as a prompt (e.g. "/clear"), or None."""
    match = _COMMAND_NAME.match(text)
    name = match.group(1) if match else text.strip()
    return name if name in NOT_PROMPT_COMMANDS else None


def is_command_output(text):
    """True for the output of a command that Claude Code ran itself, such as /login."""
    return bool(_COMMAND_OUTPUT.match(text))


def local_command(text, next_entry):
    """Name of a command that Claude Code ran itself, or None. `next_entry` is the
    entry after it in the transcript: the command's output, if it had any."""
    name = not_prompt_command(text)
    match = _COMMAND_NAME.match(text)
    if name or not match or not next_entry or next_entry["type"] != "user":
        return name
    following = user_prompt_text(next_entry["message"].get("content"))
    return match.group(1) if following is not None and is_command_output(following) else None


def command_title(name):
    return "Command %s, not a prompt" % name


COMMAND_OUTPUT_TITLE = "Command output, not a prompt"


def render_session(transcript_path, session_id, user):
    """Return the Markdown for one transcript, or None if it has no user prompt."""
    size = os.path.getsize(transcript_path)  # taken first: a growing file stays "out of date"
    entries = load_entries(transcript_path)

    body = []
    models = []
    first_ts = last_ts = None
    prompt_count = 0
    current_role = None

    for index, entry in enumerate(entries):
        ts = parse_timestamp(entry.get("timestamp"))
        if ts:
            first_ts = first_ts or ts
            last_ts = ts
        when = format_time(ts) if ts else "unknown time"
        message = entry["message"]
        content = message.get("content")

        if entry["type"] == "user":
            prompt = user_prompt_text(content)
            if prompt is not None:
                auto = automatic_origin(entry, prompt)
                command = local_command(prompt, entries[index + 1] if index + 1 < len(entries) else None)
                if entry.get("isCompactSummary"):
                    title = "Context summary (automatic)"  # not a prompt: not numbered
                elif auto:
                    title = automatic_title(auto)  # not a prompt: not numbered
                elif command:
                    title = command_title(command)  # not a prompt: not numbered
                elif is_command_output(prompt):
                    title = COMMAND_OUTPUT_TITLE  # not a prompt: not numbered
                else:
                    prompt_count += 1
                    title = "Prompt %d" % prompt_count
                body.append("## %s (%s)\n\n%s" % (title, when, prompt.strip() or "*(empty)*"))
                current_role = "user"
            elif isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "tool_result":
                        body.append(render_tool_result(block))
            continue

        # assistant
        model = message.get("model")
        if model and model != "<synthetic>" and model not in models:
            models.append(model)
        blocks = content if isinstance(content, list) else [{"type": "text", "text": str(content or "")}]
        for block in blocks:
            if not isinstance(block, dict):
                continue
            kind = block.get("type")
            if kind == "text" and block.get("text", "").strip():
                rendered = block["text"].strip()
            elif kind == "tool_use":
                rendered = render_tool_use(block)
            else:
                continue  # internal reasoning ("thinking") and other blocks are not logged
            if current_role != "assistant":
                body.append("## Claude (%s)" % when)
                current_role = "assistant"
            body.append(rendered)

    if prompt_count == 0:
        return None

    header = file_header(session_id, user) + (
        "- Model(s): %s\n"
        "- Started: %s\n"
        "- Last activity: %s\n"
        "- Prompts: %d\n\n"
        "> Generated automatically by `.claude/hooks/ai_usage_log.py` from the local Claude Code\n"
        "> transcript. Claude's internal reasoning is not included, long tool inputs and outputs\n"
        "> are shortened, emails and passwords are replaced with [redacted], the part before\n"
        "> the @ of the git e-mail address with [email-user], and the home folder with ~\n"
        "> (-home-[user] in Claude Code folder names).\n"
    ) % (
        ", ".join(models) or "unknown",
        format_time(first_ts) if first_ts else "unknown",
        format_time(last_ts) if last_ts else "unknown",
        prompt_count,
    )
    marker = "<!-- ai-usage-log v%d transcript-bytes=%d -->\n" % (FORMAT_VERSION, size)
    return marker + redact(header + "\n" + "\n\n".join(body) + "\n")


def is_up_to_date(md_path, transcript_path):
    try:
        with open(md_path, encoding="utf-8", errors="replace") as f:
            head = f.read(300)
    except OSError:
        return False
    match = MARKER_RE.search(head)
    return bool(
        match
        and int(match.group(1)) == FORMAT_VERSION
        and int(match.group(2)) == os.path.getsize(transcript_path)
    )


def save_session(transcript_path, session_id, user, force):
    md_path = session_file_path(user, session_id, transcript_path)
    if not force and os.path.exists(md_path) and is_up_to_date(md_path, transcript_path):
        return
    markdown = render_session(transcript_path, session_id, user)
    if markdown is not None:
        write_atomic(md_path, markdown)


# --------------------------------------------------------------------------- #
# Hook handlers
# --------------------------------------------------------------------------- #
def handle_prompt(data, user):
    session_id = data.get("session_id")
    prompt = data.get("prompt")
    if not session_id or not isinstance(prompt, str):
        return
    md_path = session_file_path(user, session_id, data.get("transcript_path"))
    os.makedirs(os.path.dirname(md_path), exist_ok=True)
    existing = ""
    if os.path.exists(md_path):
        with open(md_path, encoding="utf-8", errors="replace") as f:
            existing = f.read()
    auto = automatic_origin(None, prompt)
    command = not_prompt_command(prompt)
    if auto:
        title = automatic_title(auto)
    elif command:
        title = command_title(command)
    else:
        title = "Prompt %d" % (len(prompt_heading_numbers(existing)) + 1)
    section = "\n## %s (%s)\n\n%s\n" % (title, format_time(now_local()), prompt.strip() or "*(empty)*")
    with open(md_path, "a", encoding="utf-8", newline="\n") as f:
        if not existing:
            f.write(redact(file_header(session_id, user)))
        f.write(redact(section))


def handle_stop(data, user):
    session_id = data.get("session_id")
    transcript_path = data.get("transcript_path")
    if not transcript_path or not os.path.isfile(transcript_path):
        return
    if session_id:
        try:
            save_session(transcript_path, session_id, user, force=True)
        except Exception:
            log_error()
    # Other sessions of this project: Claude Code keeps them next to this transcript.
    pattern = os.path.join(glob.escape(os.path.dirname(transcript_path)), "*.jsonl")
    for other in sorted(glob.glob(pattern)):
        other_id = os.path.splitext(os.path.basename(other))[0]
        if other_id == session_id:
            continue
        try:
            save_session(other, other_id, user, force=False)
        except Exception:
            log_error()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    if not raw.strip():
        return
    data = json.loads(raw)
    if not isinstance(data, dict):
        return
    user = git_user_name()
    if mode == "prompt":
        handle_prompt(data, user)
    elif mode == "stop":
        handle_stop(data, user)


if __name__ == "__main__":
    try:
        main()
    except BaseException:  # never let a failure reach Claude Code
        log_error()
    sys.exit(0)
