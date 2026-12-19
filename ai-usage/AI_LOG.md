# A · Generative AI Usage (draft)

> **Rules for this appendix**
> - About one page, at most about 8 rows.
> - One row for each use of AI that had an effect on the work.
> - Uses of the same kind, with the same tool and the same purpose, go in one row.
> - For a Restricted use, the reason column says why I chose AI for that task.
> - The full conversations are in [`ai-usage/sessions`](sessions/).

| # | Phase and date | Tool, model and purpose | Prompt and iterations | Verification, outcome and reason | Link to the full conversation |
|---|----------------|-------------------------|-----------------------|----------------------------------|-------------------------------|
| 1 | All phases, from 2026-12-19 | Claude Opus 5.5 on claude.ai. Purpose: translating my Persian prompts for Claude Code into English. | One translation for each Claude Code prompt. | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT | https://claude.ai/share/90d092cf-9ef3-4153-8e14-8f423f325d19 |
| 2 | Setup of the repository, 2026-12-19 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: setting up the repository and its documentation. | Prompts asked to create and push the repo, copy and adapt the logging hooks and their tests, write CLAUDE.md and decisions D1–D4, build the folder skeleton, virtual environment and requirements.txt, draft this AI log, and fix how the hook quotes tool outputs. 5 prompts (1 in session `06c4bd98`; prompts 1, 2, 4 and 5 in session `6a093a24`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_06c4bd98.md`](sessions/Mohammadreza_Sharifkhani/2026-12-19_06c4bd98.md), [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md`](sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md) (prompts 1, 2, 4, 5) |
| 3 | Find, 2026-12-19 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: feasibility check and download of the two Eurostat datasets (`src/feasibility_check.py`, `docs/feasibility.md`, `src/download_eurostat.py`, `data/raw/MANIFEST.csv`). | Prompts asked for small Eurostat API requests to check codes, units, years and the licence; then for the API limits, a download script with a test mode, a manifest with SHA256 and its test, and counts of countries, years, empty values and flags. 2 prompts (prompts 3 and 7 in session `6a093a24`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT · Reason: Restricted use, because the AI saw at most 5 rows of the data. Reason for choosing AI: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md`](sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md) (prompts 3 and 7) |
