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
