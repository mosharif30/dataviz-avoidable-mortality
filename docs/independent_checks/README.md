# Independent checks in LibreOffice Calc

I (Mohammadreza Sharifkhani) did these three checks myself in LibreOffice Calc. They start from the files in `data/clean`, not from `data/analysis`, so they do not use the tables that the analysis code wrote. The numbers under "My result" are mine. Claude Code wrote this page from my notes and copied the numbers of the code from the files named below; it did not compute any number.

They are the condition of the Restricted use "Using numbers computed by AI" (Exercise 1, [`01-personal-statement.md`](../../exercises/01-personal-statement.md)).

| Check | My result | Number of the code | Same? |
|-------|-----------|--------------------|-------|
| 1. Highest treatable mortality, 2023 | RO, 199.7 | RO, 199.70 | Yes |
| 1. Lowest treatable mortality, 2023 | LU, 51.71 | LU, 51.71 | Yes |
| 1. Ratio highest / lowest | 3.86 | 3.86 | Yes |
| 2. Spearman's rho of question 1, 27 countries | 0.5397 | 0.5397 (0.540 in the report) | Yes |
| 3. Matched country-years, 2011–2024 | 364 | 364 | Yes |
| 3. Only in the expenditure file | 28 (year 2024) | 28 (year 2024) | Yes |
| 3. Only in the mortality file | 0 | 0 | Yes |

## Check 1: highest and lowest treatable mortality, 2023 (question 2)

- **File:** [`data/clean/hlth_cd_apr_clean.csv`](../../data/clean/hlth_cd_apr_clean.csv)
- **What I did:** filter `mortalit` = TRT, `year` = 2023, `is_aggregate` = False; then sorted by value.
- **Result:** 27 countries; highest RO = 199.7, lowest LU = 51.71; ratio 199.7 / 51.71 = 3.86.
- **Evidence:** [`check1_max_min_2023.png`](check1_max_min_2023.png) (the sorted list; the ratio is not in the image)
- **Compared with the code:** [`docs/analysis_results.md`](../analysis_results.md), section Q2: highest RO 199.70, lowest LU 51.71, ratio 3.86. Equal.

## Check 2: Spearman's rho of question 1, 2023

- **Files:** [`data/clean/hlth_sha11_hf_clean.csv`](../../data/clean/hlth_sha11_hf_clean.csv) and [`data/clean/hlth_cd_apr_clean.csv`](../../data/clean/hlth_cd_apr_clean.csv)
- **What I did:** took the share of HF3 in total expenditure (`unit` = PC_CHE, `icha11_hf` = HF3, `year` = 2023, without the aggregate) and the TRT rate of 2023; sorted both by `geo` and checked them row by row; ranked each with `RANK.AVG`; then used `CORREL` on the ranks.
- **Result:** 0.5397 for 27 countries.
- **Evidence:** [`check2_q1_spearman.ods`](check2_q1_spearman.ods) (with the formulas), [`check2_q1_spearman.png`](check2_q1_spearman.png)
- **Compared with the code:** [`docs/analysis_results.md`](../analysis_results.md), section Q1: 0.540 (n = 27), rounded to 3 decimals; [`q1_spearman_2023.csv`](../../data/analysis/q1_spearman_2023.csv): 0.5397. Equal.

## Check 3: counts of the merge (Exercise 6)

- **Files:** the same two files of `data/clean`
- **What I did:** read the last row, the years and the number of geo codes of each file; from these I worked out how many country-years match.

| File | Last row in Calc (row 1 is the header) | Years | Geo codes |
|------|----------------------------------------|-------|-----------|
| `hlth_cd_apr_clean.csv` | 1093 | 2011 to 2023 | 28 |
| `hlth_sha11_hf_clean.csv` | 1569 | 2011 to 2024 | 28 |

- **Result:** 28 × 13 = 364 matched country-years; 28 only in expenditure (year 2024); 0 only in mortality.
- **Evidence:** no image or file was saved for this check.
- **Compared with the code:** [`exercises/06-merge-log.md`](../../exercises/06-merge-log.md), sections 1 and 2: 1,092 and 1,568 rows (without the header), the same years and geo codes, 364 matched, 28 only in `hlth_sha11_hf` (all 2024), 0 only in `hlth_cd_apr`. Equal.

## Not covered

The other numbers of the analysis were not recomputed in these checks, for example rho without AT and CY, question 3 and question 4.
