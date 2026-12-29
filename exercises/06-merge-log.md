# Exercise 6 · Merge log (optional)

Script: [`src/merge_log.py`](../src/merge_log.py). Every number below comes from its run; the full output is in [`logs/merge_log_output.txt`](../logs/merge_log_output.txt). The merge was done on copies in memory: no file in `data/raw` or `data/clean` was changed.

## 1. The datasets, with their number of rows, and the key

| Dataset | File before the merge | Rows | Geo codes | Years |
|---------|-----------------------|------|-----------|-------|
| `hlth_cd_apr` (treatable and preventable mortality) | [`data/clean/hlth_cd_apr_clean.csv`](../data/clean/hlth_cd_apr_clean.csv) | 1,092 | 28 | 2011–2023 (13 years) |
| `hlth_sha11_hf` (health care expenditure by financing scheme) | [`data/clean/hlth_sha11_hf_clean.csv`](../data/clean/hlth_sha11_hf_clean.csv) | 1,568 | 28 | 2011–2024 (14 years) |

**Key:** `geo` (country code) + `year`. The 28 geo codes are the 27 countries and the aggregate `EU27_2020`.

The clean files have several rows for each country-year (one per series), so they were prepared first:

| Step before the merge | `hlth_cd_apr` rows | `hlth_sha11_hf` rows |
|-----------------------|--------------------|----------------------|
| Clean file | 1,092 | 1,568 |
| Select the series: TRT and PRVT with unit RT (364 rows each); HF3 with PC_CHE and TOT_HF with PPS_HAB (392 rows each) | 728 | 784 |
| Separate EU27_2020: rows of the 27 countries / rows of EU27_2020 | 702 / 26 | 756 / 28 |
| One row per country-year: 27 countries / EU27_2020 | 351 / 13 | 378 / 14 |

## 2. The counts after the merge

Full (outer) merge, with all the years of both files (2011 to 2024):

| | 27 countries | EU27_2020 | Both |
|---|---|---|---|
| Matched rows | 351 | 13 | 364 |
| Rows without a match, only in `hlth_cd_apr` | 0 | 0 | 0 |
| Rows without a match, only in `hlth_sha11_hf` | 27 | 1 | 28 |
| All rows of the full merge | 378 | 14 | 392 |

**Codes without a match (28 country-years):** the year 2024 of AT, BE, BG, CY, CZ, DE, DK, EE, EL, ES, FI, FR, HR, HU, IE, IT, LT, LU, LV, MT, NL, PL, PT, RO, SE, SI, SK and EU27_2020. The log lists them one by one.

**Reason, the same for all 28:** `hlth_cd_apr` has no rows for 2024; its years are 2011–2023. `hlth_sha11_hf` goes on to 2024.

**A match is not always a value.** A row matches when it exists in both files, but its value can be empty. In 15 of the 351 matched country rows at least one expenditure value is empty, all in 2011–2013 (`oop_share` 15 empty cells, `che_pps` 14); for EU27_2020 it is 3 of 13 rows, also 2011–2013. No mortality value is empty.

## 3. Every correction, with its reason

**There was nothing to correct: 0 keys changed.** What was checked:

| Check | Result |
|-------|--------|
| Same country codes in both files | 28 codes in each file, 28 in both; none only in one file |
| Greece | `EL` in both files; `GR` in neither |
| Same country names (`geo_name`) | 0 of 28 codes have a different name |
| Same ISO codes (`iso2`) | 0 of 28 codes have a different ISO code |
| Extra spaces, small letters, empty keys | 0 in both files |
| Type of `year` | integer in both files |
| Rows without a match that a correction of the key could repair | 0 |

The correction rule (remove extra spaces, use capitals, `GR` → `EL`) was still applied to the copy, and it changed no key. The 28 rows without a match do not come from a key written in two forms, but from a year that one file does not have.

## 4. The counts again after the corrections

| | 27 countries | EU27_2020 | Both |
|---|---|---|---|
| Matched rows | 351 | 13 | 364 |
| Rows without a match, only in `hlth_cd_apr` | 0 | 0 | 0 |
| Rows without a match, only in `hlth_sha11_hf` | 27 | 1 | 28 |
| All rows of the full merge | 378 | 14 | 392 |

The counts are the same as in section 2.

**Still without a match:** the same 28 rows of 2024 (27 countries and EU27_2020), only in `hlth_sha11_hf`. No mortality value is made up for them, and the analysis does not use 2024.

**The merge used in the analysis** has the 27 countries and the years 2014–2023: 270 rows, 270 matched, 0 without a match. The result of this script and the file of the analysis are identical: 270 rows and 11 columns in each, 0 of 2,970 cells differ, and the same bytes when written as CSV.

**Files after the merge** (written by [`src/analysis.py`](../src/analysis.py)):

- [`data/analysis/merged_country_year.csv`](../data/analysis/merged_country_year.csv): the 27 countries, 2014–2023, 270 rows.
- [`data/analysis/eu27_2020_year.csv`](../data/analysis/eu27_2020_year.csv): EU27_2020, kept apart.

## Independent check

My own count of the rows and the matches, without the script (check 3 in [`docs/independent_checks/README.md`](../docs/independent_checks/README.md)):

- Tool and method used: LibreOffice Calc, on the two files of `data/clean`. I read the last row, the years and the number of geo codes of each file, and worked out the matches from them.
- Rows in `hlth_cd_apr_clean.csv` and in `hlth_sha11_hf_clean.csv`: the last row is 1093 and 1569 (row 1 is the header). Years 2011 to 2023 and 2011 to 2024; 28 geo codes in each file.
- Matched rows, and rows without a match, in the full merge: 28 × 13 = 364 matched country-years; 28 only in expenditure (year 2024); 0 only in mortality.
- Rows in `merged_country_year.csv`: not part of this check, which used only `data/clean`.
- Same as the numbers above (yes or no, and any difference): yes, no difference (1,092 and 1,568 rows without the header; 364, 28 and 0).
- Date: 2026-12-29
