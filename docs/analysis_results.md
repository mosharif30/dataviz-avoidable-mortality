# Analysis results (draft)

All numbers below come from one run of `python src/analysis.py | tee logs/analysis_output.txt` on 2026-12-20. The script reads only `data/clean` and writes only `data/analysis`. Printed values are rounded to 2 decimals (Spearman rho to 3); the CSV files keep more digits.

Units: `treatable_rate` and `preventable_rate` are age-standardised deaths per 100 000 inhabitants, ages 0–74. `oop_share` is household out-of-pocket payments (HF3) as % of current health expenditure. `che_pps` is current health expenditure (TOT_HF) per inhabitant, in PPS.

The findings are drafts. They describe numbers only; the interpretation is written by the student.

## Merged table

| Item | Value |
|------|-------|
| Years, key | 2014–2023, `geo` + `year` |
| Mortality side rows (27 countries) | 270 |
| Expenditure side rows (27 countries) | 270 |
| Matched rows | 270 |
| Rows that did not match | 0 |
| Rows with different labels between the two sides | 0 |
| Empty values in the value columns | 0 |
| `oop_share_flag`: d / p / b | 13 / 10 / 4 |
| `che_pps_flag`: p / b | 8 / 2 |
| EU27_2020 rows (separate file), matched | 10 of 10 |

Files: `data/analysis/merged_country_year.csv` (270 rows), `data/analysis/eu27_2020_year.csv` (10 rows).

## Q2: highest and lowest treatable mortality, 2023

| Measure | Country | Value |
|---------|---------|-------|
| Highest | RO Romania | 199.70 |
| Lowest | LU Luxembourg | 51.71 |
| Difference (highest − lowest) | | 147.99 |
| Ratio (highest / lowest) | | 3.86 |
| EU27_2020 | EU-27 | 86.81 |

Top 5 by rank: RO 199.70, LV 189.45, BG 185.28, HU 172.31, LT 163.31. Bottom 5: NL 59.97, BE 58.83, FR 58.76, SE 58.37, LU 51.71. The full ranking with each country's difference from EU27_2020 is in the file.

**Findings (draft)**

- In 2023 Romania has the highest treatable mortality rate (199.70) and Luxembourg the lowest (51.71).
- The gap between them is 147.99 deaths per 100 000; Romania's rate is 3.86 times Luxembourg's.
- The EU27_2020 rate in 2023 is 86.81.

Answers: Q2 · From: `data/analysis/q2_treatable_ranking_2023.csv`, `data/analysis/q2_treatable_gap_2023.csv`

## Q1: out-of-pocket share and treatable mortality, 2023

| Sample | n | Spearman rho |
|--------|---|--------------|
| All 27 countries | 27 | 0.540 |
| Without AT and CY | 25 | 0.557 |

AT and CY have the flag `d` (definition differs) on `oop_share` in 2023; FI and MT have the flag `p` (provisional).

**Findings (draft)**

- In 2023, across the 27 countries, `oop_share` and `treatable_rate` are positively associated (Spearman rho = 0.540, n = 27).
- Without AT and CY, the association is 0.557 (n = 25).

Answers: Q1 · From: `data/analysis/q1_spearman_2023.csv`, `data/analysis/q1_oop_vs_treatable_2023.csv`

## Q3: health expenditure per inhabitant and treatable mortality, 2023

| Sample | n | Spearman rho |
|--------|---|--------------|
| All 27 countries | 27 | −0.791 |

FI and MT have the flag `p` (provisional) on `che_pps` in 2023.

**Findings (draft)**

- In 2023, across the 27 countries, `che_pps` and `treatable_rate` are negatively associated (Spearman rho = −0.791, n = 27).

Answers: Q3 · From: `data/analysis/q3_spearman_2023.csv`, `data/analysis/q3_che_vs_treatable_2023.csv`

## Q4: treatable mortality before, during and after COVID

EU27_2020 `treatable_rate` by year:

| Year | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
|------|------|------|------|------|------|------|------|------|------|------|------|------|------|
| Rate | 103.39 | 101.73 | 98.65 | 94.83 | 95.85 | 93.16 | 92.09 | 91.30 | 89.16 | 91.71 | 93.27 | 89.70 | 86.81 |

| Change | From | To | Difference | % change |
|--------|------|----|------------|----------|
| 2011 to 2019 | 103.39 (2011) | 89.16 (2019) | −14.23 | −13.76 |
| 2019 to highest of 2020–2022 | 89.16 (2019) | 93.27 (2021) | +4.11 | +4.61 |
| 2019 to 2023 | 89.16 (2019) | 86.81 (2023) | −2.35 | −2.64 |

Countries, 2023 compared with 2019: 25 lower, 2 higher (DE +1.57, LV +0.86), 0 equal, 0 missing.

**Findings (draft)**

- The EU27_2020 rate is 103.39 in 2011 and 89.16 in 2019, a change of −14.23 (−13.76%).
- The highest value in 2020–2022 is 93.27 in 2021, which is 4.11 (4.61%) above 2019.
- In 2023 the rate is 86.81, which is 2.35 (2.64%) below 2019.
- 25 of the 27 countries have a lower rate in 2023 than in 2019, and 2 (Germany and Latvia) have a higher rate.

Answers: Q4 · From: `data/analysis/q4_eu27_treatable_2011_2023.csv`, `data/analysis/q4_eu27_treatable_changes.csv`, `data/analysis/q4_countries_treatable_2019_vs_2023.csv`, `data/analysis/q4_countries_direction_counts.csv`

## Limits

- The data is at country level: it says nothing about individuals, and an association between countries does not hold for the people inside them.
- n = 27 countries (25 without AT and CY) is small.
- Correlation is not causation: a Spearman rho describes an association, not a cause.
- Q1–Q3 use one year (2023). Some 2023 expenditure values are flagged (`d` for AT and CY on `oop_share`; `p` for FI and MT on both expenditure columns).
- The mortality rates count only deaths at ages 0–74.
