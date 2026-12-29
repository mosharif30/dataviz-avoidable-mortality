# Deaths that timely treatment could have avoided in the EU, 2011–2023

Individual project for the Data Visualization course 2026/27 (University of Milano-Bicocca), by Mohammadreza Sharifkhani.
It compares treatable mortality (deaths under 75 that timely and appropriate health care could have avoided) in the 27 EU countries, and looks at how it is associated with health expenditure, using two Eurostat datasets.

**Report:** [`report/project_work_draft.pdf`](report/project_work_draft.pdf) (slides: [`.pptx`](report/project_work_draft.pptx))

## Questions and main results

| Question | Result |
|----------|--------|
| Q1 (main): where households pay a larger share of health expenditure directly, is treatable mortality also higher? | Yes, they are positively associated: Spearman rho = 0.54 (27 countries, 2023) |
| Q2: which countries have the highest and lowest treatable mortality? | Romania (199.7 deaths per 100,000 inhabitants under 75) and Luxembourg (51.7), 2023: a ratio of 3.9 |
| Q3: is health expenditure per inhabitant associated with lower treatable mortality? | Yes: Spearman rho = −0.79 (27 countries, 2023) |
| Q4: how did it change before, during and after the COVID years? | EU-27: −13.8% from 2011 to 2019, +4.6% from 2019 to 2021; in 2023, 2.6% below 2019 |

These are associations between countries, not causes. Details and limits: the report and [`docs/analysis_results.md`](docs/analysis_results.md).

## Data sources

Two Eurostat datasets, downloaded with `src/download_eurostat.py` on 2026-12-19 (details in `data/raw/MANIFEST.csv`):

- `hlth_cd_apr`: Treatable and preventable mortality of residents by cause and sex. Source: https://doi.org/10.2908/HLTH_CD_APR, accessed 2026-12-19.
- `hlth_sha11_hf`: Health care expenditure by financing scheme. Source: https://doi.org/10.2908/HLTH_SHA11_HF, accessed 2026-12-19.

**License:** [Eurostat copyright notice and free re-use of data](https://ec.europa.eu/eurostat/help/copyright-notice). Reuse of Eurostat statistical data is authorised provided the source is acknowledged. The files in `data/raw` are the API responses unchanged. The files in `data/clean` are modified by this project (filtered and reshaped); Eurostat is not responsible for them.

## Folder structure

| Folder | Contents |
|--------|----------|
| `data/raw/` | Raw data as downloaded; written only by scripts, never edited by hand |
| `data/clean/` | Cleaned data produced by scripts from `data/raw/` |
| `data/analysis/` | Merged country-year table and the tables for Q1–Q4, produced by `src/analysis.py` (results in `docs/analysis_results.md`) |
| `src/` | Python scripts: download, cleaning, analysis, charts, accessibility checks, report |
| `notebooks/` | Empty: all the work is in scripts |
| `docs/` | Project documentation: the research questions, the feasibility study of the datasets (`feasibility.md`), the results (`analysis_results.md`), the decision log (`decisions.md`, `decisions_detail.md`), the text of the report (`report_content.md`) and my own checks in LibreOffice Calc (`independent_checks/`) |
| `report/` | Final report and figures (`report/figures/tests/`: test charts; `report/figures/final/`: the chosen chart for each question, copied from `tests/` (charts 1–3) and `datawrapper/` (chart 4), and their alternative texts in `alt_texts.md`; `report/figures/data/`: the data of each chart) |
| `exercises/` | Course exercises 1, 4, 5, 6, 7 and 11 |
| `tests/` | Automated tests (pytest) |
| `logs/` | Run logs from scripts |
| `ai-usage/` | Automatic logs of AI (Claude Code) sessions |
| `.claude/` | Shared Claude Code settings and the logging hook |

## How to reproduce

The project was built with Python 3.13.9. The raw data are in the repository, so nothing has to be downloaded from Eurostat; the results are then the same as here. To download the data again (Eurostat may have revised them, and `data/raw` is overwritten), run `python src/download_eurostat.py` before the other scripts.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python src/clean.py | tee logs/clean_output.txt   # clean data/raw -> data/clean (Exercise 4)
python src/analysis.py | tee logs/analysis_output.txt   # merge data/clean and compute Q1-Q4 -> data/analysis
python src/merge_log.py                                  # full merge log, compared with the analysis merge -> logs/merge_log_output.txt (Exercise 6)
python src/charts.py | tee logs/charts_output.txt       # test charts for Q1-Q4 (matplotlib and Altair) and copies of the chosen versions -> report/figures (Exercise 7, decisions D15 and D19)
python src/contrast.py | tee logs/contrast_output.txt         # WCAG contrast of the colour pairs (Exercise 11)
python src/colourblind.py | tee logs/colourblind_output.txt   # colour-blind simulations and checks -> exercises/11-accessibility
python src/alt_texts.py | tee logs/alt_texts_output.txt       # alternative texts -> report/figures/final/alt_texts.md
python src/build_accessibility_report.py                       # builds exercises/11-accessibility-report.md from the results
python src/build_exercise_pdf.py                               # exercises/05-quality-comparison.md -> .pdf (Exercise 5; needs pandoc and Google Chrome or Chromium)
python src/trace_number.py | tee logs/trace_number_output.txt               # one chart number followed back to data/raw (report, section 4)
python src/third_party_licences.py | tee logs/third_party_licences.txt      # versions and licences of libraries and font (report, section 3)
python src/fill_report_content.py | tee logs/fill_report_content_output.txt # Appendix A and the list of open places in docs/report_content.md
python src/build_report.py | tee logs/build_report_output.txt   # slides and draft PDF -> report/project_work_draft.pptx/.pdf (needs the course template, see below)
python src/check_report.py --links | tee logs/check_report_output.txt   # the template's final checklist, checked on the PDF
python src/count_ai_log_prompts.py | tee logs/ai_log_prompt_count_output.txt   # prompts in the session logs, compared with ai-usage/AI_LOG.md
python src/check_rows_shown.py | tee logs/check_rows_shown_output.txt   # tool outputs in the session logs that show more than 5 data rows (decision D20)
python -m pytest tests/
```

### Chart 4 (Datawrapper)

Chart 4 was made manually in [Datawrapper](https://www.datawrapper.de/), not by a script (decision D19). Input data: `report/figures/data/chart4_data.csv` (written by `src/charts.py`). Public chart: https://datawrapper.dwcdn.net/mp6Kh/. The exported image is `report/figures/datawrapper/chart4_datawrapper.png`; `src/charts.py` copies it to `report/figures/final/chart4.png`. After a new export, put the file there and run the commands above again from `src/charts.py`.

### Report (slides and PDF)

`src/build_report.py` fills the course template with the text of `docs/report_content.md`. It needs:

- the course template `template-project-work-2026-27 (1).pptx`, given to students by the Data Visualization course 2026/27. It is not in this repository; the script reads it from `~/Downloads` (another path: `--template PATH`);
- LibreOffice (`soffice`) for the PDF, made as a tagged PDF so that the alternative texts of the charts stay in it;
- the font Inter, as in the template; without it the script uses DejaVu Sans (check with `fc-list :family=Inter`).

The public copy (`report/project_work_draft.pptx` and `.pdf`) has no Student ID and no e-mail. The copy to upload is made on your own computer, and goes to `report/private/`, which git ignores:

```bash
STUDENT_ID=... STUDENT_EMAIL=... python src/build_report.py --private
python src/check_report.py report/private/project_work.pdf
```

Open places stay on the slides after a red "DRAFT:" label; their list is at the end of `docs/report_content.md`.

## Licence

The project work (the PDF, the charts and the text) by Mohammadreza Sharifkhani is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (decision D12). The data are Eurostat's, under the notice named in "Data sources".

## AI usage

AI usage is logged automatically, one file per session, in `ai-usage/sessions/`.
The hook (`.claude/hooks/ai_usage_log.py`) replaces the home folder with `~`, e-mail addresses and secrets with `[redacted]`, and the part before the @ of the git `user.email` with `[email-user]`. To hide the part before the @ of another address too (for example the Claude account's), add it once outside the repository, then rebuild and check all session files:

```bash
git config --global --add ai-usage.redact-email ADDRESS
python src/rebuild_session_logs.py | tee logs/rebuild_session_logs_output.txt   # counts of addresses, parts before the @, home paths (all 0) and prompts; with --check-only the files are only checked
```

The table in `ai-usage/AI_LOG.md` is the full record; its short version is the one copied into Appendix A of the PDF (decision D16).
