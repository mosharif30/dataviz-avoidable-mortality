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

- **Q1: yes, with limits.** HF3/PC_CHE and TRT/RT have a value for all 27 countries in every year from 2014 to 2023; 2011–2013 miss a few countries. HF3 has the flag `d` for AT in all years and for CY in 7 years, so we compute the answer twice: once with all 27 countries and once without AT and CY. With 27 countries per year, the result can only show an association at country level, not a cause.
- **Q2: yes.** TRT/RT is complete for all 27 countries in 2011–2023, with no flags, so the highest, the lowest and the gap can be computed for every year.
- **Q3: yes, with limits.** TOT_HF/PPS_HAB is complete for 2014–2024 and misses 17 cells in 2011–2013. It can be compared with TRT only for 2011–2023. Three countries (FI, LU, NL) have a break in TOT_HF, which matters if Q3 also looks at changes over time.
- **Q4: yes, with limits.** TRT covers 2011–2023 with no gaps: 9 years before 2020, the COVID years 2020–2021, and only 2 years after (2022–2023). TRT does not include COVID-19 deaths, which are counted as preventable from 2020. So a change in TRT during 2020–2021 is not the COVID-19 deaths themselves. Any explanation of it, for example delayed care, would need other sources. **Assumption:** the COVID years are 2020–2021.

## 2. Cleaning log

| Step | What changed | Rows or cells affected | File version (before → after) |
|------|--------------|------------------------|-------------------------------|
| | | | |

## 3. Before and after

## 4. Limits
