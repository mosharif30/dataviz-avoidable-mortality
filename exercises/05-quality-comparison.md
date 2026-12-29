# Exercise 5 · How the publishers of my data judge its quality

Data Visualization 2026/27 · Mohammadreza Sharifkhani · 2026-12-28

This project uses two Eurostat datasets: `hlth_cd_apr` (treatable and preventable mortality) and `hlth_sha11_hf` (health care expenditure by financing scheme). For each one, Eurostat publishes a reference metadata page that judges the quality of the data, criterion by criterion. This document compares the two pages. Claude Code opened and read both in full on 2026-12-28. Words in quotation marks are copied from the pages; the rest is a summary. Numbers in brackets, such as (13.1), are the section numbers of each page.

## 1. Set A: causes of death

- **Published by:** Eurostat, unit F5 "Education, health and social protection" (1.1, 1.2).
- **Where:** "Causes of death (hlth_cdeath)", <https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm>, last updated on 13 March 2026 (2.3).
- **For which data:** all of Eurostat's causes of death statistics, including the tables on treatable and preventable mortality (3.4), from which `hlth_cd_apr` comes.
- **Format:** Single Integrated Metadata Structure (SIMS), which splits the criteria into detailed points, for example coverage error (13.3.1).

What it checks, and how:

- **Relevance (12):** a web survey of users (34 responses) and satisfaction surveys in 2019, 2022 and 2024. In 2024, 28.7% of the respondents on health statistics answered "Very good" and 38.1% "Good". Completeness is checked against the variables that the regulation requires.
- **Accuracy (13):** judged as a whole: "The overall accuracy of the causes of death statistics is good." The reason given is the source: death certificates, which are compulsory in all the countries. Sampling error does not apply. Coverage is checked country by country; only Iceland and Serbia do not report non-residents.
- **Timeliness and punctuality (14):** countries have 24 months after the end of the year, with a voluntary deadline at 18 months. A table shows which countries met each deadline for 2023.
- **Comparability (15.1, 15.2):** "Comparability is good as countries are using the same standards and definitions." Over time, the page names a break in 2011 and changes in the Netherlands (2013) and Sweden (2015).
- **Coherence (15.3, 15.4):** the total number of deaths equals the number in the demographic statistics for most of the countries. Two datasets on neonatal deaths are checked against each other.
- **Validation (18.4):** automatic checks of each file, for example of cause of death against sex and against age. "only datasets free of errors are validated and published."

## 2. Set B: health care expenditure

- **Published by:** Eurostat, unit F5 "Education, health and social protection" (1.1, 1.2). The data are collected in agreement with the WHO and the OECD (6.2).
- **Where:** "Health care expenditure (SHA 2011) (hlth_sha11)", <https://ec.europa.eu/eurostat/cache/metadata/en/hlth_sha11_esms.htm>, last updated on 30 November 2026 (2.3).
- **For which data:** all tables of the System of Health Accounts 2011 (SHA 2011), including expenditure by financing scheme (3.4), from which `hlth_sha11_hf` comes.
- **Format:** Euro SDMX Metadata Structure (ESMS), with the same main criteria and fewer detailed points.

What it checks, and how:

- **Relevance (12):** described by use, for example in the OECD's "Health at a Glance: Europe". User satisfaction: "Not available."
- **Accuracy (13):** no overall mark. It "depends on the accuracy of the data received from the countries", and coverage is named as "the main possible source of errors". The details are in one annex per country.
- **Timeliness and punctuality (14):** the data for year N are due by 30 April of year N+2. "Nearly all countries" meet the legal deadlines; no country is named.
- **Comparability (15.1, 15.2):** based on the common definitions of SHA 2011. Over time the page is careful: "data can be comparable over time", but this is "difficult to determine" for countries with short time series.
- **Coherence (15.4):** consistency between and within tables, negative or unusual values, growth against the previous year, and the size of revisions.
- **Validation (18.4):** done together with the OECD and the WHO: subtotals against totals, the same item across tables, and the plausibility of values against the metadata and, if possible, other countries.

## 3. Comparison

| Criterion | Set A: causes of death | Set B: health care expenditure |
|---|---|---|
| Data source | One main source: death certificates (18.1) | Many sources, different by country: surveys, registers, national accounts (18.1) |
| Relevance | Measured with user surveys (12.1, 12.2) | Described by use; no satisfaction data (12.1, 12.2) |
| Accuracy | Overall judgement: "good" (13.1) | No overall judgement; depends on each country (13.1) |
| Main weak point named | A few cases with unknown residence, age or sex (13.1) | Coverage (13.1) |
| Deadline for countries | 24 months after the year; voluntary 18 months (14.2) | 30 April of year N+2, about 16 months after the year (14.1) |
| Punctuality | Table by country for 2023 (14.2) | "Nearly all countries", no names (14.2) |
| Comparability between countries | "good" (15.1) | Based on common definitions (15.1); different sources may affect it (18.1) |
| Comparability over time | From 2011 onwards; breaks named on the page (15.2) | Possible; country details in the annexes (15.2) |
| Coherence and validation | Automatic checks of codes, age and sex; comparison with demographic statistics (15.3, 18.4) | Checks of totals, growth and revisions, with OECD and WHO (15.4, 18.4) |
| Missing data | Eurostat does not impute (18.5) | Data are published when "sufficiently complete" (17.2) |
| Where the country details are | National metadata, linked from the page | One annex per country and national quality reports (10.6) |

**In short:** the two pages use the same main criteria, so they can be compared line by line. Set A gives judgements and names countries on the page itself. Set B explains the method and leaves most country details to the annexes.

## 4. Your choice

**Which set fits my data and my question better, and why:** I choose the mortality page, because it shows better results for data quality (for example, an overall accuracy of "good") and it examines precisely the quality of its own data. Most of my questions are also about these data.

### Limits stated in the documents that are not in the Limits section of Exercise 4

From set A (mortality):

- The definition of usual residence "may differ for a few countries" (3.4). `hlth_cd_apr` counts residents.
- Deaths of residents abroad are added from the reports of the other countries (3.6), so they depend on those reports.
- In a few cases the residence, age or sex of the deceased person is unknown (13.1).
- Causes of death are coded by hand in some cases and with IT tools in others (18.3).
- Some countries report other breaks only in their national metadata (15.2). These national pages were not read for this exercise.

From set B (expenditure):

- National sources differ in their first purpose and in coverage; this "may influence the comparability of results" (18.1).
- In most countries, health care provided to foreigners cannot be separated and is included (3.5).
- For countries with short time series, comparability over time is "difficult to determine" (15.2).
- Capital investment is not included in health care expenditure (3.1).
- The PPS values use the price level of "actual individual consumption", not of health care alone (4).
- The indicators per inhabitant are recalculated each January (9). The data of this project were downloaded on 2026-12-19, so later values may differ.

### Points of Exercise 4 that the documents confirm

Exercise 4 took its points on method changes from these same two pages. For those points, "confirm" means that the pages were read again and still say the same; it is not a second, independent source.

- Mortality is comparable from 2011 onwards, with a break in the Netherlands in 2013 and a small change in Sweden in 2015 (set A, 15.2.1).
- The list of treatable and preventable causes was revised in 2018 and 2019 (set A, 3.4), and the codes for COVID-19 were added in 2020 (set A, 3.2).
- Expenditure data are mandatory only from 2014; earlier years are voluntary and not complete (set B, 3.8). This agrees with the 70 empty cells, all in 2011–2013.
- EU totals of expenditure exist only from 2014 (set B, 4), as in the data.
- Published values can be revised later (set A, 17.2; set B, 17.1), as Exercise 4 says for the provisional values.
- The details behind country differences in expenditure are in the annexes (set B, 15.2). Exercise 4 could not read them for Austria and Cyprus.

## 5. Sources

1. Eurostat, "Causes of death (hlth_cdeath)", reference metadata, updated 13 March 2026: <https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm>, accessed 2026-12-28.
2. Eurostat, "Health care expenditure (SHA 2011) (hlth_sha11)", reference metadata, updated 30 November 2026: <https://ec.europa.eu/eurostat/cache/metadata/en/hlth_sha11_esms.htm>, accessed 2026-12-28.
3. Exercise 4 of this project, section "Limits of your data": [04-cleaning-report.md](04-cleaning-report.md).

Both pages link to more documents (a manual, national quality reports, annexes). They were not read for this exercise and are not used here. Claude Code found and summarised the two pages; this is declared in [the AI log](../ai-usage/AI_LOG.md).
