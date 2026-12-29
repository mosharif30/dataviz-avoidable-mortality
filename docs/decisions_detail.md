# Decisions: full entries

Each entry has a date, the decision, the reason, and the options that were rejected. The one-line summary of each is in [decisions.md](decisions.md).

## D1: Public GitHub repository

- **Date:** 2026-12-19
- **Decision:** The repository is public on GitHub at `mosharif30/dataviz-avoidable-mortality`.
- **Reason:** The professor must be able to open the project from a link, without being invited or needing a GitHub account with access.
- **Rejected options:**
  - Private repository with the professor added as a collaborator: depends on the professor's GitHub account and an invitation being accepted.
  - Sending a zip archive: no version history, and the course needs a link that stays current.

## D2: Commit raw and clean data

- **Date:** 2026-12-19 (proposed as conditional); finalised 2026-12-19, after the licence check in the data collection stage.
- **Decision:** `data/raw` and `data/clean` are committed to the repository. `data/raw` holds the API responses unchanged, with `data/raw/MANIFEST.csv` (request URL, download time, dataset update date, size, SHA256, licence). Both datasets are cited by DOI and access date, and `data/clean` is described as modified by this project, with a note that Eurostat is not responsible for the modified data.
- **Status:** Final.
- **Reason:**
  - The course rules require access to the raw data.
  - The licence allows it. The Eurostat copyright notice (https://ec.europa.eu/eurostat/help/copyright-notice) says: "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." When data is modified, this must be stated, and a disclaimer that Eurostat is not responsible must be included.
  - The page names a Creative Commons licence only for the website's editorial content: "The copyright for the editorial content of this website, which is owned by the EU, is licensed under the Creative Commons Attribution 4.0 International licence." So the licence recorded for the data is the Eurostat reuse notice, not CC BY 4.0.
  - The files are small (18,020 and 25,305 bytes).
- **Assumption:** The project is non-commercial, so the exceptions for commercial reuse (for example data on non-EU, non-EFTA, non-candidate countries) do not apply. In any case, the downloaded files only contain the 27 EU countries and EU27_2020.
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
- **Note (2026-12-20):** Session `2da4cc1c` was run from the home folder, not the repo root, so the hooks did not run. Its file `ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_2da4cc1c.md` was built manually from the complete transcript with the hook's own function (`save_session` in `.claude/hooks/ai_usage_log.py`). Home-folder paths were then replaced with `~`, because the hook redacts only emails and passwords. The file has 1 `## Prompt` heading, which matches the 1 real user message in the transcript.
- **Note (2026-12-20), home path in session files:** `redact()` in the hook removed only emails and passwords, so the home folder stayed in the session files, both as a path (`/home/<user>`) and in the folder names Claude Code makes (`-home-<user>`). The project rule is that the home path must not appear in them. Fix: `redact()` now reads the home folder from the system (`os.path.expanduser("~")`; the username is not written in the code) and replaces it with `~` and `-home-[user]`. A longer name such as `/home/<user>2` is left alone. `FORMAT_VERSION` went from 5 to 6, so the Stop hook regenerates every older file. Tests in `tests/test_ai_usage_log.py` check both forms. All four session files (`06c4bd98`, `6a093a24`, `2da4cc1c`, `efed358c`) were rebuilt from their own transcripts with the fixed hook. In each, the number of `## Prompt` headings equals the number of real user messages in the transcript, and the home path (both forms) and email patterns occur 0 times. Rejected option: a one-off find-and-replace on the files, as done first for `2da4cc1c`, because new sessions would leak the path again.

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

## D5: Empty values are not filled with estimates

- **Date:** 2026-12-19
- **Decision:** Empty cells in the Eurostat data stay empty in `data/clean`. They are not filled with estimates (no interpolation, no carrying values forward or back, no value computed from another unit). They are counted in the cleaning report (`exercises/04-cleaning-report.md`). Each chart or calculation uses only the country-years that have a value and says how many it used.
- **Reason:**
  - The project rule is that no number may be made up; a filled value would look like Eurostat data but is not.
  - The inspection (`src/inspect_raw.py`) shows the gaps are small and in early years only: `hlth_cd_apr` has 0 empty cells of 1,092; `hlth_sha11_hf` has 70 empty of 1,568, all in 2011–2013. From 2014 on, both datasets are complete for all 27 countries.
- **Rejected options:**
  - Linear interpolation, or carrying the nearest year's value: invents values, and the gaps are at the start of the series, so there is no earlier year to interpolate from.
  - Computing a missing PC_CHE value from PPS_HAB (for example EL 2011): needs extra data and assumptions, and would mix published and computed values.
  - Dropping every country that has any empty cell: would remove 8 countries (EL, HR, IT, LV, MT, PL, SI, SK) from all years, although they are complete from 2014 on.

## D6: The constant series TOT_HF/PC_CHE is marked, not dropped

- **Date:** 2026-12-20
- **Decision:** In `hlth_sha11_hf`, the rows of TOT_HF/PC_CHE stay in `data/clean` and get `constant_series` = True. Analyses leave them out. This replaces the plan in Section 1 of `exercises/04-cleaning-report.md`, which said to drop the series.
- **Reason:**
  - The cleaning rules for Exercise 4 say that the final file has one row per raw cell, minus the identical duplicates that were deleted, and `tests/test_clean.py` checks this. Dropping 392 rows would break that check and the link between each raw cell and one clean row.
  - The same rule is already used for EU27_2020 (marked in `is_aggregate`, not deleted).
  - `src/clean.py` checked that the 374 values of the series are all 100.0 before marking it.
- **Rejected options:**
  - Dropping the 392 rows (the original plan): loses the one-to-one match with the raw file.
  - Moving the series to a separate file: two files to keep in step, for a series that has no information.

## D7: COVID-19 period is 2020–2022

- **Date:** 2026-12-20
- **Decision:** `src/clean.py` adds a `period` column to both datasets: `pre_covid` for 2011–2019, `covid` for 2020–2022, `post_covid` for 2023 and later. It replaces the assumption in Section 1 of the cleaning report that the COVID years are 2020–2021.
- **Reason:** The cleaning rules for Exercise 4 set these three periods. A column makes every comparison over the periods use the same years.
- **Rejected options:**
  - COVID years 2020–2021 (the earlier assumption): replaced by the rule above.
  - No column, years chosen in each chart: different charts could use different years.

## D8: Analysis table: 27 countries, 2014–2023, EU27_2020 in a separate file

- **Date:** 2026-12-20
- **Decision:** `src/analysis.py` merges the two clean datasets into one country-year table (`data/analysis/merged_country_year.csv`) with key `geo` + `year`, the 27 countries and the years 2014–2023. EU27_2020 goes to a separate file (`data/analysis/eu27_2020_year.csv`) for comparison. Q1–Q3 use 2023. Q4 reads the EU27_2020 series for 2011–2023 from the clean mortality file, because the merged table starts in 2014. In the Q2 ranking, rank 1 is the highest rate. The outputs in `data/analysis` are committed, under the same licence as in D2, because the charts are drawn from them.
- **Reason:** The years and countries were set by the student's analysis prompt. From 2014 every country has a value in every expenditure series (cleaning report), and the mortality data ends in 2023. With the aggregate in its own file, it cannot enter a correlation between countries by mistake.
- **Rejected options:**
  - 2011–2023 in the merged table: 2011–2013 have empty expenditure cells.
  - EU27_2020 as rows of the merged table: it would have to be filtered out of every country-level calculation.

## D9: Spearman's rho computed with pandas, without scipy

- **Date:** 2026-12-20
- **Decision:** Spearman's rho is computed as the Pearson correlation of the average ranks (`Series.rank()` then `.corr()`), only on pairs where both values exist, and reported with n. No p-values are reported.
- **Reason:** scipy is not installed (checked in the project's virtual environment), and this is the usual definition of Spearman's rho, including ties. `tests/test_analysis.py` checks it on small cases with known answers (1, −1 and 0.5). The prompt asked for rho and n only.
- **Rejected options:**
  - Adding scipy to `requirements.txt`: a large dependency for one function.
  - Reporting p-values: not asked for. With n = 27, they would add a claim of significance to a descriptive result.

## D10: Test charts: sketches first, then the written description; final versions

- **Date:** 2026-12-20 (updated 2026-12-20 with the final choices, and 2026-12-28: chart 4 in Datawrapper)
- **Decision:** `src/charts.py` draws the four charts in matplotlib and Altair, following the paper sketches (`exercises/07-sketches/`). Where a sketch and the written description differ:
  - Every bar has its value and every point its country code, as in the description. The countries the sketch labels (RO and LU in chart 1, RO in charts 2–3) are in bold. Student's choice.
  - The chart 1 title uses the ratio from `data/analysis`, 3.86, as "3.9 times"; the sketch says "4×". Student's choice.
  - The chart 3 title says "is associated with" instead of the sketch's "More spending, fewer deaths", because CLAUDE.md forbids causal claims.
  - Chart 4 shows only 2011, 2019 and 2023 on the x axis, as in the sketch.

  Scatter labels are placed by a small greedy algorithm. Each label tries 8 positions next to its point and must not overlap another label or come within 12 px of another point; its own point must be clearly the nearest. If no position is free, it moves further out with a leader line. Leader lines stop before the label and may not cross each other. For matplotlib the labels are placed again in its own plot size, and the script checks the drawn labels: one label per country, no overlaps, at least 1.5 pt from every point. Charts are sized for 16 cm, with text of at least 10 pt.

  **Update: fixes and final versions (student's choice).** Fixes in both libraries:
  - Charts 2 and 3 show rho only in the title; the subtitle is "n = 27 · 27 EU countries, 2023".
  - Charts 1–3 have the note "Country codes: Eurostat (EL = Greece)."
  - In chart 1, a white box behind each bar value puts the EU-27 line behind the numbers.
  - The matplotlib scatter labels have no white outline. With the outline, some labels (LT, FI, IE) looked bolder.

  The final versions are copied to `report/figures/final/`:
  - `chart1.png`: matplotlib. Its axis ticks are sparser and more readable.
  - `chart2.png`: Altair. The country labels do not overlap.
  - `chart3.png`: Altair. The labels do not overlap and no label is drawn twice.
  - `chart4.png`: matplotlib, the axis80 version (`chart4_matplotlib_axis80.png`: y axis from 80 to 110, with the note "Y-axis starts at 80."). Chosen by the student after seeing both versions. The EU values stay between 86.8 and 103.4, so with the axis from 80 the change that Q4 asks about is visible. On a line chart the slope carries the message, and the note under the chart says the y axis starts at 80.

  **Update 2026-12-28:** `chart4.png` is now the Datawrapper version (decision D19). The y axis from 80 stays; the matplotlib version is no longer the final one.

  The versions not chosen stay in `report/figures/tests/`.
- **Reason:** The student's sketches take precedence. Where a sketch leaves out labels to save space by hand, the description keeps the charts readable without colour alone. Hand-set label offsets broke in the first test run (overlaps, labels next to the wrong point), and automatic placement gives the same positions in both libraries.
- **Rejected options:**
  - Labels only where the sketch has them: the student chose labels on every bar and point.
  - "4×" in the title: 3.86 rounds to 3.9; the student chose 3.9.
  - Hand-set label offsets per country: they had to be redone after each change and still overlapped.
  - A label-repelling package (adjustText): a new dependency that works only for matplotlib, not Altair.
  - Chart 1 in Altair: dropped, because the matplotlib axis ticks are sparser and more readable.
  - Charts 2 and 3 in matplotlib: dropped, because in the first test run labels overlapped (for example FI and DK) and some looked as if drawn twice. These problems were fixed afterwards and the fixed versions pass the label check, but the choice stays with Altair.
  - Chart 4 in Altair: dropped; chart 4 was drawn with matplotlib (since 2026-12-28 with Datawrapper, D19).
  - Chart 4 with the y axis from 0: dropped. With values between 86.8 and 103.4, the change asked about in Q4 is hard to see on an axis from 0.
  - Rho in both the title and the subtitle of charts 2 and 3: it was shown twice.

## D11: Accessibility check of the final charts (Exercise 11)

- **Date:** 2026-12-20
- **Decision:** The four final charts are checked with code:
  - `src/contrast.py`: WCAG contrast of every text and graphic colour pair. Thresholds: 4.5:1 for text, 3:1 for graphical parts.
  - `src/colourblind.py`: colorspacious 1.1.2 simulations of deuteranopia, protanopia and tritanopia; the hue of each colour; and data checks that colour is never the only cue.
  - `src/alt_texts.py`: alternative texts with numbers read from `data/analysis`.

  One failing pair was fixed. The orange triangles of chart 2 (2.25:1 on white) now have a dark grey outline (`TRIANGLE_EDGE` = #595959, 7.00:1 on white, 3.11:1 against the orange), in both libraries.

  Five failing pairs were kept on purpose; the reason for each is in `src/contrast.py`:
  - The grey bars of chart 1 (1.92:1 on white): the value is written next to every bar.
  - The RO and LU bars against the grey bars (2.01:1 and 2.70:1): these bars are also bold and named in the note.
  - The orange triangle next to a blue circle (2.30:1): the shape and the note tell them apart.
  - The COVID-19 band of chart 4 (1.23:1 on white): it is named by text on the band and in the note.
- **Reason:** Each kept pair has a second cue that is not colour. A darker grey would break other pairs. The lightest grey with 3:1 on white, #949494, would leave only 1.27:1 and 1.71:1 between it and the RO and LU bars. As the band colour, it would leave 1.71:1 for the EU line and 2.31:1 for the "COVID-19 years" text. The outline keeps the Okabe-Ito orange, so the colours stay the same across charts.
- **Rejected options:**
  - A darker grey for the bars or the band: numbers above.
  - Vermillion instead of orange for the triangles: 3.87:1 on white, but only 1.34:1 against the blue circles, and vermillion already means "highest" in chart 1.
  - Checking contrast by eye only: the student adds a manual check with a contrast checker in the report.
- **Update 2026-12-29 (state of the final charts):** the entry above describes the first check, of 2026-12-20. Since chart 4 was made in Datawrapper (D19), 48 pairs are checked: three failing pairs were fixed (one in chart 2; the y axis numbers and the source line of chart 4) and seven are kept (three in chart 1, two in chart 2, two in chart 4: the COVID-19 band, now 1.11:1, and the gridlines, 1.43:1). Details: `exercises/11-accessibility-report.md`.

## D12: Licence of this work: CC BY 4.0

- **Date:** 2026-12-20
- **Decision:** The project work (the PDF, the charts and the text) is licensed under Creative Commons Attribution 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/. Student's choice, stated on the cover and in section 9 of the report (`docs/report_content.md`).
- **Reason:** Both datasets are under the Eurostat copyright notice. It authorises reuse "provided the source is acknowledged", and asks that modified data be stated as modified, with a disclaimer that Eurostat is not responsible (D2). CC BY 4.0 also requires attribution. The acknowledgement is kept in three places: the source line under every chart names Eurostat and the dataset codes, section 3 cites both datasets by DOI and access date, and the README carries the modified-data statement. No source needed a written permission.
- **Rejected options:** I did not consider any other licence.

## D13: Slides and draft PDF built by a script from the course template

- **Date:** 2026-12-20
- **Decision:** `src/build_report.py` builds the slides (`report/project_work_draft.pptx`) and the draft PDF (`report/project_work_draft.pdf`) from the course template and `docs/report_content.md`, with python-pptx and LibreOffice (tagged PDF). The instruction slides, the pink boxes and Appendix B are removed. Each section's text fills the full width of the slide, in the template's box style, and continues on more slides of the same section when needed, never under 12 pt. Open places stay, after a red "DRAFT:" label. The public copy has no Student ID and no e-mail; the upload copy is made with `--private` from environment variables into `report/private/`, which git ignores. Inter is not installed on this computer, so DejaVu Sans (the charts' font) is used until it is.
- **Reason:** One source for the text (`docs/report_content.md`), so the PDF can be rebuilt after each change; the template's checklist can then be checked with code (`src/check_report.py`). The template is the course's file, so it is read from `~/Downloads` and not copied into the repository. The Student ID and e-mail stay out of the public repository.
- **Rejected options:** filling the template by hand (the text and the PDF would drift apart); copying the template into the repository (it is the course's file); one slide per section with a smaller font (under 12 pt).
- **Note, 2026-12-20:** Inter is now installed (Ubuntu package fonts-inter), so the builder uses it; `src/build_report.py` prints which font it used.

## D14: The hook hides the part before the @ of my e-mail addresses; git history not rewritten

- **Date:** 2026-12-20
- **Decision:** The part before the @ of my e-mail address appeared once in an older public session log (`ai-usage/sessions/.../2026-12-20_efed358c.md`); the hook now redacts it. `redact()` in `.claude/hooks/ai_usage_log.py` replaces that part, wherever it stands on its own (also with a backslash before a dot, and its shortened forms of at least 6 characters), with `[email-user]`. The addresses are read at run time, never written in the code: the git `user.email`, and every value of the git config key `ai-usage.redact-email`. The address that leaked is my Claude account's address, which is not my git `user.email`, so I add it myself with `git config --global --add ai-usage.redact-email ADDRESS` (outside the repository). Full addresses were already replaced with `[redacted]`. All session files are rebuilt from their own transcripts by `src/rebuild_session_logs.py`, which prints for each file the number of full addresses, of parts before the @ (on their own and anywhere) and of home paths, all zero, and the prompt count against the transcript (`logs/rebuild_session_logs_output.txt`). Git history was not rewritten, because only that part was exposed and my name is already public in the commits.
- **Reason:** The session logs are public; an e-mail address, or the part before its @, is personal data that the logs do not need. A key in the git config keeps the address out of the repository while the hook can still find it.
- **Rejected options:** rewriting the git history and force-pushing (the user's instruction: not done); writing the address in the hook's code or in a file of the repository (it would publish it again); redacting every 6-character piece of the address anywhere (it would also hide the GitHub user name, which is public and needed for the links). Note (checked with git log): the git `user.email` is also stored in the author field of every commit, as in any git repository.
- **Update 2026-12-29:** I accept that the addresses stay visible in the git history and in the commits (D23).

## D15: Landscape final charts, at least 60% of the slide width

- **Date:** 2026-12-20
- **Decision:** The final charts in `report/figures/final/` (and the Exercise 11 checks) are landscape versions, 8.3 × 4.75 in with text at least 10 pt, made by `src/charts.py` next to the earlier versions: chart 1 matplotlib, now as 27 columns with the value above each column; charts 2 and 3 Altair with the notes to the right of the plot; chart 4 matplotlib with the y axis from 80. Same data, colours, labels and notes. On each chart slide the image is 8.3 in wide (62% of the 13.33-in slide), with the Data line and as much of the text as fits next to it; the rest goes on a "continued" slide of the same chart. `src/check_report.py` checks the 60% on the PDF.
- **Reason:** The earlier charts were portrait or square; at the slide's height they could only be about 40% of the width, and the country labels and values were small at 100% zoom. The chart pages were rendered at 96 dpi and the labels and numbers can be read without zooming.
- **Rejected options:** keeping the earlier charts and only scaling them (they would not fit the slide's height); landscape versions only on the slides (two different final charts); chart 1 as horizontal bars in landscape (27 bars in 4.75 in would make the labels too small).
- **Update 2026-12-29:** the Data line (source, licence, tool) is now under each chart, as the template asks, and the whole text of a chart is next to it, on one slide; there are no "continued" chart slides any more. `src/build_report.py` also chooses, for each section, the text size (12 to 13 pt) and spacing that give the fewest slides, so that no slide is almost empty: 21 slides instead of 29. No text or number was removed for this.

## D16: A short Appendix A in the PDF

- **Date:** 2026-12-20
- **Decision:** `ai-usage/AI_LOG.md` has a second, short table with the same rows ("Short version for the PDF"): in "Prompt and iterations" only the count and a few words, in the link column one short link (a session file, or the folder when a row spans several sessions). `src/fill_report_content.py` copies the short table into `docs/report_content.md` and checks that it has the same rows and prompt counts as the full table; below it, one line links to the full `ai-usage/AI_LOG.md`. `src/build_report.py` uses the largest table text size from 12 to 10 pt with which the appendix fits one slide (10 pt now). `src/check_report.py` checks at most two pages.
- **Reason:** The template asks for "about one page, up to about eight rows"; the full table took 7 slides.
- **Rejected options:** shortening the full table in `AI_LOG.md` (the full text is the record of how AI was used); text under 10 pt.

## D17: A separate script for the merge log of Exercise 6

- **Date:** 2026-12-28
- **Decision:** `src/merge_log.py` makes the merge log of Exercise 6 (optional). It reads `data/clean`, does a full outer merge with all the years of both files (2011–2024) on copies in memory, applies the correction rule for the keys, counts again, and compares its 2014–2023 part with `data/analysis/merged_country_year.csv`. It writes only `logs/merge_log_output.txt`. The merge is written again, without the functions of `src/analysis.py`. The merge of the analysis does not change (D8).
- **Reason:** The full merge shows the rows without a match (28, all in 2024), which the analysis merge cannot show because it uses only 2014–2023. A second implementation makes the comparison a check: the two tables are identical (270 rows, 0 of 2,970 cells differ).
- **Rejected options:** adding the log to `src/analysis.py` (it would mix the exercise with the numbers of Q1–Q4); calling the merge function of `src/analysis.py` (the comparison would check the code against itself); saving the full merge as a new data file (no question uses 2024).

## D18: Commands such as /login are not counted as prompts

- **Date:** 2026-12-28
- **Decision:** `.claude/hooks/ai_usage_log.py` no longer numbers a command that Claude Code runs itself, or its output, as a prompt. Such a command is recognised by its output, which is the next entry of the transcript; `/clear`, `/login` and `/logout` are also recognised by name. Both stay in the session file, under the headings "Command /login, not a prompt" and "Command output, not a prompt". A skill command such as `/code-review` still counts. The session files are rebuilt, and tests cover the cases.
- **Reason:** `/login` and its output were numbered as prompts 1 and 2 of session `bcd639b5`, although neither is a request to the AI, so the log did not agree with the prompt count in `ai-usage/AI_LOG.md`.
- **Rejected options:** leaving every slash command out of the count (a skill command asks the AI for work, so its use must be declared); only a list of command names (a command missing from the list would be counted); removing the commands from the log (the log should stay complete).

## D19: Final chart 4 is made in Datawrapper

- **Date:** 2026-12-28
- **Decision:** The student rebuilt chart 4 by hand in Datawrapper from `report/figures/data/chart4_data.csv` (public chart: https://datawrapper.dwcdn.net/mp6Kh/). The final charts now use two tools: Python libraries (matplotlib for chart 1, Altair for charts 2 and 3), which count as one tool, and Datawrapper (chart 4). The exported image, the link and two screenshots of Datawrapper's colour-blind check are in `report/figures/datawrapper/`. `src/charts.py` copies the final versions itself (before, they were copied with `cp` commands in the README): charts 1–3 from `report/figures/tests/`, chart 4 from the Datawrapper image. `src/check_report.py` counts all Python libraries as one tool and asks for at least one final chart made with another tool. The matplotlib and Altair versions of chart 4 stay in `report/figures/tests/`.
- **Reason:** The course rules (section 3) ask for two visualization tools, and the course FAQ counts Python libraries used together as one tool, so matplotlib and Altair were not enough.
- **Checked on the image:** the title, the four values, the y axis (80 to 110), the band label, the COVID-19 note and the source and tool line agree with `data/analysis`, and the public chart holds the same 13 values as the CSV. Differences from the matplotlib version, none of them in the numbers: the band runs from the 2020 tick to the 2022 tick (before: half a year wider on each side), every year is on the x axis, the label "93.3" has no "(2021)", and there are no dots on the labelled years. In the first export two text pairs were below 4.5:1, the y axis numbers (2.55:1) and the source line (3.54:1). The student exported the chart again on the same day with the layout "Datawrapper (high contrast)" and width 640 px: they are now 6.90:1 and 7.57:1. That image (1320 × 1000 px) was too tall for the slide (47.8% of its width), so the final export is 630 × 350 (1300 × 740 px): 62% of the slide width, smallest text 10.3 pt, within D15.
- **Rejected options:** keeping chart 4 in matplotlib (Python libraries only, one tool). The other tool I considered was LibreOffice Calc. I chose Datawrapper because it is more modern and works in the browser, and one of my friends had used it before and was satisfied with it.

## D20: Reading a few rows of the data is a Restricted use of AI

- **Date:** 2026-12-28
- **Decision:** Reading the structure and at most 5 rows of the data counts as the Restricted use "Giving a dataset, or part of it, to an external AI service" of the Learning Agreement (Version 1, December 2026). It is declared in Exercise 1 and in Appendix A, with the reason for choosing AI.
- **Reason:** Claude Code is an external AI service, and the rows it reads are part of the dataset. The licence allows reuse if the source is acknowledged (`docs/feasibility.md`), and the data are public country statistics without personal data.
- **Checked in the session logs** (`src/check_rows_shown.py`, output in `logs/check_rows_shown_output.txt`; the logs shorten long outputs, so the full run logs in `logs/` were read too):
  - Before 2026-12-28, no output was found that shows more than 5 rows of one file of `data/raw` or `data/clean`. Different rows were shown at different times, so the total is more than 5, and `src/inspect_raw.py` also printed the minimum and maximum of each series.
  - Exception, 2026-12-28 (session `862ac692`, prompt 4): Claude Code printed the first 300 characters of the two raw JSON files, with 10 values of `hlth_cd_apr` and 11 of `hlth_sha11_hf`, more than the 5 rows allowed by `CLAUDE.md`.
  - Exception, 2026-12-29 (session `eec2bebc`, prompt 1): Claude Code opened the two screenshots of my independent checks in LibreOffice Calc (`docs/independent_checks/check1_max_min_2023.png` and `check2_q1_spearman.png`). They show the 2023 values of most countries (the treatable mortality rate and the HF3 share of expenditure), also more than 5 rows. The data are public country statistics and contain no personal data. This case was found when the images were opened, not by `src/check_rows_shown.py`.
  - Exception, 2026-12-29 (session `eec2bebc`, prompt 2): while it looked for such cases in the logs, Claude Code printed 7 rows of `hlth_sha11_hf` in one output.
  - Exception, 2026-12-29 (session `8f61d5cd`, prompt 1): during the review of the repository, Claude Code opened the same two Calc screenshots again (the 2023 values of most countries). It also computed the numbers of the report again from `data/clean` and `data/analysis`; that output shows counts and results, and the 2023 values of 12 countries. The data are the same public country statistics, without personal data.
  - Tables computed from the data were shown in full: for example the 2023 ranking of the 27 countries and the EU-27 series 2011–2023 (13 rows). They come from `data/analysis` and `report/figures/data`, and are declared in the Find, Clean and Analyze rows of the AI log.
- **Rejected options:** I considered synthetic data, but I rejected it, because the Learning Agreement also allows giving a few rows of the data, on the condition that the data licence has been checked beforehand, and this had been done.

## D21: Exercise 5 compares the two Eurostat metadata pages

- **Date:** 2026-12-28
- **Decision:** The two sets of quality criteria are Eurostat's reference metadata pages for causes of death (`hlth_cdeath`, which covers `hlth_cd_apr`) and for health care expenditure (`hlth_sha11`, which covers `hlth_sha11_hf`). `src/build_exercise_pdf.py` builds the PDF from the Markdown file with pandoc and headless Chrome.
- **Reason:** Each page is about one of the two datasets of this project, and both use the same main criteria, so they can be compared line by line. pandoc and Chrome were already installed, and Chrome repeats the table header on a new page and keeps the links.
- **Rejected options:** the OECD and Eurostat document on the list of causes of death (the task offered it as an alternative to the expenditure page; it was not used, so that both datasets are covered); LibreOffice (suggested in the task; not tested).

## D22: Title of the report

- **Date:** 2026-12-29 (changed on the same day)
- **Decision:** The title is "Deaths that timely treatment could have avoided in the EU, 2011–2023". It is on the cover and in the licence sentence of section 9 (`docs/report_content.md`). `src/build_report.py` now reads the chosen title and no longer prints the list of suggestions on the cover.
- **Reason:** The student chose the title. The first title said "could have prevented"; in Eurostat's data "preventable" is a different category from "treatable", and this report is about treatable deaths.
- **Rejected options:** the first title, "Deaths that medicine could have prevented in the EU, 2011–2023"; the three suggestions made by Claude Code: "Higher out-of-pocket payments, higher treatable mortality: 27 EU countries, 2023"; "Treatable mortality in the EU is higher where households pay more out of pocket, and lower where health spending per person is higher"; "Romania's treatable mortality rate is 3.9 times Luxembourg's: health spending and treatable mortality in 27 EU countries".

## D23: File names and e-mail addresses stay visible; no folder outside the repository is listed

- **Date:** 2026-12-29
- **Decision:** I accept that the names of 20 files of my `~/Downloads` folder (in the session logs of 2026-12-28 and 2026-12-29) and my e-mail addresses (in the git history and in the author field of the commits) are visible in the public repository. The git history is not rewritten, and nothing is deleted from the session logs. From now on, `CLAUDE.md` forbids listing folders outside the repository: only the file that is needed may be read, by its exact name.
- **Reason:** The student's choice: it is fine that these names and addresses are visible. The session logs stay complete, because the declaration of AI use relies on them.
- **Rejected options:** hiding the file names in the logs; rewriting the git history and force-pushing.

## D24: One-decimal values are rounded half up

- **Date:** 2026-12-29
- **Decision:** The labels of the charts and the alternative texts round to one decimal with one rule, `one_decimal()` in `src/rounding.py`: a half goes up. Latvia's rate of 2023, 189.45, is now 189.5 in chart 1 and in the long description of chart 2 (before: 189.4). No other label of the final charts changed. `tests/test_rounding.py` checks the rule and the labels of chart 1.
- **Reason:** Python's `%.1f` rounds the binary value of a number, so 189.45 became 189.4 while 61.85 (Italy) became 61.9.
- **Rejected options:** two decimals on the charts (longer labels on 27 columns); keeping the difference and explaining it in a note.
