# Exercise 4 · Cleaning report

Data: `data/raw/hlth_cd_apr.json` and `data/raw/hlth_sha11_hf.json` (downloaded 2026-12-19, see `data/raw/MANIFEST.csv`).
Every number below comes from `src/inspect_raw.py`. Its full output is in `logs/inspect_raw_output.txt`.

## 1. The cleaning plan

| Problem | Where (dataset, cells, with counts) | Task | Priority | Why |
|---------|-------------------------------------|------|----------|-----|
| Data is a JSON-stat grid (values stored by position), not a table | Both files: `hlth_cd_apr` 1,092 cells (3 mortality types × 28 geo × 13 years); `hlth_sha11_hf` 1,568 cells (2 schemes × 2 units × 28 geo × 14 years) | Reshape into one tidy table per dataset: one row per geo, year, indicator, unit, with value and flag; save in `data/clean` | High | Every question needs rows that can be filtered, merged and plotted |
| EU aggregate mixed with countries | Both files: `geo` has 27 countries plus `EU27_2020` (13 cells per series in `hlth_cd_apr`, 14 in `hlth_sha11_hf`) | Add a column that marks `EU27_2020` as an aggregate; leave it out of rankings and country comparisons, use it only as a reference | High | Q2 ranks countries; the EU average is not a country |
| Empty cells | `hlth_sha11_hf`: 70 of 1,568 cells, all in 2011–2013 (2011: 34, 2012: 24, 2013: 12). By geo: EU27_2020 12, MT 12, SI 12, HR 8, LV 8, PL 8, IT 4, SK 4, EL 2. By series: HF3/PC_CHE 18, TOT_HF/PC_CHE 18, HF3/PPS_HAB 17, TOT_HF/PPS_HAB 17 | Keep them empty (no estimates, see D5). Count them in this report; in each chart or calculation, use only the country-years that have a value, and state how many | High | Filling them would add numbers that Eurostat did not publish |
| Years differ between the two datasets | `hlth_cd_apr` 2011–2023 (13 years); `hlth_sha11_hf` 2011–2024 (14 years) | Keep 2024 in the clean expenditure table; for merged tables (Q1, Q3) use only the common years 2011–2023 | Medium | Mortality has no value for 2024 |
| Flag `d` (definition differs) | `hlth_sha11_hf`: 42 cells, only HF3 (both units): AT all 14 years (2011–2024), CY 2011–2014 and 2022–2024 | Keep the flag in the clean table; mark AT and CY in Q1 charts; check whether Q1 results change without them | Medium | HF3 is the main variable of Q1; a different definition can make AT and CY not comparable |
| Flag `b` (break in time series) | `hlth_sha11_hf`: 18 cells. HF3 (both units): BG 2013, CY 2015, LU 2012 and 2019, NL 2021, SK 2015. TOT_HF (both units): FI 2015, LU 2012, NL 2021 | Keep the flag; in charts over time, mark break years and do not describe a jump at a break as a real change | Medium | A change at a break year may come from a method change, not from the data itself |
| Flag `p` (provisional) | `hlth_sha11_hf`: 44 cells. Both schemes and units: FI 2021–2024, MT 2020, 2021, 2023, 2024, PL 2020–2021. HF3 only: ES 2022, HR 2022 | Keep the flag; mention in the report that these values may be revised, and keep the download date | Low | Provisional values may change in later Eurostat releases |
| One series has the same value everywhere | `hlth_sha11_hf`, TOT_HF/PC_CHE: minimum 100.0 and maximum 100.0 over the 27 countries | Drop this series from the clean table and say so in the cleaning log | Low | Total expenditure as a share of itself is always 100 % and adds no information |
| Units differ for one country-year | `hlth_sha11_hf`, EL 2011: empty in PC_CHE (both schemes) but has a value in PPS_HAB (HF3/PC_CHE 18 empty vs HF3/PPS_HAB 17) | Keep as it is (no value computed from the other unit); list it in the cleaning log | Low | The two units should be compared only where both were published |
| TRT + PRVT is not always exactly TOTAL | `hlth_cd_apr`: of 364 country-years, 268 are exactly equal, 96 differ by ±0.01 (−0.01: 46, +0.01: 50), none by more | No correction; use the published values and note it in the report | Low | Values have 2 decimals, so the differences are rounding |

Checks that found no problem: `hlth_cd_apr` has no empty cells and no flags; both files have 0 duplicated rows (1,092 and 1,498 distinct keys); in 2023, no country and no series is missing in either dataset.

**Is the data suitable for each question?**

- **Q1: yes, with limits.** HF3/PC_CHE and TRT/RT have a value for all 27 countries in every year from 2014 to 2023, and 2011–2013 only miss a few countries. But HF3 has the flag `d` for AT in all years and for CY in 7 years, so Q1 should be checked with and without them. With 27 countries per year, the result can only show an association at country level, not a cause.
- **Q2: yes.** TRT/RT is complete for all 27 countries in 2011–2023, with no flags, so the highest, the lowest and the gap can be computed for every year.
- **Q3: yes, with limits.** TOT_HF/PPS_HAB is complete for 2014–2024 and misses 17 cells in 2011–2013. It can be compared with TRT only for 2011–2023. Three countries (FI, LU, NL) have a break in TOT_HF, which matters if Q3 also looks at changes over time.
- **Q4: yes, with limits.** TRT covers 2011–2023 with no gaps: 9 years before 2020, the COVID years 2020–2021, and only 2 years after (2022–2023). **Assumption:** the COVID years are 2020–2021. **Assumption to check:** the dataset has an ICD-10 code for COVID-19 (`U_COV19`, seen in the feasibility study), but the inspection did not show whether these deaths are counted as treatable, preventable or both. This matters for Q4 and must be checked in the metadata before writing about it.

## 2. Cleaning log

## 3. Before and after

## 4. Limits
