# Research questions (draft)

These are the project's current questions. They are drafts and may change after the first charts.

- **Q1 (main):** In EU countries, where households pay a larger share of health expenditure directly, is treatable mortality also higher?
- **Q2:** Which countries have the highest and lowest treatable mortality, and how large is the gap between them?
- **Q3:** Is health expenditure per inhabitant (in PPS) associated with lower treatable mortality?
- **Q4:** How did treatable mortality change before COVID, during the COVID years, and after?

Data used (see `docs/feasibility.md` and `data/raw/MANIFEST.csv`):

- Treatable mortality: `hlth_cd_apr`, `mortalit=TRT`, `unit=RT` (standardised death rate per 100 000 inhabitants).
- Share of health expenditure paid directly by households: `hlth_sha11_hf`, `icha11_hf=HF3` (household out-of-pocket payment), `unit=PC_CHE`.
- Health expenditure per inhabitant: `hlth_sha11_hf`, `icha11_hf=TOT_HF`, `unit=PPS_HAB`.

All results will be described as associations, not as causes.
