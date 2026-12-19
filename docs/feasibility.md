# Feasibility study: Eurostat datasets

- **Date:** 2026-12-19
- **Script:** `src/feasibility_check.py` (run from the repo root with `.venv/bin/python src/feasibility_check.py`)
- **Full output of the run:** `logs/feasibility_check_output.txt`, also copied unchanged in the [Appendix](#appendix-full-output-of-the-run) below.
- **Nothing was saved in `data/raw` or `data/clean`.** The script only prints.

Every fact below comes from that output, except where it is labelled **Assumption** or where it cites the license page (section 4), which was read separately.

## 1. Requests sent

Eight requests, sent one at a time with a 1-second pause and a 2 MB size cap. The largest response was 255,104 bytes (a metadata HTML page). The largest data response was 211,497 bytes.

| # | Purpose | URL |
|---|---------|-----|
| 1 | `hlth_cd_apr`, IT + DE, 2019 onwards | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_cd_apr?format=JSON&lang=EN&geo=IT&geo=DE&sinceTimePeriod=2019 |
| 2 | `hlth_cd_apr`, structure only (SDMX content constraint) | https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/contentconstraint/ESTAT/HLTH_CD_APR |
| 3 | `hlth_cd_apr`, metadata page (ESMS link from the dataset) | https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm |
| 4 | `hlth_sha11_hf`, IT + DE, 2019 onwards | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_sha11_hf?format=JSON&lang=EN&geo=IT&geo=DE&sinceTimePeriod=2019 |
| 5 | `hlth_sha11_hf`, structure only (SDMX content constraint) | https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/contentconstraint/ESTAT/HLTH_SHA11_HF |
| 6 | `hlth_sha11_hf`, metadata page (ESMS link from the dataset) | https://ec.europa.eu/eurostat/cache/metadata/en/hlth_sha11_esms.htm |
| 7 | `hlth_cd_apr`, EU27, 2019 onwards, one series per mortality type | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_cd_apr?format=JSON&lang=EN&geo=BE&geo=BG&geo=CZ&geo=DK&geo=DE&geo=EE&geo=IE&geo=EL&geo=ES&geo=FR&geo=HR&geo=IT&geo=CY&geo=LV&geo=LT&geo=LU&geo=HU&geo=MT&geo=NL&geo=AT&geo=PL&geo=PT&geo=RO&geo=SI&geo=SK&geo=FI&geo=SE&sinceTimePeriod=2019&mortalit=TRT&mortalit=PRVT&sex=T&icd10=TOTAL&unit=RT |
| 8 | `hlth_sha11_hf`, EU27, 2019 onwards, total and out-of-pocket | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_sha11_hf?format=JSON&lang=EN&geo=BE&geo=BG&geo=CZ&geo=DK&geo=DE&geo=EE&geo=IE&geo=EL&geo=ES&geo=FR&geo=HR&geo=IT&geo=CY&geo=LV&geo=LT&geo=LU&geo=HU&geo=MT&geo=NL&geo=AT&geo=PL&geo=PT&geo=RO&geo=SI&geo=SK&geo=FI&geo=SE&sinceTimePeriod=2019&icha11_hf=TOT_HF&icha11_hf=HF3&unit=PPS_HAB&unit=PC_CHE |

The SDMX content constraint (requests 2 and 5) is the API's structure-only endpoint. It returns, without any data, the codes that actually have data for each dimension, including the full list of countries and years (about 5 KB per dataset).

## 2. What the datasets contain

### `hlth_cd_apr`

| Item | From the output |
|------|-----------------|
| Title | Treatable and preventable mortality of residents by cause and sex |
| Last update | 2026-03-17 (data); structure 2026-03-13 |
| Observations in the whole dataset | 560,936 (`OBS_COUNT`) |
| Years | 2011 to 2023 (13 years) |
| Dimensions | `freq` (1: A), `mortalit` (3), `sex` (3), `icd10` (98), `unit` (2), `geo` (38), `time` (13) |
| `mortalit` | `TOTAL` Total, `PRVT` Preventable mortality, `TRT` Treatable mortality |
| `sex` | `T` Total, `M` Males, `F` Females |
| `unit` | `NR` Number, `RT` Rate |
| `icd10` | 98 cause-of-death codes, from `TOTAL` to `Y70-Y82` (first 30 with labels in the appendix) |
| `geo` | EU27_2020, EU28, the 27 EU countries, IS, LI, NO, CH, UK, MD, GE, RS, TR |
| Flags seen | `m` = "missing value; data cannot exist" (5,380 cells in the IT+DE request). No flags on any value in the EU27 request (request 7). |

### `hlth_sha11_hf`

| Item | From the output |
|------|-----------------|
| Title | Health care expenditure by financing scheme |
| Last update | 2026-11-04 (data); structure 2026-07-03 |
| Observations in the whole dataset | 109,276 (`OBS_COUNT`) |
| Years | 1992 to 2025 (34 years) |
| Dimensions | `freq` (1: A), `unit` (14), `icha11_hf` (16), `geo` (44), `time` (34) |
| `unit` | MIO_EUR, MEUR_KP15, MEUR_KP10, EUR_HAB, EUR_HAB_KP15, EUR_HAB_KP10, MIO_NAC, MNAC_KP15, MNAC_KP10, NAC_HAB, MIO_PPS, PPS_HAB, PC_GDP, PC_CHE (labels in the appendix) |
| `icha11_hf` | TOT_HF, HF1, HF11, HF12_13, HF121, HF122, HF13, HF2, HF21, HF22, HF23, HF3, HF31, HF32, HF4, HF_UNK (labels in the appendix) |
| `geo` | EU27_2020, EU28, EU27_2007, EU15, EA21, EA20, EA19, the 27 EU countries, IS, LI, NO, CH, UK, BA, ME, MD, GE, RS |
| Flags seen | `p` = provisional (171 cells for IT+DE). In the EU27 request: `p` provisional (74), `d` "definition differs (see metadata)" (18), `b` "break in time series" (6). |

Other flags, such as `e`, did not appear in any response. The flag labels come from the API response itself (`extension.status.label`).

### Sample rows (at most 5 per dataset)

```
hlth_cd_apr
{'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2019'} value=178810 flag=''
{'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2020'} value=187391 flag=''
{'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2021'} value=203330 flag=''
{'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2022'} value=203587 flag=''
{'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2023'} value=199161 flag=''

hlth_sha11_hf
{'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2019'} value=403968.0 flag=''
{'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2020'} value=430011.0 flag=''
{'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2021'} value=467840.0 flag=''
{'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2022'} value=490733.0 flag=''
{'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2023'} value=490981.0 flag=''
```

## 3. Answers to the questions

**Q1. In `hlth_cd_apr`, are treatable and preventable mortality given separately? With what code?**
Yes. The dimension `mortalit` has `TRT` (Treatable mortality) and `PRVT` (Preventable mortality), plus `TOTAL`.

**Q2. Is there an age-standardised rate per 100,000 people? With what code?**
Yes: `unit=RT`. The API labels `RT` only as "Rate", so the evidence comes from two texts printed by the script:
- The dataset description says "Total number of deaths or rate of deaths from treatable or preventable causes for 100 000 inhabitants".
- The dataset's metadata page (`hlth_cdeath_sims.htm`) says that the public health theme tables include "treatable and preventable mortality", and that "Data in the public health theme tables are disseminated for absolute numbers (NR) and standardized death rates (RT)". It also says that the direct method of standardisation is used.

**Assumption:** Treatable and preventable mortality only counts deaths under age 75. The output states the age-75 limit only for the potential-years-of-life-lost table, not for `hlth_cd_apr` itself. This must be checked in the annex "Specifications of public theme tables" before it is written in the report.

**Q3. In `hlth_sha11_hf`, the codes for total expenditure and household out-of-pocket payments, and the units.**
- Total expenditure: `icha11_hf=TOT_HF` ("All financing schemes").
- Household out-of-pocket payments: `icha11_hf=HF3` ("Household out-of-pocket payment"). It splits into `HF31` and `HF32`.
- Percentage of current health expenditure: available, `unit=PC_CHE` ("Percentual share of total current health expenditure (CHE)").
- Expenditure per inhabitant in PPS: available, `unit=PPS_HAB` ("Purchasing power standard (PPS) per inhabitant").

**Q4. Latest year that both datasets have for most of the 27 EU countries.**
**2023.** Requests 7 and 8 asked for the EU27 from 2019 onwards:
- `hlth_cd_apr` (`TRT` and `PRVT`, `sex=T`, `icd10=TOTAL`, `unit=RT`): all 27 countries in every year 2019 to 2023; the dataset ends in 2023.
- `hlth_sha11_hf`: `TOT_HF` and `HF3` in `PPS_HAB` and `PC_CHE` have all 27 countries in every year 2019 to 2024. For 2025, `PC_CHE` has 15 of 27 countries and `PPS_HAB` has 0 of 27.

So 2023 is the latest year with data for all 27 countries in both datasets. Expenditure alone reaches 2024 for all 27.

## 4. License and data reuse

**Official page:** [Copyright notice and free re-use of data](https://ec.europa.eu/eurostat/help/copyright-notice) (https://ec.europa.eu/eurostat/help/copyright-notice), read on 2026-12-19. The other address from the search, `https://ec.europa.eu/eurostat/about/policies/copyright`, redirected to an EU Login page, so it was not used.

The one verbatim quote:

> "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged."

Summary of the rest of the page:
- **Reuse:** allowed, both commercial and non-commercial, if the source is acknowledged. No written licence or special procedure is needed. The editorial content of the website is under Creative Commons Attribution 4.0 (CC BY 4.0).
- **Modification:** allowed, but when data or text is modified, this must be stated clearly to the end user, and a disclaimer that Eurostat is not responsible must be included.
- **Redistribution:** the page does not use the word "redistribute" for data. The permission is for "reuse", with the conditions above. Logos and trademarks may only be redistributed as part of an unchanged Eurostat publication.
- **Exceptions (commercial reuse only):** data from sources other than Eurostat, and data for countries outside the EU, EFTA and the official acceding and candidate countries. Non-commercial reuse of this data is "possible without restriction". Both datasets include at least one such country: UK (it is not in the EU, EFTA or the candidate countries).
- **Citing a dataset:** "Source: [DOI of the Eurostat dataset], [access date]". A customised dataset is cited with its datacode link and the access date.
- **Legal basis:** Commission Decision of 12 December 2011 on reuse, and the ESS policy of February 2013 to provide statistics free of charge.

**Assumption:** This project is non-commercial (a university course project), so the commercial-reuse exceptions do not apply to it.

**Assumption:** Committing the data to a public GitHub repo counts as "reuse" under the conditions above. The page does not address public repositories specifically.

**Not yet checked:** the Eurostat API's own usage rules (rate limits, request size). These requests were small and sent one at a time.

## 5. Recommendation for D2 (not final)

Decision D2 is **not** finalised here. Recommendation: **finalise D2 (commit `data/raw` and `data/clean`)**, because the license page allows reuse for non-commercial and commercial purposes with acknowledgement, and allows modified data if this is stated. The conditions would be:

1. The README and the report cite both datasets in Eurostat's format: DOI and access date.
2. `data/clean` is described as modified by this project (filtered and reshaped), with a short disclaimer that Eurostat is not responsible for the modified data.
3. Before the full download, check its size and ask first. `hlth_cd_apr` has 560,936 observations in total, most of them from the 98 `icd10` causes. **Assumption:** the project only needs `icd10=TOTAL`, which would make the download much smaller. This should be decided before downloading.

---

## Appendix: full output of the run

This is the content of `logs/feasibility_check_output.txt`, unchanged.

```text
==============================================================================
DATASET hlth_cd_apr
==============================================================================

-- 1. Small data request (JSON-stat) --
REQUEST: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_cd_apr?format=JSON&lang=EN&geo=IT&geo=DE&sinceTimePeriod=2019
  status 200, 211497 bytes
Title: Treatable and preventable mortality of residents by cause and sex
Last update (updated): 2026-03-17T23:00:00+0100
Last data update (UPDATE_DATA): 2026-03-17T23:00:00+0100
Last structure update (UPDATE_STRUCTURE): 2026-03-13T11:00:00+0100
Total observations in the whole dataset (OBS_COUNT): 560936
First year overall (OBS_PERIOD_OVERALL_OLDEST): 2011
Last year overall (OBS_PERIOD_OVERALL_LATEST): 2023
Metadata page (ESMS_HTML): https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm
Description: Total number of deaths or rate of deaths from treatable or preventable causes for 100 000 inhabitants, by the country of residence, by cause and by sex. Causes of death coded by the state according to the 10th edition of the International Statistical Classification of Diseases and Related Health Problems (ICD-10).
Dimensions (order): ['freq', 'mortalit', 'sex', 'icd10', 'unit', 'geo', 'time'], sizes in this response: [1, 3, 3, 98, 2, 2, 5]
Non-missing values in this response: 12260

Dimensions and codes in this response:
  [freq] Time frequency: 1 codes
      A: Annual
  [mortalit] Type of mortality: 3 codes
      TOTAL: Total
      PRVT: Preventable mortality
      TRT: Treatable mortality
  [sex] Sex: 3 codes
      T: Total
      M: Males
      F: Females
  [icd10] International Statistical Classification of Diseases and Related Health Problems (ICD-10): 98 codes (showing first 30)
      TOTAL: Total
      A15-A19_B90_J65: Tuberculosis (incl. sequelae of tuberculosis)
      A00-A09: Intestinal infectious diseases
      A33: Tetanus neonatorum
      A34: Obstetrical tetanus
      A35-A36_A80: Diphtheria, tetanus, poliomyelitis
      A37: Whooping cough
      A38: Scarlet fever
      A39: Meningococcal infection
      A403_A413: Sepsis due to streptococcus pneumoniae and sepsis due to hemophilus influenzae
      SEPSIS: Sepsis (A40 (excl. A403), A41 (excl. A413))
      A46_L03: Cellulitis
      A481: Legionnaires disease
      A491: Streptococcal and enterococcal infection, unspecified site
      A492: Haemophilus influenzae infections, unspecified site
      A50-A60_A63-A64: Sexually transmitted infections (except HIV/AIDS)
      B01: Varicella [chickenpox]
      B05: Measles
      B06: Rubella
      B15-B19: Viral hepatitis
      B20-B24: Human immunodeficiency virus [HIV] disease
      B50-B54: Malaria
      C00-C14: Malignant neoplasm of lip, oral cavity, pharynx
      C15: Malignant neoplasm of oesophagus
      C16: Malignant neoplasm of stomach
      C18-C21: Malignant neoplasm of colon, rectosigmoid junction, rectum, anus and anal canal
      C22: Malignant neoplasm of liver and intrahepatic bile ducts
      C33_C34: Malignant neoplasm of trachea, bronchus and lung
      C43: Malignant melanoma of skin
      C45: Mesothelioma
  [unit] Unit of measure: 2 codes
      NR: Number
      RT: Rate
  [geo] Geopolitical entity (reporting): 2 codes
      DE: Germany
      IT: Italy
  [time] Time: 5 codes
      2019: 2019
      2020: 2020
      2021: 2021
      2022: 2022
      2023: 2023

Flags in this response (flag: label, count of cells):
  'm': missing value; data cannot exist, 5380

Sample rows (first 5 non-missing values):
  {'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2019'} value=178810 flag=''
  {'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2020'} value=187391 flag=''
  {'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2021'} value=203330 flag=''
  {'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2022'} value=203587 flag=''
  {'freq': 'A', 'mortalit': 'TOTAL', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'NR', 'geo': 'DE', 'time': '2023'} value=199161 flag=''

-- 2. Structure only: SDMX content constraint (codes that have data) --
REQUEST: https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/contentconstraint/ESTAT/HLTH_CD_APR
  status 200, 5479 bytes
  [freq] 1 codes: A
  [mortalit] 3 codes: TOTAL PRVT TRT
  [sex] 3 codes: T M F
  [icd10] 98 codes: TOTAL A15-A19_B90_J65 A00-A09 A33 A34 A35-A36_A80 A37 A38 A39 A403_A413 SEPSIS A46_L03 A481 A491 A492 A50-A60_A63-A64 B01 B05 B06 B15-B19 B20-B24 B50-B54 C00-C14 C15 C16 C18-C21 C22 C33_C34 C43 C45 C50_FEM_ONL C53 C54-C55 C62 C67 C73 C81 C910-911 D10-D36 D50-D53 E00-E07 E10-E14 ADR ALC_POIS ALC_OTH DRUG_POIS G000-G001 G03 MENING_OTH G40-G41 I00-I09 I10-I13_I15 I20-I25 I26_I80_I829 I60-I69 I70_I739 I71 J00-J06_J30-J39 LUNG_EXT J09-J11 J12_J15-J18 J13-J14 J20-J22 J40-J44 J45-J47 J80 J81 J85_J86 J90_J93-J94 K25-K28 K35-K38 K40-K46 K80-K81 K82-K83 ACUTE_PANC PANC_OTH N00-N07 N13_N20-N21_N35 N17-N19 N23 N25 N26-N27 N40 INFLM_GENITUR O P Q00-Q01_Q05 Q20-Q28 U_COV19 V W00-X39_X46-X59 X60-X64 X66-X84 X86-Y09 Y16-Y34 Y40-Y59 Y60-Y69_Y83-Y84 Y70-Y82
  [unit] 2 codes: NR RT
  [geo] 38 codes: EU27_2020 EU28 BE BG CZ DK DE EE IE EL ES FR HR IT CY LV LT LU HU MT NL AT PL PT RO SI SK FI SE IS LI NO CH UK MD GE RS TR
      not in the small request above: AT BE BG CH CY CZ DK EE EL ES EU27_2020 EU28 FI FR GE HR HU IE IS LI LT LU LV MD MT NL NO PL PT RO RS SE SI SK TR UK
  [TIME_PERIOD] 13 codes: 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023

-- Metadata page: rates, standardisation, treatable/preventable --
REQUEST: https://ec.europa.eu/eurostat/cache/metadata/en/hlth_cdeath_sims.htm
  status 200, 242108 bytes
  Unique sentences matching /standardi[sz]|100 ?000|treatable|preventable/ (19):
    - Annual national data are available in Eurostat's dissemination database in absolute number, crude death rates and standardised death rates.
    - Annual crude and standardised death rates are also available at NUTS2 level.
    - Monthly national data are available for 21 EU Member States from reference year 2019, and for 22 Member States from reference year 2023 in absolute numbers and standardised death rates.
    - There are some additional concepts and definitions which refers to the data published in Eurostat's dissemination database: The crude death rate describes mortality in relation to the total population, expressed in deaths per 100 000 inhabitants.
    - It is calculated as the number of deaths recorded in the population for a given period divided by population in the same period and then multiplied by 100 000.
    - The (age-) standardised death rate is a weighted average of age-specific mortality rates.
    - As method for standardisation, the direct method is applied.
    - Standardised death rates are calculated for the age group 0-64 ('premature death'), 65 years and more and for the total of ages.
    - As most causes of death vary significantly with people's age and sex, the use of standardised death rates improves comparability over time and between countries.
    - For calculating crude and standardised death rates, the annual average population available in Eurostat's demography database is used.
    - In case the data for age groups 85-89 years, 90-94 years and 95+ years was not available for the standardised deaths rate calculation, then the age group 85+ has been used as a proxy.
    - PYLL rate is expressed per 100 000 age-standardised population under 70 or 75.
    - Data is available on both national and regional level, including preventable or treatable causes for reference years 2011-2023.
    - For the public health theme tables (hlth_cd_pbt), including treatable and preventable mortality, infant deaths, deaths due to infectious diseases, transport accidents, or dementia including Alzheimer's disease, the specific ICD codes to be used were compiled by the Eurostat Task Force on Satellite Lists (final report issued in June 2014).
    - The original shortlist of ICD codes for preventable and treatable causes of death was revised in 2018 and 2019.
    - Background information on preventable and treatable deaths and infectious diseases can be found in the annex ( Specifications of public theme tables ).
    - Since 2026 the table potential years of life lost by treatable and preventable diseases is published.
    - In this table the potential years of life lost is defined as death before the age of 75 due to preventable or avoidable causes of death, as defined in the annex ( Specifications of public theme tables ).
    - Data in the public health theme tables are disseminated for absolute numbers (NR) and standardized death rates (RT).

==============================================================================
DATASET hlth_sha11_hf
==============================================================================

-- 1. Small data request (JSON-stat) --
REQUEST: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_sha11_hf?format=JSON&lang=EN&geo=IT&geo=DE&sinceTimePeriod=2019
  status 200, 39139 bytes
Title: Health care expenditure by financing scheme
Last update (updated): 2026-11-04T23:00:00+0100
Last data update (UPDATE_DATA): 2026-11-04T23:00:00+0100
Last structure update (UPDATE_STRUCTURE): 2026-07-03T23:00:00+0200
Total observations in the whole dataset (OBS_COUNT): 109276
First year overall (OBS_PERIOD_OVERALL_OLDEST): 1992
Last year overall (OBS_PERIOD_OVERALL_LATEST): 2025
Metadata page (ESMS_HTML): https://ec.europa.eu/eurostat/cache/metadata/en/hlth_sha11_esms.htm
Description: Current health care expenditure measures the final consumption of health care goods and services. In this dataset it is presented classified by financing schemes (ICHA-HF), in accordance with the System of Health Accounts (SHA 2011) methodology. The dataset describes how consumption of health care goods and service is funded through, among others, government schemes, voluntary schemes and household out-of-pocket payments.
Dimensions (order): ['freq', 'unit', 'icha11_hf', 'geo', 'time'], sizes in this response: [1, 14, 16, 2, 7]
Non-missing values in this response: 2355

Dimensions and codes in this response:
  [freq] Time frequency: 1 codes
      A: Annual
  [unit] Unit of measure: 14 codes
      MIO_EUR: Million euro
      MEUR_KP15: Million euro (at constant 2015 prices)
      MEUR_KP10: Million euro (at constant 2010 prices)
      EUR_HAB: Euro per inhabitant
      EUR_HAB_KP15: Euro per inhabitant (at constant 2015 prices)
      EUR_HAB_KP10: Euro per inhabitant (at constant 2010 prices)
      MIO_NAC: Million units of national currency
      MNAC_KP15: Million units of national currency at constant 2015 prices
      MNAC_KP10: Million units of national currency at constant 2010 prices
      NAC_HAB: National currency per inhabitant
      MIO_PPS: Million purchasing power standards (PPS)
      PPS_HAB: Purchasing power standard (PPS) per inhabitant
      PC_GDP: Percentage of gross domestic product (GDP)
      PC_CHE: Percentual share of total current health expenditure (CHE)
  [icha11_hf] Classification of health care financing schemes - SHA 2011: 16 codes
      TOT_HF: All financing schemes
      HF1: Government schemes and compulsory contributory health care financing schemes
      HF11: Government schemes
      HF12_13: Compulsory contributory health insurance schemes and compulsory medical saving accounts (CMSA)
      HF121: Social health insurance schemes
      HF122: Compulsory private insurance scheme
      HF13: Compulsory medical savings accounts (CMSA)
      HF2: Voluntary health care payment schemes
      HF21: Voluntary health insurance schemes
      HF22: NPISH financing schemes
      HF23: Enterprise financing schemes
      HF3: Household out-of-pocket payment
      HF31: Out-of-pocket excluding cost-sharing
      HF32: Cost sharing with third-party payers
      HF4: Rest of the world financing schemes (non-resident)
      HF_UNK: Financing schemes unknown
  [geo] Geopolitical entity (reporting): 2 codes
      DE: Germany
      IT: Italy
  [time] Time: 7 codes
      2019: 2019
      2020: 2020
      2021: 2021
      2022: 2022
      2023: 2023
      2024: 2024
      2025: 2025

Flags in this response (flag: label, count of cells):
  'p': provisional, 171

Sample rows (first 5 non-missing values):
  {'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2019'} value=403968.0 flag=''
  {'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2020'} value=430011.0 flag=''
  {'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2021'} value=467840.0 flag=''
  {'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2022'} value=490733.0 flag=''
  {'freq': 'A', 'unit': 'MIO_EUR', 'icha11_hf': 'TOT_HF', 'geo': 'DE', 'time': '2023'} value=490981.0 flag=''

-- 2. Structure only: SDMX content constraint (codes that have data) --
REQUEST: https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/contentconstraint/ESTAT/HLTH_SHA11_HF
  status 200, 4112 bytes
  [freq] 1 codes: A
  [unit] 14 codes: MIO_EUR MEUR_KP15 MEUR_KP10 EUR_HAB EUR_HAB_KP15 EUR_HAB_KP10 MIO_NAC MNAC_KP15 MNAC_KP10 NAC_HAB MIO_PPS PPS_HAB PC_GDP PC_CHE
  [icha11_hf] 16 codes: TOT_HF HF1 HF11 HF12_13 HF121 HF122 HF13 HF2 HF21 HF22 HF23 HF3 HF31 HF32 HF4 HF_UNK
  [geo] 44 codes: EU27_2020 EU28 EU27_2007 EU15 EA21 EA20 EA19 BE BG CZ DK DE EE IE EL ES FR HR IT CY LV LT LU HU MT NL AT PL PT RO SI SK FI SE IS LI NO CH UK BA ME MD GE RS
      not in the small request above: AT BA BE BG CH CY CZ DK EA19 EA20 EA21 EE EL ES EU15 EU27_2007 EU27_2020 EU28 FI FR GE HR HU IE IS LI LT LU LV MD ME MT NL NO PL PT RO RS SE SI SK UK
  [TIME_PERIOD] 34 codes: 1992 1993 1994 1995 1996 1997 1998 1999 2000 2001 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025

-- Metadata page: rates, standardisation, treatable/preventable --
REQUEST: https://ec.europa.eu/eurostat/cache/metadata/en/hlth_sha11_esms.htm
  status 200, 255104 bytes
  Unique sentences matching /standardi[sz]|100 ?000|treatable|preventable/ (0):

==============================================================================
3. LATEST YEAR FOR EU27, hlth_cd_apr: filter {'mortalit': ['TRT', 'PRVT'], 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'RT'}
==============================================================================
REQUEST: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_cd_apr?format=JSON&lang=EN&geo=BE&geo=BG&geo=CZ&geo=DK&geo=DE&geo=EE&geo=IE&geo=EL&geo=ES&geo=FR&geo=HR&geo=IT&geo=CY&geo=LV&geo=LT&geo=LU&geo=HU&geo=MT&geo=NL&geo=AT&geo=PL&geo=PT&geo=RO&geo=SI&geo=SK&geo=FI&geo=SE&sinceTimePeriod=2019&mortalit=TRT&mortalit=PRVT&sex=T&icd10=TOTAL&unit=RT
  status 200, 7202 bytes
Countries returned: 27: BE=Belgium, BG=Bulgaria, CZ=Czechia, DK=Denmark, DE=Germany, EE=Estonia, IE=Ireland, EL=Greece, ES=Spain, FR=France, HR=Croatia, IT=Italy, CY=Cyprus, LV=Latvia, LT=Lithuania, LU=Luxembourg, HU=Hungary, MT=Malta, NL=Netherlands, AT=Austria, PL=Poland, PT=Portugal, RO=Romania, SI=Slovenia, SK=Slovakia, FI=Finland, SE=Sweden
Flags on non-missing values (flag: label, count): none
All flag labels given in this response: {}
  Series {'mortalit': 'PRVT', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'RT'}
    2019: 27/27 countries
    2020: 27/27 countries
    2021: 27/27 countries
    2022: 27/27 countries
    2023: 27/27 countries
  Series {'mortalit': 'TRT', 'sex': 'T', 'icd10': 'TOTAL', 'unit': 'RT'}
    2019: 27/27 countries
    2020: 27/27 countries
    2021: 27/27 countries
    2022: 27/27 countries
    2023: 27/27 countries

==============================================================================
3. LATEST YEAR FOR EU27, hlth_sha11_hf: filter {'icha11_hf': ['TOT_HF', 'HF3'], 'unit': ['PPS_HAB', 'PC_CHE']}
==============================================================================
REQUEST: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_sha11_hf?format=JSON&lang=EN&geo=BE&geo=BG&geo=CZ&geo=DK&geo=DE&geo=EE&geo=IE&geo=EL&geo=ES&geo=FR&geo=HR&geo=IT&geo=CY&geo=LV&geo=LT&geo=LU&geo=HU&geo=MT&geo=NL&geo=AT&geo=PL&geo=PT&geo=RO&geo=SI&geo=SK&geo=FI&geo=SE&sinceTimePeriod=2019&icha11_hf=TOT_HF&icha11_hf=HF3&unit=PPS_HAB&unit=PC_CHE
  status 200, 13762 bytes
Countries returned: 27: BE=Belgium, BG=Bulgaria, CZ=Czechia, DK=Denmark, DE=Germany, EE=Estonia, IE=Ireland, EL=Greece, ES=Spain, FR=France, HR=Croatia, IT=Italy, CY=Cyprus, LV=Latvia, LT=Lithuania, LU=Luxembourg, HU=Hungary, MT=Malta, NL=Netherlands, AT=Austria, PL=Poland, PT=Portugal, RO=Romania, SI=Slovenia, SK=Slovakia, FI=Finland, SE=Sweden
Flags on non-missing values (flag: label, count): 'b': break in time series, 6; 'd': definition differs (see metadata), 18; 'p': provisional, 74
All flag labels given in this response: {"d": "definition differs (see metadata)", "p": "provisional", "b": "break in time series"}
  Series {'unit': 'PPS_HAB', 'icha11_hf': 'TOT_HF'}
    2019: 27/27 countries
    2020: 27/27 countries
    2021: 27/27 countries
    2022: 27/27 countries
    2023: 27/27 countries
    2024: 27/27 countries
    2025: 0/27 countries; missing: AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK
  Series {'unit': 'PPS_HAB', 'icha11_hf': 'HF3'}
    2019: 27/27 countries
    2020: 27/27 countries
    2021: 27/27 countries
    2022: 27/27 countries
    2023: 27/27 countries
    2024: 27/27 countries
    2025: 0/27 countries; missing: AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK
  Series {'unit': 'PC_CHE', 'icha11_hf': 'TOT_HF'}
    2019: 27/27 countries
    2020: 27/27 countries
    2021: 27/27 countries
    2022: 27/27 countries
    2023: 27/27 countries
    2024: 27/27 countries
    2025: 15/27 countries; missing: BE BG CY EL ES FI HR LV MT PL RO SK
  Series {'unit': 'PC_CHE', 'icha11_hf': 'HF3'}
    2019: 27/27 countries
    2020: 27/27 countries
    2021: 27/27 countries
    2022: 27/27 countries
    2023: 27/27 countries
    2024: 27/27 countries
    2025: 15/27 countries; missing: BE BG CY EL ES FI HR LV MT PL RO SK
```
