# CLAUDE.md

Individual project for the Data Visualization course: preventable and treatable (avoidable) mortality in European Union countries.
Main Eurostat datasets: `hlth_cd_apr` and `hlth_sha11_hf`.

## Rules

- No data or numbers may be fabricated. Every number must come from actually running code, and the output of the run must be shown.
- `data/raw` must never be changed manually; only scripts write to it.
- Every script must first be tested on a small range. Ask the user before any long download.
- From data files, only read the structure and at most 5 rows.
- `.env` must not be read or committed. Passwords and keys must not be committed. `data/raw` and `data/clean` may only be committed once the data license has been confirmed in `docs/decisions.md`.
- The data source's API rules and the data license must be respected.
- Code, comments, commit messages, and answers must be in English.
- Any assumption that has not been checked by running code must be explicitly labeled "Assumption".
- Causal claims are forbidden. When two variables change together, write that they are "associated", not that one causes the other.
- Every commit must also include the files in `ai-usage/sessions`.
- Every new decision gets a full entry in `docs/decisions_detail.md` (date, decision, reason, rejected options) and one line in `docs/decisions.md`. `docs/decisions.md` should stay about one page.
- Claude Code must always be run from the repo root.
- Folders outside the repo (such as `~/Downloads`) must not be listed. Only the file that is needed may be read, by its exact name.
- Files in the `.claude` folder must not be changed without asking the user.
