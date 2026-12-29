# Decisions

One line per decision. Full entries (reason, rejected options) are in [decisions_detail.md](decisions_detail.md).

| ID | Date | Decision | Status |
|----|------|----------|--------|
| D1 | 2026-12-19 | The repo is public on GitHub (mosharif30/dataviz-avoidable-mortality), so the professor can open the link. | Final |
| D2 | 2026-12-19 | `data/raw` and `data/clean` are committed to the repo, because the course rules require access to the raw data; the Eurostat copyright notice allows reuse with the source acknowledged. | Final (licence confirmed 2026-12-19) |
| D3 | 2026-12-19 | Conversations are logged automatically with Claude Code hooks, copied from the Air Milan repo and tested in this repo. | Final |
| D4 | 2026-12-19 | Quoted tool inputs and outputs in the session logs (already in fences longer than any backtick run inside) are now also indented by 3 spaces, so `grep '^## Prompt'` does not count quoted headings as prompts. | Final |
| D5 | 2026-12-19 | Empty values are not filled with estimates: they stay empty, are counted in the cleaning report, and each calculation uses only cells with a value. | Final |
| D6 | 2026-12-20 | The constant series TOT_HF/PC_CHE (always 100) is kept and marked in a `constant_series` column instead of being dropped, so only identical duplicates are ever deleted. | Final |
| D7 | 2026-12-20 | A `period` column splits the years: `pre_covid` 2011–2019, `covid` 2020–2022, `post_covid` 2023 and later. | Final |
| D8 | 2026-12-20 | The analysis table merges the 27 countries for 2014–2023 on `geo` + `year`; EU27_2020 is kept in a separate file; `data/analysis` is committed. | Final |
| D9 | 2026-12-20 | Spearman's rho is computed with pandas (Pearson on average ranks), reported with n and without p-values; scipy is not added. | Final |
| D10 | 2026-12-20 | Charts follow the paper sketches (values and codes on every bar and point, title ratio 3.9, non-causal titles, labels placed automatically). Final in `report/figures/final/`: chart 1 matplotlib, charts 2–3 Altair (landscape versions since D15), chart 4 with the y axis from 80, in Datawrapper since D19 (before: matplotlib). | Final |
| D11 | 2026-12-20 | Accessibility is checked with code (WCAG contrast, colour-blind simulations, alternative texts from the data). The orange triangles get a dark outline; low-contrast pairs with a second, non-colour cue are kept on purpose (final charts, since D19: 48 pairs, 3 fixed, 7 kept). | Final |
| D12 | 2026-12-20 | The project work is licensed under CC BY 4.0; the Eurostat source acknowledgement is kept under every chart, in section 3 and in the README. | Final |
| D13 | 2026-12-20 | Slides and draft PDF built by `src/build_report.py` from the course template and `docs/report_content.md`; public copy without ID and e-mail, upload copy in ignored `report/private/`. | Final |
| D14 | 2026-12-20 | The logging hook also replaces the part before the @ of my e-mail addresses with [email-user] (git user.email, plus the addresses I add to the git config key ai-usage.redact-email); session files rebuilt; git history not rewritten. | Final |
| D15 | 2026-12-20 | The final charts are landscape versions (8.3 × 4.75 in), at least 60% of the slide width; chart 1 is a column chart; since 2026-12-29 the Data line is under the chart and the whole text next to it, on one slide. | Final |
| D16 | 2026-12-20 | Appendix A in the PDF is a short copy of the AI log table (one slide, table text 10–12 pt) with one link to the full `ai-usage/AI_LOG.md`. | Final |
| D17 | 2026-12-28 | Exercise 6: `src/merge_log.py` writes the merge again on its own, with all years (2011–2024) on copies in memory, and compares it with the analysis merge; the analysis table stays 2014–2023 (D8). | Final |
| D18 | 2026-12-28 | The logging hook does not count commands that Claude Code runs itself (such as `/login`) or their output as prompts; they stay in the log. Skill commands (such as `/code-review`) still count. | Final |
| D19 | 2026-12-28 | Final chart 4 is made in Datawrapper, so the final charts use two tools: Python libraries (matplotlib, Altair), which count as one tool, and Datawrapper. | Final |
| D20 | 2026-12-28 | Reading the structure and at most 5 rows of the data counts as the Restricted use "Giving a dataset, or part of it, to an external AI service"; it is declared in Exercise 1 and in Appendix A. | Final |
| D21 | 2026-12-28 | Exercise 5 compares Eurostat's two reference metadata pages (causes of death, health care expenditure); its PDF is built from Markdown with pandoc and Chrome (`src/build_exercise_pdf.py`). | Final |
| D22 | 2026-12-29 | The title of the report is "Deaths that timely treatment could have avoided in the EU, 2011–2023". | Final |
| D23 | 2026-12-29 | I accept that some file names of my `~/Downloads` folder and my e-mail addresses are visible in the logs and in the git history; nothing is rewritten or deleted. From now on no folder outside the repository is listed (`CLAUDE.md`). | Final |
| D24 | 2026-12-29 | Values with one decimal in charts and alternative texts are rounded half up (189.45 → 189.5), with `src/rounding.py`. | Final |
