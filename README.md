# Avoidable Mortality in the EU

Individual project for the Data Visualization course (University of Milano-Bicocca).
It explores preventable and treatable mortality across European Union countries using Eurostat data.

## Data sources

Two Eurostat datasets:

- `hlth_cd_apr`
- `hlth_sha11_hf`

Links and license will be added after the feasibility study.

## Folder structure

| Folder | Contents |
|--------|----------|
| `data/raw/` | Raw data as downloaded; written only by scripts, never edited by hand |
| `data/clean/` | Cleaned data produced by scripts from `data/raw/` |
| `src/` | Python scripts for downloading, cleaning and plotting |
| `notebooks/` | Jupyter notebooks for exploration |
| `docs/` | Project documentation and the decision log (`decisions.md`, `decisions_detail.md`) |
| `report/` | Final report and figures |
| `exercises/` | Course exercises (e.g. Exercise 1, the personal statement) |
| `tests/` | Automated tests (pytest) |
| `logs/` | Run logs from scripts |
| `ai-usage/` | Automatic logs of AI (Claude Code) sessions |
| `.claude/` | Shared Claude Code settings and the logging hook |

## How to reproduce

The project was built with Python 3.13.9.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest tests/
```

## AI usage

AI usage is logged automatically, one file per session, in `ai-usage/sessions/`.
