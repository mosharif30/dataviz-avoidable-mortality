# Report content: text of the project PDF

The text of every section of the project PDF, in the order and with the titles of the course template (Data Visualization 2026/27, project work template). Every number and every factual sentence comes from a file in this repository; the files are named in an HTML comment under each section. Places that need the student's interpretation or opinion are marked **[TO WRITE BY STUDENT: …]**; places to fill in are marked **[TO FILL BY STUDENT: …]**. Appendix B (optional) is not included. The list of every open place in the repository is at the end of this file.

Repository (the same link everywhere in the PDF): https://github.com/mosharif30/dataviz-avoidable-mortality

---

## Cover

**Data Visualization 2026/27 · Project work**

**Title (suggestions; the student chooses one):**

1. Higher out-of-pocket payments, higher treatable mortality: 27 EU countries, 2023
2. Treatable mortality in the EU is higher where households pay more out of pocket, and lower where health spending per person is higher
3. Romania's treatable mortality rate is 3.9 times Luxembourg's: health spending and treatable mortality in 27 EU countries

**Subtitle:** Eurostat data on treatable mortality and health expenditure, 27 EU countries, 2011–2023

- Student name: Mohammadreza Sharifkhani
- Student ID: [ADDED ONLY IN THE UPLOADED COPY]
- E-mail address: [ADDED ONLY IN THE UPLOADED COPY]
- Repository: https://github.com/mosharif30/dataviz-avoidable-mortality
- Licence: This work is licensed under CC BY 4.0. Details: section 9.

Cover image: one of the final charts, for example `report/figures/final/chart2.png`.

<!-- Sources: docs/research_questions.md (questions), docs/analysis_results.md (rho 0.540, ratio 3.86), logs/charts_output.txt (chart 1 title, "3.9 times"), README.md (repository, datasets), data/raw/MANIFEST.csv (years requested 2011-2023 and 2011-2024). Title suggestions say "associated"-type results only (CLAUDE.md: no causal claims). Name, licence and repository link given by the student. -->

---

## 1 · Research questions

**Primary research question**

- **Q1** In EU countries, where households pay a larger share of health expenditure directly, is treatable mortality also higher?

**Secondary questions**

- **Q2** Which countries have the highest and lowest treatable mortality, and how large is the gap between them?
- **Q3** Is health expenditure per inhabitant (in PPS) associated with lower treatable mortality?
- **Q4** How did treatable mortality change before COVID, during the COVID years, and after?

All results are described as associations, not as causes. Section 7 answers the four questions one by one.

**How the charts answer the questions (section 6):** Q2 → chart 1 (bars, 27 countries, 2023); Q1 → chart 2 (scatter, out-of-pocket share and treatable mortality, 2023); Q3 → chart 3 (scatter, health expenditure per inhabitant and treatable mortality, 2023); Q4 → chart 4 (line, EU-27, 2011–2023).

**Context and audience**

[TO WRITE BY STUDENT: two or three lines on why these questions matter and for whom (your audience). Useful facts from the repository: Eurostat describes the mortality dataset as the "rate of deaths from treatable or preventable causes for 100 000 inhabitants" (`docs/feasibility.md`), counted for deaths at ages 0–74; the expenditure dataset "describes how consumption of health care goods and service is funded through, among others, government schemes, voluntary schemes and household out-of-pocket payments"; the two datasets cover the 27 EU countries; in 2023 the EU-27 rate was 86.81 deaths per 100,000 inhabitants under 75.]

<!-- Sources: docs/research_questions.md (Q1-Q4, word for word; "All results will be described as associations, not as causes"), logs/charts_output.txt (chart titles and order), docs/decisions_detail.md D10 (final chart per question), docs/analysis_results.md (EU27_2020 86.81). -->

---

## 2 · About the data

**Datasets**

| Dataset | Published by | What it measures and its variables | Part used |
|---|---|---|---|
| 1 · `hlth_cd_apr`: Treatable and preventable mortality of residents by cause and sex | Eurostat | Deaths from treatable and preventable causes. Downloaded: `mortalit` TRT (treatable), PRVT (preventable), TOTAL; `sex` T (total); `icd10` TOTAL (all causes); `unit` RT, the age-standardised death rate per 100,000 inhabitants, deaths at ages 0–74; the 27 EU countries and EU27_2020; 2011–2023. 1,092 cells. | TRT for the 27 countries in 2023 (Q1, Q2, Q3), in 2019 and 2023 (Q4), and the EU27_2020 series 2011–2023 (Q4) |
| 2 · `hlth_sha11_hf`: Health care expenditure by financing scheme | Eurostat | Health expenditure by financing scheme (System of Health Accounts, SHA 2011). Downloaded: `icha11_hf` TOT_HF (all financing schemes) and HF3 (household out-of-pocket payment); `unit` PC_CHE (% of current health expenditure) and PPS_HAB (PPS per inhabitant); the 27 EU countries and EU27_2020; 2011–2024. 1,568 cells. | HF3 as % of current health expenditure (`oop_share`, Q1) and TOT_HF in PPS per inhabitant (`che_pps`, Q3), 2014–2023 in the merged table, 2023 for the answers |

No data generated by AI: both files are the Eurostat API responses, saved unchanged in `data/raw/` with their request URL, download time and SHA-256 in `data/raw/MANIFEST.csv`.

**Quality and limits** (summary of the cleaning report, Exercise 4: https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/exercises/04-cleaning-report.md)

- `hlth_cd_apr` has 0 empty cells and 0 flags. `hlth_sha11_hf` has 70 empty cells of 1,568, all in 2011–2013; from 2014 every country has a value in every series. Empty cells stay empty: no estimates (decision D5).
- Flags in `hlth_sha11_hf` (104 cells): `d` definition differs, 42 cells, only in HF3 (AT in 2011–2024, CY in 2011–2014 and 2022–2024); `b` break in time series, 18 cells; `p` provisional, 44 cells. In 2023: AT and CY have `d` on the out-of-pocket share; FI and MT have `p` on both expenditure values.
- The rates count only deaths at ages 0–74, age-standardised per 100,000 inhabitants (metadata annex, Table 1).
- From 2020, COVID-19 deaths (U07.1–U07.2) are counted as preventable, not as treatable, so the treatable rate does not include them. That they appear from 2020 was checked in one request for IT only (**Assumption** in the cleaning report: the same holds for the other 26 countries).
- TRT + PRVT differs from TOTAL by ±0.01 in 96 of 364 country-years: rounding of values with 2 decimals; the published values are used.
- The mortality metadata say the series is comparable from 2011; it names breaks in the Netherlands (2013) and small changes in Sweden (2015) that have no flag in the data.

**Cleaning and merge**

- `src/clean.py` reshaped each JSON-stat file into one row per cell, stored values as decimals and years as integers, named the unit in full, kept the flags, and added the columns `period` (`pre_covid` 2011–2019, `covid` 2020–2022, `post_covid` 2023 and later; decision D7), `is_aggregate` (EU27_2020), `iso2` (EL → GR) and `constant_series` (TOT_HF/PC_CHE is 100.0 in every cell, marked and not deleted; decision D6). Rows before and after: 1,092 and 1,092; 1,568 and 1,568. 0 duplicates.
- `src/analysis.py` merged the two clean files for the 27 countries, 2014–2023, on the key `geo` + `year`: 270 rows on each side, 270 matched, 0 unmatched, 0 label differences, 0 empty values in the value columns. EU27_2020 is in a separate file (10 of 10 rows matched) and is never treated as a 28th country (decision D8).

**Problems met, and why these data**

- `hlth_cd_apr` gives treatable and preventable mortality separately (`mortalit` TRT and PRVT) as an age-standardised rate (`unit` RT); `hlth_sha11_hf` gives household out-of-pocket payments (HF3) as a share of current health expenditure and total expenditure in PPS per inhabitant.
- 2023 is the latest year with data for all 27 countries in both datasets: `hlth_cd_apr` ends in 2023, and for 2025 `hlth_sha11_hf` has PC_CHE for 15 of 27 countries and PPS_HAB for 0 of 27.
- The API labels the unit RT only "Rate". The age limit (0–74) and the treatment of COVID-19 deaths had to be checked in the metadata and in its annex before they could be written in the report.

<!-- Sources: README.md (dataset titles, DOIs), data/raw/MANIFEST.csv (request URLs: codes, countries, years; licence), docs/feasibility.md (sections 2 and 3: what each dataset contains, codes, units, 2023 as latest year, 2025 coverage, "Rate" label), exercises/04-cleaning-report.md (cells, empty values, flags, ages 0-74, COVID-19, rounding, metadata quotes, cleaning log, before/after), docs/analysis_results.md (merge counts, 2023 flags), logs/analysis_output.txt (merge report), docs/decisions_detail.md (D5, D6, D7, D8). -->

---

## 3 · Sources and licences

**Source 1 · Treatable and preventable mortality of residents by cause and sex (`hlth_cd_apr`)**

- Published by: Eurostat · Data link (DOI): https://doi.org/10.2908/HLTH_CD_APR, accessed 2026-12-19
- Licence: Eurostat copyright notice: reuse of statistical data authorised provided the source is acknowledged. In Eurostat's words: "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged."
- Terms of use: checked on 2026-12-19: reuse is allowed for commercial and non-commercial purposes if the source is acknowledged; modified data must be stated as modified, with a disclaimer that Eurostat is not responsible. · https://ec.europa.eu/eurostat/help/copyright-notice
- Written permission: not needed

**Source 2 · Health care expenditure by financing scheme (`hlth_sha11_hf`)**

- Published by: Eurostat · Data link (DOI): https://doi.org/10.2908/HLTH_SHA11_HF, accessed 2026-12-19
- Licence: Eurostat copyright notice: reuse of statistical data authorised provided the source is acknowledged (the same notice and wording as Source 1).
- Terms of use: checked on 2026-12-19: the same terms as Source 1. · https://ec.europa.eu/eurostat/help/copyright-notice
- Written permission: not needed

In the repository, `README.md` cites both datasets by DOI and access date, and states that the files in `data/clean` are modified by this project (filtered and reshaped) and that Eurostat is not responsible for them. `data/raw/MANIFEST.csv` records the licence and its link for each file. The Creative Commons licence on Eurostat's page covers only the editorial content of the website, not the data (decision D2).

**Other materials**

- Font: DejaVu Sans, in all charts. Licence: Bitstream Vera fonts copyright, DejaVu changes in the public domain (the licence file `LICENSE_DEJAVU` shipped with matplotlib).
- Software (all code in the repository; the parts written with AI are in Appendix A): Python 3.13.9; pandas 3.1.2 (BSD-3-Clause); matplotlib 3.11.2 (Python Software Foundation License, "License agreement for matplotlib versions 1.3.0 and later"); Altair 6.4.0 (BSD-3-Clause); vl-convert-python 1.9.0.post1 (BSD-3-Clause), with which Altair saves the charts as PNG (`src/charts.py`); colorspacious 1.1.2 (MIT), for the colour-blind simulations; numpy 2.5.5 (BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0) and Pillow 13.0.0 (MIT-CMU), for the simulations; requests 2.34.2 (Apache-2.0), for the download; pytest 9.2.0 (MIT), for the tests.
- Images, icons, maps: none. The paper sketches of Exercise 7 are the student's own.

<!-- Sources: README.md (DOIs, access date, modified-data statement), data/raw/MANIFEST.csv (licence text and link per file), docs/feasibility.md section 4 (verbatim quote, terms checked on 2026-12-19, modification and disclaimer), docs/decisions_detail.md D2 (CC BY 4.0 only for editorial content), logs/third_party_licences.txt (versions and licences from the package metadata; font family and licence file), exercises/07-log-of-tests.md (paper sketches). -->

---

## 4 · Methodology

- **Data collection:** two requests to the Eurostat dissemination API (JSON-stat), sent by `src/download_eurostat.py` on 2026-12-19 (20:25 UTC) and saved unchanged in `data/raw/`; `data/raw/MANIFEST.csv` holds the request URL, download time, dataset update date, size and SHA-256 of each file. Before that, `src/feasibility_check.py` sent eight small requests to check codes, units, years and the licence (`docs/feasibility.md`).
- **Processing and cleaning:** Python 3.13.9 with pandas 3.1.2; charts with matplotlib 3.11.2 (charts 1 and 4) and Altair 6.4.0 with vl-convert-python 1.9.0.post1 (charts 2 and 3); accessibility checks with colorspacious 1.1.2; tests with pytest 9.2.0.
- **Transformations, in order:**
  1. Cleaning (`src/clean.py`, Exercise 4): reshape to one row per cell; types; unit labels; flags kept; `period`; `constant_series`; short labels; `is_aggregate`; `iso2`; constant `icd10` column removed. A new file version after each step that changed something (`data/clean/*_v2.csv` …), final files `data/clean/hlth_cd_apr_clean.csv` and `data/clean/hlth_sha11_hf_clean.csv`.
  2. Merge (`src/analysis.py`): TRT and PRVT rates of the 27 countries joined with HF3/PC_CHE (`oop_share`) and TOT_HF/PPS_HAB (`che_pps`) on `geo` + `year`, 2014–2023 (270 rows); EU27_2020 in a separate file.
  3. Q2: ranking of the 27 countries in 2023 (rank 1 = highest), difference from EU27_2020, difference and ratio between the highest and the lowest.
  4. Q1 and Q3: Spearman's rho between `oop_share` and `treatable_rate`, and between `che_pps` and `treatable_rate`, in 2023 (Q1 also without AT and CY).
  5. Q4: EU27_2020 treatable rate 2011–2023 from the clean file; changes 2011→2019, 2019→highest of 2020–2022, 2019→2023 (difference and %); each country 2023 against 2019 (lower, higher, equal).
  6. Charts (`src/charts.py`): reads only `data/analysis`; writes the data of each chart to `report/figures/data/` and the images to `report/figures/tests/`; the chosen versions are copied to `report/figures/final/`.
- **Analytical techniques:** descriptive statistics only: ranking, difference and ratio, Spearman's rank correlation with n (computed with pandas as the Pearson correlation of average ranks, no p-values; decision D9), change over time as a difference and a percentage, counts of countries.
- **Reproducibility, in the repository:** raw data `data/raw/` (with `MANIFEST.csv`); cleaning `src/clean.py` and `data/clean/`; analysis `src/analysis.py` and `data/analysis/`; data of each chart `report/figures/data/`; charts `report/figures/final/` (tests in `report/figures/tests/`); run logs `logs/`; tests `tests/` (29 pass); the commands, in order, in `README.md`: https://github.com/mosharif30/dataviz-avoidable-mortality

**One number, followed back: Romania, 199.7 (chart 1, top bar)**

`report/figures/final/chart1.png` ← `report/figures/data/chart1_data.csv` (RO, rank 1, treatable_rate 199.7) ← `data/analysis/q2_treatable_ranking_2023.csv` (rank 1, RO, 199.7, 112.89 above EU27_2020) ← `data/analysis/merged_country_year.csv` (RO, 2023, treatable_rate 199.7) ← `data/clean/hlth_cd_apr_clean.csv` (TRT, RT, RO, 2023, value_raw 199.7, no flag) ← `data/raw/hlth_cd_apr.json` (JSON-stat cell index 1039 of 1,092 cells, counting from 0: mortalit TRT, geo RO, time 2023; value 199.7), downloaded 2026-12-19T20:25:27Z. Printed by `python src/trace_number.py` (`logs/trace_number_output.txt`).

**Choices, and what was dropped**

- Every chart was drawn with matplotlib and with Altair, from the paper sketches (log of tests, Exercise 7). Kept: chart 1 in matplotlib (axis ticks sparser and more readable); charts 2 and 3 in Altair (country labels do not overlap); chart 4 in matplotlib with the y axis from 80 (the EU values stay between 86.8 and 103.4; the note under the chart says the y axis starts at 80). The versions not chosen stay in `report/figures/tests/`.
- Labels on every bar and point; the title ratio 3.9 from the data, not the sketch's "4×"; titles that say "associated", not a cause (decision D10).
- After the accessibility check (Exercise 11), the orange triangles of chart 2 got a dark outline (2.25:1 → 7.00:1 on white); five low-contrast pairs with a cue that is not colour were kept (decision D11).

<!-- Sources: data/raw/MANIFEST.csv (download time, update date, SHA-256), docs/feasibility.md (eight requests), logs/third_party_licences.txt (versions), exercises/04-cleaning-report.md (cleaning log), docs/analysis_results.md and docs/decisions_detail.md D8, D9 (merge, techniques), README.md (commands, folders), logs/trace_number_output.txt (the trace), exercises/07-log-of-tests.md and docs/decisions_detail.md D10, D11 (choices), exercises/11-accessibility-report.md (contrast numbers). -->

---

## 5 · Findings

**Finding 1** · In 2023 Romania has the highest treatable mortality rate (199.70 deaths per 100,000 inhabitants under 75) and Luxembourg the lowest (51.71): a gap of 147.99, and Romania's rate is 3.86 times Luxembourg's. The EU-27 rate is 86.81; 10 of the 27 countries are above it. Top 5: RO 199.70, LV 189.45, BG 185.28, HU 172.31, LT 163.31. Bottom 5: NL 59.97, BE 58.83, FR 58.76, SE 58.37, LU 51.71.
What it may mean: [TO WRITE BY STUDENT: your reading of the gap of 147.99 and the ratio 3.86, and of which countries are at the top and the bottom. No causal claim.]
Answers: Q2 · From: ranking of the 27 countries, 2023 (`data/analysis/q2_treatable_ranking_2023.csv`, `q2_treatable_gap_2023.csv`) · Chart: 1

**Finding 2** · In 2023, across the 27 countries, the out-of-pocket share and treatable mortality are positively associated: Spearman rho = 0.540 (n = 27); without AT and CY, whose out-of-pocket values Eurostat flags `d` (definition differs), rho = 0.557 (n = 25). The out-of-pocket share ranges from 8.8% (Luxembourg) to 35.5% (Bulgaria). The five countries with the highest treatable mortality have an out-of-pocket share between 23.0% and 35.5%; the five with the lowest, between 8.8% and 22.1%.
What it may mean: [TO WRITE BY STUDENT: what the association (rho 0.540, n = 27; 0.557 without AT and CY) may mean, as an association between countries, not a cause; and what it does not tell.]
Answers: Q1 · From: Spearman's rho, `oop_share` and `treatable_rate`, 2023 (`data/analysis/q1_spearman_2023.csv`, `q1_oop_vs_treatable_2023.csv`) · Chart: 2

**Finding 3** · In 2023, across the 27 countries, health expenditure per inhabitant (PPS) and treatable mortality are negatively associated: Spearman rho = −0.791 (n = 27). Expenditure ranges from 1,738 PPS (Romania) to 5,381 PPS (Germany). The five countries with the highest treatable mortality spend between 1,738 and 2,382 PPS per inhabitant; the five with the lowest, between 4,319 and 4,913 PPS.
What it may mean: [TO WRITE BY STUDENT: what the association (rho −0.791, n = 27) may mean, and how it compares with Finding 2 (0.540); no causal claim.]
Answers: Q3 · From: Spearman's rho, `che_pps` and `treatable_rate`, 2023 (`data/analysis/q3_spearman_2023.csv`, `q3_che_vs_treatable_2023.csv`) · Chart: 3

**Finding 4** · The EU-27 treatable mortality rate fell from 103.39 in 2011 to 89.16 in 2019 (−14.23, −13.76%). Its highest value in 2020–2022 was 93.27 in 2021, 4.11 (4.61%) above 2019. In 2023 it was 86.81, 2.35 (2.64%) below 2019. COVID-19 deaths are not counted in this rate.
What it may mean: [TO WRITE BY STUDENT: your reading of the fall before 2019 (−13.76%), the rise to 2021 (+4.61%) and the level in 2023 (−2.64% against 2019), remembering that COVID-19 deaths are counted as preventable, not treatable.]
Answers: Q4 · From: EU27_2020 series 2011–2023 and its changes (`data/analysis/q4_eu27_treatable_2011_2023.csv`, `q4_eu27_treatable_changes.csv`) · Chart: 4

**Finding 5** · 25 of the 27 countries have a lower treatable mortality rate in 2023 than in 2019; 2 have a higher one: Germany (+1.57) and Latvia (+0.86); 0 are equal.
What it may mean: [TO WRITE BY STUDENT: what the 25 lower and 2 higher (DE +1.57, LV +0.86) may mean for Q4.]
Answers: Q4 · From: each country, 2023 against 2019 (`data/analysis/q4_countries_treatable_2019_vs_2023.csv`, `q4_countries_direction_counts.csv`) · Chart: none (the numbers are in the table)

<!-- Sources: docs/analysis_results.md (all values, findings drafts, flags), logs/analysis_output.txt, logs/alt_texts_output.txt and report/figures/final/alt_texts.md (10 of 27 above EU-27; ranges and the five highest/lowest, read from data/analysis by src/alt_texts.py), data/analysis/q4_countries_direction_counts.csv. -->

---

## 6 · Visualisations and story

Two visualization tools are used: matplotlib (charts 1 and 4) and Altair (charts 2 and 3). All four charts were checked in Exercise 11 (contrast, colour-blind simulations, alternative texts).

### Chart 1

**Romania's treatable mortality rate is 3.9 times Luxembourg's**

Image: `report/figures/final/chart1.png` · alternative text: `report/figures/final/alt_texts.md`

Data: Eurostat, `hlth_cd_apr` (reuse authorised provided the source is acknowledged). Chart made with Python, matplotlib 3.11.2.

Answers: Q2 · Romania 199.7 and Luxembourg 51.7 deaths per 100,000 inhabitants under 75 in 2023; EU-27 86.8.

What to see: [TO WRITE BY STUDENT: what the reader should see (the order of the bars, the two coloured bars, the EU-27 line at 86.8 and the 10 countries above it) and how it connects to your question. Numbers: RO 199.7, LU 51.7, ratio 3.9 (3.86), EU-27 86.8.]

Limits: One year (2023) and deaths at ages 0–74 only, age-standardised; the chart does not show the causes of death or how the ranking changed over time.

### Chart 2

**A higher out-of-pocket share is associated with higher treatable mortality (Spearman rho = 0.54)**

Image: `report/figures/final/chart2.png` · alternative text and long description: `report/figures/final/alt_texts.md`

Data: Eurostat, `hlth_cd_apr` and `hlth_sha11_hf` (reuse authorised provided the source is acknowledged). Chart made with Python, Altair 6.4.0 (vl-convert-python 1.9.0.post1).

Answers: Q1 · Spearman rho = 0.54, n = 27; without AT and CY (triangles), 0.56, n = 25.

What to see: [TO WRITE BY STUDENT: what the reader should see in the cloud of points (where the five highest and the five lowest countries lie; AT and CY as triangles) and how it connects to chart 1. Numbers: rho 0.54 (0.540), n = 27; 0.56 (0.557), n = 25; out-of-pocket share 8.8% to 35.5%.]

Limits: An association between 27 countries in one year, not a cause, and it does not hold for the people inside each country. AT and CY have the flag `d` on the out-of-pocket share; FI and MT have provisional values (`p`).

### Chart 3

**Higher health spending per person is associated with lower treatable mortality (Spearman rho = −0.79)**

Image: `report/figures/final/chart3.png` · alternative text and long description: `report/figures/final/alt_texts.md`

Data: Eurostat, `hlth_cd_apr` and `hlth_sha11_hf` (reuse authorised provided the source is acknowledged). Chart made with Python, Altair 6.4.0 (vl-convert-python 1.9.0.post1).

Answers: Q3 · Spearman rho = −0.79, n = 27.

What to see: [TO WRITE BY STUDENT: what the reader should see (the direction of the cloud, the countries with the lowest and highest spending) and how it connects to chart 2. Numbers: rho −0.79 (−0.791), n = 27; spending 1,738 PPS (RO) to 5,381 PPS (DE).]

Limits: An association between 27 countries in one year, not a cause. Spending is in PPS, which removes differences in price levels; FI and MT have provisional values (`p`).

### Chart 4

**EU treatable mortality fell 13.8% in 2011–2019, rose 4.6% by 2021, and in 2023 was 2.6% below 2019**

Image: `report/figures/final/chart4.png` · alternative text: `report/figures/final/alt_texts.md`

Data: Eurostat, `hlth_cd_apr` (reuse authorised provided the source is acknowledged). Chart made with Python, matplotlib 3.11.2.

Answers: Q4 · 103.4 in 2011, 89.2 in 2019, 93.3 in 2021, 86.8 in 2023.

What to see: [TO WRITE BY STUDENT: what the reader should see (the fall to 2019, the rise in the grey COVID-19 band, 2023 below 2019) and how it connects to the previous charts. Numbers: −13.8% (2011–2019), +4.6% (2019–2021), −2.6% (2019–2023); the y axis starts at 80.]

Limits: The EU-27 aggregate only, not each country; COVID-19 deaths are not counted in this rate (from 2020 Eurostat counts them as preventable); only two years after 2021. The y axis starts at 80, as the note under the chart says.

<!-- Sources: logs/charts_output.txt (titles, notes, numbers), src/charts.py source line ("Data: Eurostat (...), free re-use with acknowledgement. Chart made with ..."), logs/third_party_licences.txt (versions), docs/decisions_detail.md D10 (final versions), docs/analysis_results.md (values, flags, limits), report/figures/final/alt_texts.md (ranges, 10 of 27), exercises/04-cleaning-report.md (COVID-19, ages 0-74), exercises/11-accessibility-report.md. -->

---

## 7 · Answer and limits

**Answer, question by question**

- **Q1** In EU countries, where households pay a larger share of health expenditure directly, is treatable mortality also higher?
  [TO WRITE BY STUDENT: the answer in two or three sentences, as an association. Numbers: Spearman rho = 0.540 (n = 27); without AT and CY 0.557 (n = 25); out-of-pocket share 8.8% (LU) to 35.5% (BG); the five countries with the highest treatable mortality have shares between 23.0% and 35.5%, the five with the lowest between 8.8% and 22.1%.]
- **Q2** Which countries have the highest and lowest treatable mortality, and how large is the gap between them?
  [TO WRITE BY STUDENT: the answer. Numbers: highest RO 199.70, lowest LU 51.71 (2023); gap 147.99; ratio 3.86; EU-27 86.81; 10 of 27 countries above the EU-27 rate.]
- **Q3** Is health expenditure per inhabitant (in PPS) associated with lower treatable mortality?
  [TO WRITE BY STUDENT: the answer. Numbers: Spearman rho = −0.791 (n = 27); spending 1,738 PPS (RO) to 5,381 PPS (DE); the five highest-mortality countries spend 1,738–2,382 PPS, the five lowest 4,319–4,913 PPS.]
- **Q4** How did treatable mortality change before COVID, during the COVID years, and after?
  [TO WRITE BY STUDENT: the answer. Numbers: EU-27 103.39 (2011) → 89.16 (2019), −13.76%; highest of 2020–2022: 93.27 (2021), +4.61% against 2019; 86.81 (2023), −2.64% against 2019; 25 of 27 countries lower in 2023 than in 2019, 2 higher (DE +1.57, LV +0.86).]

**Limits**

- The data are at country level: they say nothing about individuals, and an association between countries does not hold for the people inside them.
- n = 27 countries (25 without AT and CY) is small, and a Spearman rho describes an association, not a cause.
- Q1–Q3 use one year (2023). Some 2023 expenditure values are flagged: `d` for AT and CY on the out-of-pocket share, `p` for FI and MT on both expenditure values.
- The rates count only deaths at ages 0–74. From 2020, COVID-19 deaths are counted as preventable, not treatable; that they appear from 2020 was checked for one country (IT).
- Q4 has only two years after the COVID years (2022–2023 in the data; 2023 is the last year).

**What next**

[TO WRITE BY STUDENT: other data or other questions someone could take up next (for example other years, other indicators, or preventable mortality, which is in the same dataset).]

<!-- Sources: docs/research_questions.md (questions, word for word), docs/analysis_results.md (numbers and Limits), report/figures/final/alt_texts.md (ranges and groups of five), exercises/04-cleaning-report.md (ages, COVID-19, IT check, years), data/analysis/q4_countries_direction_counts.csv. -->

---

## 8 · Exercises

| Exercise | Mandatory or optional | Evidence in my repository (link) | Note (optional) |
|---|---|---|---|
| 1 · Your Learning Agreement | mandatory | https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/exercises/01-personal-statement.md | Plan changed on 2026-12-20: AI also used in the Present phase (Appendix A). Places to fill remain (list at the end). |
| 4 · Quality assessment and cleaning of your data | mandatory | https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/exercises/04-cleaning-report.md | The limits of section 2 come from here. |
| 7 · Tests with several tools and libraries | mandatory | https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/exercises/07-log-of-tests.md | Paper sketches, then each chart in matplotlib and Altair. Kept: matplotlib (charts 1, 4), Altair (charts 2, 3). |
| 11 · Accessibility check | mandatory | https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/exercises/11-accessibility-report.md | Charts 1–4: 46 colour pairs (1 fixed, 5 kept with a reason), colour-blind simulations, alternative texts. |

Optional exercises not done (2, 3, 5, 6, 8, 9, 10) have no row.

<!-- Sources: exercises/01-personal-statement.md, exercises/04-cleaning-report.md, exercises/07-log-of-tests.md, exercises/11-accessibility-report.md; the course template (mandatory exercises 1, 4, 7, 11; column names). -->

---

## 9 · Licence of this work

This work is shared with the following licence:

«[TO FILL BY STUDENT: the title chosen for the cover]» by Mohammadreza Sharifkhani is licensed under CC BY 4.0. https://creativecommons.org/licenses/by/4.0/

**Why it is compatible with the licence of my data:** both sources are under the Eurostat copyright notice, which authorises reuse "provided the source is acknowledged" and asks that modified data be stated as modified; CC BY 4.0 keeps that acknowledgement, because every chart's source line names Eurostat and the dataset codes, section 3 cites both datasets by DOI and access date, and the README states that `data/clean` is modified by this project and that Eurostat is not responsible for it. No source needed a written permission.

<!-- Sources: data/raw/MANIFEST.csv and docs/feasibility.md section 4 (Eurostat notice and its conditions), README.md (modified-data statement and disclaimer), src/charts.py and logs/charts_output.txt (source line under every chart), section 3 above. Licence CC BY 4.0 chosen by the student (decision D12). -->

---

## A · Generative AI Usage

The table of `ai-usage/AI_LOG.md`, with the same columns. The full conversations are in `ai-usage/sessions/` (one file per Claude Code session) and at the claude.ai link of row 1.

<!-- BEGIN APPENDIX A (copied from ai-usage/AI_LOG.md by src/fill_report_content.py) -->
| # | Phase and date | Tool, model and purpose | Prompt and iterations | Verification, outcome and reason | Link to the full conversation |
|---|----------------|-------------------------|-----------------------|----------------------------------|-------------------------------|
| 1 | All phases, from 2026-12-19 | Claude Opus 5.5 on claude.ai. Purpose: translating my Persian prompts for Claude Code into English. | One translation for each Claude Code prompt. | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT | https://claude.ai/share/90d092cf-9ef3-4153-8e14-8f423f325d19 |
| 2 | Setup of the repository, 2026-12-19 to 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: setting up the repository and its documentation. | Prompts asked to create and push the repo, copy and adapt the logging hooks and their tests, write CLAUDE.md and decisions D1–D4, build the folder skeleton, virtual environment and requirements.txt, draft this AI log, fix how the hook quotes tool outputs, and draft Exercise 1 (personal statement); then to rebuild the log of session `2da4cc1c` (run from the home folder) and to make the hook replace the home path in all session files. 8 prompts (1 in session `06c4bd98`; prompts 1, 2, 4, 5 and 6 in session `6a093a24`; prompts 1 and 2 in session `efed358c`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_06c4bd98.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_06c4bd98.md), [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md) (prompts 1, 2, 4, 5, 6), [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md) (prompts 1 and 2) |
| 3 | Find, 2026-12-19 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: feasibility check and download of the two Eurostat datasets (`src/feasibility_check.py`, `docs/feasibility.md`, `src/download_eurostat.py`, `data/raw/MANIFEST.csv`). | Prompts asked for small Eurostat API requests to check codes, units, years and the licence; then for the API limits, a download script with a test mode, a manifest with SHA256 and its test, and counts of countries, years, empty values and flags. 2 prompts (prompts 3 and 7 in session `6a093a24`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT · Reason: Restricted use, because the AI saw at most 5 rows of the data. Reason for choosing AI: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md) (prompts 3 and 7) |
| 4 | Clean, 2026-12-19 to 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: inspecting the raw data, drafting the cleaning plan and writing the cleaning script of Exercise 4 (`src/inspect_raw.py`, `src/clean.py`, `tests/test_clean.py`, `exercises/04-cleaning-report.md`). | Prompts asked for counts of empty cells, 2023 coverage, flag positions, minimum and maximum, the TRT + PRVT = TOTAL check, duplicates and 5 random rows, then a cleaning plan based only on that output; then for zero and label checks, the COVID-19 and age definitions from the Eurostat metadata, and the plan rewritten in the course's three-column checklist format; then for a cleaning script that saves a new version after each step, its tests, and the cleaning log, before/after counts and limits of the report. 3 prompts (prompts 8 and 9 in session `6a093a24`; prompt 1 in session `2da4cc1c`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT · Reason: Restricted use, because the AI saw rows of the data. Reason for choosing AI: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-19_6a093a24.md) (prompts 8 and 9), [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_2da4cc1c.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_2da4cc1c.md) (prompt 1) |
| 5 | Analyze, 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: merging the two datasets and computing the numbers for Q1 to Q4 (`src/analysis.py`, `tests/test_analysis.py`, `data/analysis/`, `docs/analysis_results.md`). | The prompt asked for a country-year table of the 27 countries for 2014–2023 with a match report, the 2023 ranking and gap (Q2), Spearman correlations with n (Q1 with and without AT and CY; Q3), the EU27_2020 changes 2011–2023 and the count of countries lower or higher in 2023 than in 2019 (Q4), one table per question, tests, and a results draft with numbers only, without interpretation. 1 prompt (prompt 3 in session `efed358c`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT · Reason: the AI wrote and ran the analysis code; Restricted use, because the AI saw the data in the output tables. Reason for choosing AI: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md) (prompt 3) |
| 6 | Visualize, 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: writing the chart code in matplotlib and Altair, and the accessibility checks and alternative texts of Exercise 11 (`src/charts.py`, `report/figures/tests/`, `report/figures/final/`, `report/figures/data/`, `exercises/07-log-of-tests.md`; `src/contrast.py`, `src/colourblind.py`, `src/alt_texts.py`, `exercises/11-accessibility/`, `exercises/11-accessibility-report.md`). | The prompt asked to copy and read my paper sketches, list where they differ from my written chart descriptions, install Altair and vl-convert-python, draw the four charts (Q1–Q4) with both libraries following the sketches, run the script, and write the log of tests. Claude asked back two choices from the sketches (labels on every bar and point, title ratio 3.9); I answered both in the same prompt. The second prompt gave my choice of the final versions (chart 1 matplotlib, charts 2–3 Altair, chart 4 matplotlib for now) and asked for fixes: rho once, a country-code note, the EU line behind the bar values, no overlapping or doubled labels in matplotlib (checked with code), a chart 4 test with the y axis from 80; then copying the finals to `report/figures/final/` and updating the log of tests and D10. The third prompt gave my final choice for chart 4 (y axis from 80) and asked for the Exercise 11 checks with code: WCAG contrast of every colour pair, colour-blind simulations with colorspacious, alternative texts and long descriptions with numbers from `data/analysis`, a fix for any failing pair, and the accessibility report. 3 prompts (prompts 4, 5 and 6 in session `efed358c`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT · Reason: the AI wrote and ran the chart code and looked at the images; Restricted use, because the AI saw the data in the charts. Reason for choosing AI: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md) (prompts 4, 5 and 6) |
| 7 | Present, 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: collecting the text of the report from the repository files and building the slides and the PDF; interpretive parts left for the student (`docs/report_content.md`, `src/build_report.py`, `src/check_report.py`, `report/project_work_draft.pptx`, `report/project_work_draft.pdf`; also `src/build_accessibility_report.py`, `src/trace_number.py`, `src/third_party_licences.py`, `src/fill_report_content.py`). | The prompt asked to move the builder of the Exercise 11 report into the repo and check that its output is unchanged; to read the course template and the professor's example (for the form only); and to write the text of every section of the PDF in the template's order, with every number and fact taken from the repository, a comment with the source files under each section, [TO WRITE BY STUDENT] labels for the interpretive parts, and a list of every place still to be written or filled. I stopped the first run with a short message and sent a corrected version of the prompt (the newest template file, the example PDF, the new column name of section 8). The next prompt asked to build the slides and the draft PDF on the course template from that text with python-pptx and LibreOffice (tagged PDF, alternative texts in the images, DRAFT labels on the open places, a private copy with Student ID and e-mail that I make myself), to look at every page, and to check the template's final checklist with code; the run stopped at a usage limit and I asked it to continue. 4 prompts (prompts 7, 8, 9 and 10 in session `efed358c`). | Verification: TO FILL BY STUDENT · Outcome: TO FILL BY STUDENT · Reason: the AI collected the text from the repository files; the interpretation is left to me. Reason for choosing AI: TO FILL BY STUDENT | [`ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/sessions/Mohammadreza_Sharifkhani/2026-12-20_efed358c.md) (prompts 7, 8, 9 and 10) |
<!-- END APPENDIX A -->

<!-- Sources: ai-usage/AI_LOG.md (the table, unchanged except that relative links are written as full GitHub links so that they open from the PDF). -->

---

## Places still to write or fill in the repository

The list is made by `python src/fill_report_content.py`, which searches the repository for the labels TO WRITE BY STUDENT, TO FILL, TO DECIDE BY STUDENT and ADDED ONLY IN THE UPLOADED COPY, and for unticked boxes (`- [ ]`) in the exercises. The session logs in `ai-usage/sessions/` are not searched: they quote the prompts.

<!-- BEGIN OPEN PLACES (made by src/fill_report_content.py) -->
42 lines in 5 files.

Appendix A of `docs/report_content.md` is a copy of the table in `ai-usage/AI_LOG.md`: fill the places in `AI_LOG.md` and run `python src/fill_report_content.py` again.

- [`docs/decisions_detail.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/docs/decisions_detail.md): 2
  - line 168 (TO WRITE BY STUDENT): - **Rejected options:** [TO WRITE BY STUDENT: the other Creative Commons licences you considered, if any, and why you did not choose them.]
  - line 175 (TO WRITE BY STUDENT): - **Rejected options:** filling the template by hand (the text and the PDF would drift apart); copying the template into the repository (it is the course's file…
- [`docs/report_content.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/docs/report_content.md): 18
  - line 22 (ADDED ONLY IN THE UPLOADED COPY): - Student ID: [ADDED ONLY IN THE UPLOADED COPY]
  - line 23 (ADDED ONLY IN THE UPLOADED COPY): - E-mail address: [ADDED ONLY IN THE UPLOADED COPY]
  - line 51 (TO WRITE BY STUDENT): [TO WRITE BY STUDENT: two or three lines on why these questions matter and for whom (your audience). Useful facts from the repository: Eurostat describes the mo…
  - line 151 (TO WRITE BY STUDENT): What it may mean: [TO WRITE BY STUDENT: your reading of the gap of 147.99 and the ratio 3.86, and of which countries are at the top and the bottom. No causal cl…
  - line 155 (TO WRITE BY STUDENT): What it may mean: [TO WRITE BY STUDENT: what the association (rho 0.540, n = 27; 0.557 without AT and CY) may mean, as an association between countries, not a c…
  - line 159 (TO WRITE BY STUDENT): What it may mean: [TO WRITE BY STUDENT: what the association (rho −0.791, n = 27) may mean, and how it compares with Finding 2 (0.540); no causal claim.]
  - line 163 (TO WRITE BY STUDENT): What it may mean: [TO WRITE BY STUDENT: your reading of the fall before 2019 (−13.76%), the rise to 2021 (+4.61%) and the level in 2023 (−2.64% against 2019), r…
  - line 167 (TO WRITE BY STUDENT): What it may mean: [TO WRITE BY STUDENT: what the 25 lower and 2 higher (DE +1.57, LV +0.86) may mean for Q4.]
  - line 188 (TO WRITE BY STUDENT): What to see: [TO WRITE BY STUDENT: what the reader should see (the order of the bars, the two coloured bars, the EU-27 line at 86.8 and the 10 countries above i…
  - line 202 (TO WRITE BY STUDENT): What to see: [TO WRITE BY STUDENT: what the reader should see in the cloud of points (where the five highest and the five lowest countries lie; AT and CY as tri…
  - line 216 (TO WRITE BY STUDENT): What to see: [TO WRITE BY STUDENT: what the reader should see (the direction of the cloud, the countries with the lowest and highest spending) and how it connec…
  - line 230 (TO WRITE BY STUDENT): What to see: [TO WRITE BY STUDENT: what the reader should see (the fall to 2019, the rise in the grey COVID-19 band, 2023 below 2019) and how it connects to the…
  - line 243 (TO WRITE BY STUDENT): [TO WRITE BY STUDENT: the answer in two or three sentences, as an association. Numbers: Spearman rho = 0.540 (n = 27); without AT and CY 0.557 (n = 25); out-of-…
  - line 245 (TO WRITE BY STUDENT): [TO WRITE BY STUDENT: the answer. Numbers: highest RO 199.70, lowest LU 51.71 (2023); gap 147.99; ratio 3.86; EU-27 86.81; 10 of 27 countries above the EU-27 ra…
  - line 247 (TO WRITE BY STUDENT): [TO WRITE BY STUDENT: the answer. Numbers: Spearman rho = −0.791 (n = 27); spending 1,738 PPS (RO) to 5,381 PPS (DE); the five highest-mortality countries spend…
  - line 249 (TO WRITE BY STUDENT): [TO WRITE BY STUDENT: the answer. Numbers: EU-27 103.39 (2011) → 89.16 (2019), −13.76%; highest of 2020–2022: 93.27 (2021), +4.61% against 2019; 86.81 (2023), −…
  - line 261 (TO WRITE BY STUDENT): [TO WRITE BY STUDENT: other data or other questions someone could take up next (for example other years, other indicators, or preventable mortality, which is in…
  - line 286 (TO FILL): «[TO FILL BY STUDENT: the title chosen for the cover]» by Mohammadreza Sharifkhani is licensed under CC BY 4.0. https://creativecommons.org/licenses/by/4.0/
- [`exercises/01-personal-statement.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/exercises/01-personal-statement.md): 11
  - line 5 (unticked box): - [ ] I have read the fixed rules of the Learning Agreement.
  - line 6 (unticked box): - [ ] I have read the levels of use (Encouraged, Allowed, Restricted) for each phase: Find, Clean, Analyze, Visualize, Present.
  - line 12 (TO FILL): | Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Find | Querying the Eurostat API, checking the structure and the licence of the datasets | TO FILL: l…
  - line 13 (TO FILL): | Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Clean | Writing and running the cleaning scripts and the cleaning report | TO FILL: level from the Le…
  - line 14 (TO FILL): | Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Analyze | Writing the code that merges the datasets and computes the numbers | TO FILL: level from th…
  - line 15 (TO FILL): | Claude Code (model Claude Opus 5.5, `claude-opus-5-5`) | Visualize | Writing the code of the charts | TO FILL: level from the Learning Agreement |
  - line 16 (TO FILL): | Claude Opus 5.5 on claude.ai | All phases | Translating my prompts from Persian into English | TO FILL: level from the Learning Agreement |
  - line 30 (unticked box): - [ ] I will declare every use of AI in the Generative AI Usage appendix of my project work.
  - line 31 (unticked box): - [ ] I understand that the appendix is mandatory, even if I use no generative AI.
  - line 32 (unticked box): - [ ] I understand that the Learning Agreement may be revised during the course.
  - line 42 (TO FILL): - Version of the Learning Agreement that I read: TO FILL BY STUDENT
- [`exercises/11-accessibility-report.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/exercises/11-accessibility-report.md): 4
  - line 42 (TO FILL): Manual check with a contrast checker (tool, pairs checked, result): TO FILL BY STUDENT
  - line 103 (TO FILL): Manual check with a contrast checker (tool, pairs checked, result): TO FILL BY STUDENT
  - line 156 (TO FILL): Manual check with a contrast checker (tool, pairs checked, result): TO FILL BY STUDENT
  - line 204 (TO FILL): Manual check with a contrast checker (tool, pairs checked, result): TO FILL BY STUDENT
- [`ai-usage/AI_LOG.md`](https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/ai-usage/AI_LOG.md): 7
  - line 12 (TO FILL): | 1 | All phases, from 2026-12-19 | Claude Opus 5.5 on claude.ai. Purpose: translating my Persian prompts for Claude Code into English. | One translation for ea…
  - line 13 (TO FILL): | 2 | Setup of the repository, 2026-12-19 to 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: setting up the repository and its documenta…
  - line 14 (TO FILL): | 3 | Find, 2026-12-19 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: feasibility check and download of the two Eurostat datasets (`src/feasibilit…
  - line 15 (TO FILL): | 4 | Clean, 2026-12-19 to 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: inspecting the raw data, drafting the cleaning plan and writi…
  - line 16 (TO FILL): | 5 | Analyze, 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: merging the two datasets and computing the numbers for Q1 to Q4 (`src/ana…
  - line 17 (TO FILL): | 6 | Visualize, 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: writing the chart code in matplotlib and Altair, and the accessibility …
  - line 18 (TO FILL, TO WRITE BY STUDENT): | 7 | Present, 2026-12-20 | Claude Code, Claude Opus 5.5 (`claude-opus-5-5`). Purpose: collecting the text of the report from the repository files and building …
<!-- END OPEN PLACES -->
