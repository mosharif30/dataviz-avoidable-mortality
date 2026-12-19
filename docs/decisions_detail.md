# Decisions: full entries

Each entry has a date, the decision, the reason, and the options that were rejected. The one-line summary of each is in [decisions.md](decisions.md).

## D1: Public GitHub repository

- **Date:** 2026-12-19
- **Decision:** The repository is public on GitHub at `mosharif30/dataviz-avoidable-mortality`.
- **Reason:** The professor must be able to open the project from a link, without being invited or needing a GitHub account with access.
- **Rejected options:**
  - Private repository with the professor added as a collaborator: depends on the professor's GitHub account and an invitation being accepted.
  - Sending a zip archive: no version history, and the course needs a link that stays current.

## D2: Commit raw and clean data (conditional)

- **Date:** 2026-12-19
- **Decision:** `data/raw` and `data/clean` are committed to the repository.
- **Status:** Conditional. It becomes final only after the Eurostat data license has been confirmed in the feasibility stage and recorded in `decisions.md`. Until then, data files are not committed.
- **Reason:** The course rules require access to the raw data.
- **Rejected options:**
  - Keeping data out of the repo and giving only a download script: the raw data would not be directly accessible, and Eurostat may revise the datasets, so a later download might not match the analysis.
  - Hosting the data elsewhere (cloud drive, release asset): a second place to maintain, and links can break.

## D3: Automatic conversation logging with Claude Code hooks

- **Date:** 2026-12-19
- **Decision:** Conversations with Claude Code are logged automatically to `ai-usage/sessions/` by hooks (`UserPromptSubmit` and `Stop`) configured in `.claude/settings.json`, which run `.claude/hooks/ai_usage_log.py`.
- **Reason:** AI use must be documented. Automatic logging does not depend on remembering to save conversations. The hooks were copied from the Air Milan repo, where they were already in use, and were tested in this repo: the previous session (`2026-12-19_06c4bd98.md`) and the current session were both written to `ai-usage/sessions/`.
- **Rejected options:**
  - Saving or exporting conversations by hand: easy to forget, and the logs would be inconsistent.
  - Writing a new logging script from scratch: the existing hooks already work, so a new script would add work and risk.

## D4: Quoting tool outputs safely in the session logs

- **Date:** 2026-12-19
- **Decision:** In the session logs, every tool input and tool output is put in a fenced code block. The fence is one backtick longer than the longest run of backticks inside the text, and at least three backticks. The fence and every quoted line are also indented by 3 spaces. Format version 5 of `.claude/hooks/ai_usage_log.py`.
- **Reason:** A tool output can contain ``` and lines that look like headings, for example when a session file is printed. Such a line, like a quoted `## Prompt 1 (...)`, must not be read as a real prompt. With the longer fence, Markdown readers see the quoted text as code. The 3-space indent is the most CommonMark allows before a fence, and CommonMark removes it when rendering. So GitHub shows the same text, but no quoted line starts at column 0, and a plain `grep '^## Prompt'` counts only real prompts.
- **Checked by running code:**
  - A new test (`tests/test_ai_usage_log.py::test_quoted_prompt_headings_are_not_read_as_prompts`) fails with the old hook and passes with the new one.
  - A CommonMark parser (markdown-it-py) found the same headings and the same 124 code blocks in both session files with the old and the new hook.
  - After the rebuild, `grep -c '^## Prompt'` equals the number of human messages in each transcript (1 and 5).
- **Rejected options:**
  - Fence only, without the indent: this was already in the hook (format version 4), and Markdown readers did not count quoted headings. But a line-based grep still counted them (8 lines instead of 5 in session `6a093a24`).
  - Indented code blocks (4 spaces, no fence): also grep-safe, but they lose the language tag and do not follow the fence rule.
  - Escaping or prefixing heading-like lines inside quoted text: this changes what the reader sees, so the log would no longer show the exact tool output.
  - Fixing only the counting script: the files themselves would stay easy to misread.
