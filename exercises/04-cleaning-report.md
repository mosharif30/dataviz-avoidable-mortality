# Exercise 4 · Cleaning report

Data: `data/raw/hlth_cd_apr.json` and `data/raw/hlth_sha11_hf.json` (downloaded 2026-12-19, see `data/raw/MANIFEST.csv`).
Every number below comes from `src/inspect_raw.py`, whose full output is in `logs/inspect_raw_output.txt`, except where another source is named.

## 1. The cleaning plan

The table follows the eight items of the course checklist, in order.

| Problem | Task (checklist item) | Priority |
|---------|-----------------------|----------|
| Both files are JSON-stat grids: values are stored by position, not as a table. `hlth_cd_apr` has 1,092 cells (3 mortality types × 28 geo × 13 years) and `hlth_sha11_hf` has 1,568 cells (2 schemes × 2 units × 28 geo × 14 years). No question can be answered until the data is a table. | 1 Overall structure: reshape into one tidy table per dataset (one row per geo, year, indicator, unit; columns value and flag) | High |
| The two datasets cover different years: `hlth_cd_apr` 2011–2023 (13 years), `hlth_sha11_hf` 2011–2024 (14 years). Mortality has no value for 2024. | 1 Overall structure: keep 2024 in the expenditure table; merge the two tables (Q1, Q3) only on the common years 2011–2023 | Medium |
| In `hlth_sha11_hf`, the series TOT_HF/PC_CHE is 100.0 in every cell (minimum 100.0 = maximum 100.0 over the 27 countries): total expenditure as a share of itself adds no information. | 1 Overall structure: drop this series from the clean table and record it in the cleaning log | Low |
| Mixed number types: in `hlth_cd_apr`, 1,073 values are decimals and 19 are whole numbers; `hlth_sha11_hf` has 1,498 decimals. Years are stored as text codes ('2011' to '2024'). Whole numbers and text years can cause wrong sorting or joins. | 2 Type and format: store every value as a decimal and the year as an integer | Medium |
| The unit of mortality is labelled only "Rate" (`RT`). The metadata says it is a standardised death rate per 100 000 inhabitants, and the annex counts only deaths at ages 0–74. A chart that says only "rate" would be misread. | 3 Measuring conventions: name the unit in full in the clean table and in every chart ("age-standardised deaths per 100 000, ages 0–74") | Medium |
| Flag `d` (definition differs) in `hlth_sha11_hf`: 42 cells, only in HF3, both units. AT in all 14 years (2011–2024) and CY in 2011–2014 and 2022–2024. HF3 is the main variable of Q1, so AT and CY may not be comparable with the other countries. | 3 Measuring conventions: keep the flag in a column; answer Q1 once with all countries and once without AT and CY | Medium |
| Flag `b` (break in time series) in `hlth_sha11_hf`: 18 cells. HF3 (both units): BG 2013, CY 2015, LU 2012 and 2019, NL 2021, SK 2015. TOT_HF (both units): FI 2015, LU 2012, NL 2021. A jump at a break year may come from a change of method. | 3 Measuring conventions: keep the flag; mark break years in charts over time and do not describe a jump at a break as a real change | Medium |
| COVID-19 deaths (ICD-10 U07.1–U07.2) are counted as preventable only, not treatable (annex table, see below). In the data for IT, `U_COV19` is 0 in 2018–2019, has values from 2020 in PRVT and TOTAL, and has no value in TRT. So TRT in 2020–2021 does not contain COVID-19 deaths, but PRVT and TOTAL do. | 3 Measuring conventions: use TRT for Q4 and state in the report that COVID-19 deaths are not part of it | Medium |
| Flag `p` (provisional) in `hlth_sha11_hf`: 44 cells. Both schemes and units: FI 2021–2024, MT 2020, 2021, 2023, 2024, PL 2020–2021. HF3 only: ES 2022, HR 2022. Eurostat may still revise these values. | 3 Measuring conventions: keep the flag and the download date; mention it in the limits | Low |
| In `hlth_cd_apr`, TRT + PRVT is not always exactly TOTAL: of 364 country-years, 268 are equal, 96 differ by ±0.01 (−0.01: 46, +0.01: 50), none by more. The values have 2 decimals, so this is rounding. | 3 Measuring conventions: no correction; use the published values and note it in the report | Low |
| Empty cells in `hlth_sha11_hf`: 70 of 1,568, all in 2011–2013 (2011: 34, 2012: 24, 2013: 12). By geo: EU27_2020 12, MT 12, SI 12, HR 8, LV 8, PL 8, IT 4, SK 4, EL 2. By series: HF3/PC_CHE 18, TOT_HF/PC_CHE 18, HF3/PPS_HAB 17, TOT_HF/PPS_HAB 17. `hlth_cd_apr` has 0 empty cells. | 4 NULL values: keep them empty (no estimates, D5); count them in this report; each chart or number uses only the country-years with a value and states how many | High |
| EL 2011 is empty in PC_CHE (both schemes) but has a value in PPS_HAB: 1 country-year where the two units do not match. | 4 NULL values: keep as it is; do not compute PC_CHE from PPS_HAB; list it in the cleaning log | Low |
| Checked: no problem found. There are 0 zero values in all 7 series (3 in `hlth_cd_apr`, 4 in `hlth_sha11_hf`), so no empty value is hidden as a zero. | 4 NULL values: check for zeros that stand for empty values | — |
| Checked: no problem found. Every cell holds one number: 0 values that are not a single number (1,092 values in `hlth_cd_apr`, 1,498 in `hlth_sha11_hf`); flags are stored separately, as text. | 5 Multiple values in one cell: check that each cell has one value | — |
| Some labels carry extra explanation: `EU27_2020` = "European Union - 27 countries (from 2020)", `PC_CHE` = "Percentual share of total current health expenditure (CHE)", `PPS_HAB` = "Purchasing power standard (PPS) per inhabitant". They are too long for chart labels. The 27 country labels are plain names with no extra text. | 6 Spelling, wording and capitalisation: define short, consistent chart labels (for example "EU-27", "% of current health expenditure", "PPS per inhabitant") | Low |
| The EU aggregate `EU27_2020` is in the same `geo` column as the 27 countries, in both files (13 cells per series in `hlth_cd_apr`, 14 in `hlth_sha11_hf`). A ranking (Q2) or a correlation would treat it as a 28th country. | 7 Disambiguation: add a column that marks `EU27_2020` as an aggregate; leave it out of rankings and country comparisons and use it only as a reference | High |
| Greece has the Eurostat code `EL`, not the ISO 3166-1 code `GR` (the only one of the 27 codes that differs). A join with another source that uses ISO codes would miss Greece. | 7 Disambiguation: keep `EL` and add an ISO code column (`EL` → `GR`) | Low |
| The code `TOTAL` with the label "Total" means two things in `hlth_cd_apr`: all mortality types (`mortalit`) and all causes of death (`icd10`). | 7 Disambiguation: use clear column names (for example `mortality_type`) and drop the constant `icd10` column, noting that it is all causes | Low |
| Checked: no problem found. 0 duplicated keys (same country, year, indicator and unit): 1,092 distinct keys for 1,092 values in `hlth_cd_apr`, 1,498 for 1,498 in `hlth_sha11_hf`. | 8 Duplicates: check that each country, year, indicator and unit appears once | — |

**Sources on COVID-19 and age.** The metadata page of `hlth_cd_apr` is https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm. It says: "Besides minor code updates during the years, the shortlist has been updated in 2020 to include the relevant codes for COVID-19." Its annex "Specifications of public theme tables" (https://ec.europa.eu/eurostat/cache/metadata/Annexes/hlth_cdeath_sims_an_5.pdf), Table 1, lists COVID-19 (U07.1–U07.2) under "Provisional assignment of new diseases" with a mark only in the preventable column, and gives the age threshold 0–74 for every cause in the list. So treatable and preventable mortality count only deaths under 75. That COVID-19 deaths are counted from 2020 comes from one API request for IT (https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_cd_apr?format=JSON&lang=EN&geo=IT&icd10=U_COV19&sex=T&unit=RT&sinceTimePeriod=2018&untilTimePeriod=2023): PRVT and TOTAL are 0 in 2018–2019 and above 0 from 2020 (2020: 30.58, 2021: 30.03, 2022: 16, 2023: 3.69), and TRT has no value. **Assumption:** the same holds for the other 26 countries; only IT was checked.

**Is the data suitable for each question?**

- **Q1: yes, with limits.** HF3/PC_CHE and TRT/RT have a value for all 27 countries in every year from 2014 to 2023; 2011–2013 miss a few countries. HF3 has the flag `d` for AT in all years and for CY in 7 years, so I compute the answer twice: once with all 27 countries and once without AT and CY. With 27 countries per year, the result can only show an association at country level, not a cause.
- **Q2: yes.** TRT/RT is complete for all 27 countries in 2011–2023, with no flags, so the highest, the lowest and the gap can be computed for every year.
- **Q3: yes, with limits.** TOT_HF/PPS_HAB is complete for 2014–2024 and misses 17 cells in 2011–2013. It can be compared with TRT only for 2011–2023. Three countries (FI, LU, NL) have a break in TOT_HF, which matters if Q3 also looks at changes over time.
- **Q4: yes, with limits.** TRT covers 2011–2023 with no gaps: 9 years before 2020, the COVID years 2020–2021, and only 2 years after (2022–2023). TRT does not include COVID-19 deaths, which are counted as preventable from 2020. So a change in TRT during 2020–2021 is not the COVID-19 deaths themselves. Any explanation of it, for example delayed care, would need other sources. **Assumption:** the COVID years are 2020–2021. *(Replaced on 2026-12-20 by decision D7: the COVID years are 2020–2022, so only one year, 2023, comes after them.)*

## 2. Cleaning log

Script: `src/clean.py`. Every number below comes from its run; the full output is in `logs/clean_output.txt`. v1 is the raw JSON file in `data/raw`; every step that changed something wrote a new file `data/clean/<dataset>_vN.csv`, and no earlier version was deleted. "cd" = `hlth_cd_apr`, "hf" = `hlth_sha11_hf`. A step that only checked something wrote no new version.

| Step | What changed | Rows or cells affected | File version (before → after) |
|------|--------------|------------------------|-------------------------------|
| 1.1 Overall structure: reshape | JSON-stat grid reshaped into one row per cell, with columns for the codes, `value` and `flag`; empty values and missing flags are empty cells | cd: 1,092 cells → 1,092 rows; hf: 1,568 cells → 1,568 rows | cd: v1 (`data/raw/hlth_cd_apr.json`) → v2; hf: v1 (`data/raw/hlth_sha11_hf.json`) → v2 |
| 1.2 Overall structure: years | Checked only: cd 2011–2023 (13 years), hf 2011–2024 (14 years); all years kept; a merge uses only 2011–2023 | 0 | no new version |
| 1.3 Overall structure: series with no information | hf: new column `constant_series`, True for TOT_HF/PC_CHE (374 values, minimum 100.0, maximum 100.0). The rows are marked, not deleted (decision D6). cd: not applicable | hf: 392 rows marked True | hf: v2 → v3 |
| 2.1 Type and format: value | Old column renamed `value_raw` (unchanged text from the JSON); new decimal column `value` next to it | cd: 1,092 cells converted, 19 of them whole numbers; hf: 1,498 converted, 0 whole numbers, 70 empty cells stay empty | cd: v2 → v3; hf: v3 → v4 |
| 2.2 Type and format: year | New integer column `year` next to the old text column `time` | cd: 1,092 rows; hf: 1,568 rows | cd: v3 → v4; hf: v4 → v5 |
| 3.1 Measuring conventions: unit | New column `unit_label` next to `unit`. cd: RT = "Age-standardised death rate per 100 000 inhabitants, deaths at ages 0-74"; hf: the Eurostat unit labels | cd: 1,092 rows; hf: 1,568 rows | cd: v4 → v5; hf: v5 → v6 |
| 3.2 Measuring conventions: flags | Checked only: flags kept in `flag`. cd: 0 flags; hf: b 18, d 42, p 44 (104 cells) | 0 | no new version |
| 3.3 Measuring conventions: COVID-19 period | New column `period` next to `year`: `pre_covid` 2011–2019, `covid` 2020–2022, `post_covid` 2023 and later (decision D7) | cd: 756 / 252 / 84 rows; hf: 1,008 / 336 / 224 rows | cd: v5 → v6; hf: v6 → v7 |
| 3.4 Measuring conventions: TRT + PRVT = TOTAL | cd, checked only, no correction: of 364 country-years, 268 differ by 0.00, 46 by −0.01, 50 by +0.01. hf: not applicable | 0 | no new version |
| 4.1 NULL values: one form | Checked only: every empty value is an empty cell in `value_raw` and `value`; 0 text markers; 0 empty cells with a flag | 0 changed; cd: 0 empty, hf: 70 empty, kept empty | no new version |
| 4.2 NULL values: zeros | Checked only: zero values in every series (cd: PRVT, TOTAL, TRT; hf: HF3/PC_CHE, HF3/PPS_HAB, TOT_HF/PC_CHE, TOT_HF/PPS_HAB) | 0 zero values in each series | no new version |
| 4.3 NULL values: units that do not match | hf, checked only: EL 2011 is empty in PC_CHE for HF3 and for TOT_HF but has PPS_HAB; nothing computed. cd: not applicable | 0 changed; 2 geo-year-scheme combinations | no new version |
| 5.1 Multiple values in one cell | Checked only: values that are not one number: 0; flags that are not one letter: 0 | 0 changed (cd: 1,092 values; hf: 1,498 values checked) | no new version |
| 6.1 Spelling, wording, capitalisation | New columns `geo_name` (next to `geo`; EU27_2020 → "EU-27", countries keep the Eurostat name) and `unit_short` (next to `unit_label`: "deaths per 100 000 (age-std., 0-74)", "% of current health expenditure", "PPS per inhabitant") | cd: 1,092 rows × 2 cells; hf: 1,568 rows × 2 cells | cd: v6 → v7; hf: v7 → v8 |
| 7.1 Disambiguation: EU aggregate | New column `is_aggregate`, True for EU27_2020; no row deleted | cd: 39 True, 1,053 False; hf: 56 True, 1,512 False | cd: v7 → v8; hf: v8 → v9 |
| 7.2 Disambiguation: ISO code | New column `iso2` next to `geo`: EL → GR; EU27_2020 has no ISO code and stays empty | cd: 39 rows differ from `geo`, 39 empty; hf: 56 differ, 56 empty | cd: v8 → v9; hf: v9 → v10 |
| 7.3 Disambiguation: mortality type | cd: new column `mortality_type` next to the old column `mortalit` (same codes). hf: not applicable | cd: 1,092 rows | cd: v9 → v10 |
| 7.4 Disambiguation: constant `icd10` | cd: column `icd10` removed; it is TOTAL (all causes of death) in every row and stays in v2–v10. hf: not applicable | cd: 1,092 cells (1 column) | cd: v10 → v11 |
| 8.1 Duplicates | Checked only: 0 duplicated keys (cd on freq, mortalit, sex, unit, geo, time; hf on freq, unit, icha11_hf, geo, time); 0 pairs that differ; nothing deleted | 0 rows deleted | no new version |
| Final files | Copy of the last version | cd: 1,092 rows; hf: 1,568 rows | cd: v11 → `hlth_cd_apr_clean.csv`; hf: v10 → `hlth_sha11_hf_clean.csv` |

**Change from the plan (decision D6).** The plan in Section 1 said to drop the series TOT_HF/PC_CHE. The rows were kept and marked in `constant_series` instead, so that no row except an identical duplicate is deleted and the final file still has one row per raw cell (checked by `tests/test_clean.py`). An analysis leaves out the rows where `constant_series` is True.

**Tests.** `tests/test_clean.py` parses the raw JSON on its own and checks, for each dataset: rows in the final file = cells in the raw file − identical duplicates (0); every empty raw cell is still empty and there are as many zeros as in the raw file (0); 5 random values (seed 20261220) and their flags equal the same cell in the raw file. When this report was written, all 19 tests of the repo passed; the current number is in section 4 of the project PDF.

## 3. Before and after

| Dataset | File (before) | Rows or cells before | Empty before | Flags before | File (after) | Rows after | Empty after | Flags after |
|---------|---------------|----------------------|--------------|--------------|--------------|------------|-------------|-------------|
| `hlth_cd_apr` | `data/raw/hlth_cd_apr.json` | 1,092 cells | 0 | 0 | `data/clean/hlth_cd_apr_clean.csv` | 1,092 | 0 | 0 |
| `hlth_sha11_hf` | `data/raw/hlth_sha11_hf.json` | 1,568 cells | 70 | 104 (b 18, d 42, p 44) | `data/clean/hlth_sha11_hf_clean.csv` | 1,568 | 70 | 104 (b 18, d 42, p 44) |

Zero values: 0 before and 0 after, in both datasets. Columns: `hlth_cd_apr` went from 7 codes + value + flag (v2) to 17 columns; `hlth_sha11_hf` from 5 codes + value + flag (v2) to 16 columns. The intermediate versions are `data/clean/hlth_cd_apr_v2.csv` to `_v11.csv` and `data/clean/hlth_sha11_hf_v2.csv` to `_v10.csv`.

## 4. Limits of your data

**No empty value was filled with an estimate:** the 70 empty cells of `hlth_sha11_hf` are still empty in the final file (decision D5).

**Biases and inaccuracies.**
- The data is at country level: 27 countries and one EU aggregate. It says nothing about individuals, and an association between countries does not hold for the people inside them. With 27 countries per year, any association is weak evidence.
- The mortality values are rounded to 2 decimals, so TRT + PRVT differs from TOTAL by ±0.01 in 96 of 364 country-years (46 by −0.01, 50 by +0.01). The published values are used without correction.
- TOT_HF/PC_CHE is 100.0 in all 374 cells that have a value, so it carries no information (marked in `constant_series`).
- EU27_2020 is an aggregate, not a 28th country; it is marked in `is_aggregate` (39 rows in `hlth_cd_apr`, 56 in `hlth_sha11_hf`).

**Method changes.**
- Flag `d` (definition differs, see metadata): 42 cells of `hlth_sha11_hf`, only in HF3 (21 in PC_CHE, 21 in PPS_HAB); by the output of step 3.2 these are AT in 2011–2024 and CY in 2011–2014 and 2022–2024. HF3 for these two countries may not be comparable with the others. The SHA metadata gives the details only in a spreadsheet annex per country ("AT_2026 Methodological Information", "CY_2026 Methodological Information"), which I could not read as text, so the reason for the difference is not reported here.
- Flag `b` (break in time series): 18 cells of `hlth_sha11_hf` (HF3: 6 per unit; TOT_HF: 3 per unit), in BG 2013, CY 2015, LU 2012 and 2019, NL 2021, SK 2015 (HF3) and FI 2015, LU 2012, NL 2021 (TOT_HF). A jump at a break year may come from the change of method.
- `hlth_sha11_hf`, metadata https://ec.europa.eu/eurostat/cache/metadata/en/hlth_sha11_esms.htm: "According to the Regulation, the first mandatory transmission was for the reference year 2014." and "Historical data, subject to gentleman's agreement, was also reported by many countries." (3.8 Coverage - Time); "EU aggregates are available from reference year 2014 and for subsequent years when all EU Member States data is disseminated." (4 Unit of measure); "In general, methodological improvements apply to the total time span for most countries," (17.1 Data revision - policy). This fits the pattern in the data: all 70 empty cells are in 2011–2013, including EU27_2020 in all three years.
- `hlth_cd_apr`, metadata https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm: "The original shortlist of ICD codes for preventable and treatable causes of death was revised in 2018 and 2019." (3.4 Statistical concepts and definitions); "the time series is comparable from 2011 onwards." (15.2.1); "In the Netherlands, a break in the series can be found in 2013," "because the automated coding system 'Iris' was implemented in 2013." and "Sweden has made small changes in cause of death certificate in from June 2015." (15.2.1). These breaks have no flag in the data (0 flags in `hlth_cd_apr`).

**Provisional values (`p`).** 44 cells of `hlth_sha11_hf` are provisional (HF3: 12 per unit; TOT_HF: 10 per unit): FI 2021–2024, MT 2020, 2021, 2023, 2024 and PL 2020–2021 in both schemes, ES 2022 and HR 2022 in HF3 only (step 3.2 output). Eurostat may revise them; the data was downloaded on 2026-12-19 (`data/raw/MANIFEST.csv`).

**What is missing.**
- `hlth_cd_apr`: no empty cell, but no year 2024 (data ends in 2023).
- `hlth_sha11_hf`: 70 empty cells, all in 2011–2013 (2011: 34, 2012: 24, 2013: 12). By geo and year: EU27_2020 2011–2013; MT 2011–2013; SI 2011–2013; HR 2011–2012; LV 2011–2012; PL 2011–2012; IT 2011; SK 2011 (4 cells each, all series); EL 2011 (2 cells, PC_CHE only). From 2014 every country has a value in every series.

**Age definition.** Treatable and preventable mortality count only deaths under 75 (ages 0–74), age-standardised per 100 000 inhabitants (annex Table 1, link below). Deaths at 75 and over are not in these rates.

**COVID-19.** From 2020, COVID-19 deaths (U07.1–U07.2) are counted only as preventable, not as treatable. The metadata (https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm, Section 3.2) says: "Besides minor code updates during the years, the shortlist has been updated in 2020 to include the relevant codes for COVID-19." The annex https://ec.europa.eu/eurostat/cache/metadata/Annexes/hlth_cdeath_sims_an_5.pdf, Table 1, marks COVID-19 only in the preventable column. So PRVT and TOTAL include COVID-19 deaths from 2020, and TRT does not. The `period` column uses 2020–2022 as the COVID years (decision D7); the Section 1 assumption for Q4 (2020–2021) is replaced by this.
