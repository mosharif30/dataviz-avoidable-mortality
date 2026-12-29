# Exercise 11 · Accessibility check

The four final charts in `report/figures/final/` are checked with code. Each section follows the order of the exercise: the chart, contrast, colour-blind safety, the alternative text, and what was changed.

- **Contrast:** `python src/contrast.py` computes the WCAG 2.x contrast ratio of each colour pair. The formula is (L1 + 0.05) / (L2 + 0.05), with L the relative luminance of the sRGB colour. The colours are imported from `src/charts.py`; the Altair axis colour (#888888, the Vega default) was measured in the PNG. The colours of chart 4, made in Datawrapper, are read from the pixels of the image: the parts are found in the image at any size; in the box of each part the most common colour is the background and the next one is the text or line. Thresholds: 4.5:1 for normal text, and 3:1 for large text and for graphical parts needed to understand the chart. Every text pair is held to 4.5:1, the threshold of normal text; the text of charts 1–3 is 10–13 pt, below the size of large text (18 pt, or 14 pt bold). Results: `exercises/11-accessibility/contrast_pairs.csv`, `logs/contrast_output.txt` (after the fix) and `logs/contrast_before_fix.txt` (first run).
- **Manual contrast check:** I checked one pair of each chart myself in the WebAIM Contrast Checker (https://webaim.org/resources/contrastchecker/) on 2026-12-29; the results are in part 2 of each chart. The 0.01 difference from the code's numbers (3.87 and 6.90) comes from rounding: WebAIM truncates the number and the code rounds it.
- **Colour-blind safety:** `python src/colourblind.py` uses colorspacious 1.1.2 (the Machado et al. 2009 model, severity 100) to simulate deuteranopia, protanopia and tritanopia for each final chart. It also lists the hue of every colour used (CIELCh), computes the colour difference (CAM02-UCS ΔE) of each pair of colours that tells two groups apart, and checks in the chart data that every such group also has a cue that is not colour. Results: `exercises/11-accessibility/`, `logs/colourblind_output.txt`.
- **Alternative texts:** `python src/alt_texts.py` writes `report/figures/final/alt_texts.md`. Every number is read from `data/analysis`.

Overall: 48 colour pairs, 41 pass, 7 below the threshold. 7 are kept with a reason (charts 1, 2 and 4) and 0 are open. Every text pair passes. Three failing pairs were fixed: one in chart 2 and two in chart 4. No chart uses green, so red and green are never next to each other. See decisions D11 and D19.

## Chart 1 (Q2)

### 1. The chart and its title

![Column chart of treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75) in the 27 EU countries in 2023, sorted from Romania (199.7) on the left to Luxembourg (51.7) on the right; Romania's rate is 3.9 times Luxembourg's. 10 of the 27 countries are above the EU-27 rate of 86.8, shown as a dashed line.](../report/figures/final/chart1.png)

Title: **Romania's treatable mortality rate is 3.9 times Luxembourg's**  
File: [`report/figures/final/chart1.png`](../report/figures/final/chart1.png), made with matplotlib 3.11.2.

### 2. Contrast

Tool: `src/contrast.py` (WCAG 2.x formula).

| Element | Kind | Foreground | Background | Ratio | Threshold | Result | If below the threshold |
|---|---|---|---|---|---|---|---|
| Title (13 pt bold) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Subtitle (11 pt) | text | `#595959` | `#FFFFFF` | 7.00:1 | 4.5:1 | pass | – |
| Notes and source line (10 pt) | text | `#595959` | `#FFFFFF` | 7.00:1 | 4.5:1 | pass | – |
| Country codes and axis numbers (10 pt) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Value on each bar, on its white box (10 pt) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Label 'EU-27: 86.8' (10 pt bold) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Highlighted bar RO (highest) | graphic | `#D55E00` | `#FFFFFF` | 3.87:1 | 3.0:1 | pass | – |
| Highlighted bar LU (lowest) | graphic | `#0072B2` | `#FFFFFF` | 5.19:1 | 3.0:1 | pass | – |
| Other bars | graphic | `#BBBBBB` | `#FFFFFF` | 1.92:1 | 3.0:1 | FAIL | kept: the value is written above every bar, in dark text |
| RO bar against the next grey bar (LV) | graphic | `#D55E00` | `#BBBBBB` | 2.01:1 | 3.0:1 | FAIL | kept: RO is also bold and named in the note; bars are separated by white gaps |
| LU bar against the next grey bar (SE) | graphic | `#0072B2` | `#BBBBBB` | 2.70:1 | 3.0:1 | FAIL | kept: LU is also bold and named in the note; bars are separated by white gaps |
| EU-27 dashed line on white | graphic | `#222222` | `#FFFFFF` | 15.91:1 | 3.0:1 | pass | – |
| EU-27 dashed line over grey bars | graphic | `#222222` | `#BBBBBB` | 8.29:1 | 3.0:1 | pass | – |
| EU-27 dashed line over the RO bar | graphic | `#222222` | `#D55E00` | 4.11:1 | 3.0:1 | pass | – |
| Axis line and ticks | graphic | `#000000` | `#FFFFFF` | 21.00:1 | 3.0:1 | pass | – |

Manual check, which I did myself in the [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) on 2026-12-29: `#D55E00` on `#FFFFFF` → 3.86:1, Pass for Graphical Objects (at least 3:1). [Screenshot](11-accessibility/Screenshot%20from%202026-12-29%2022-05-41.png)

### 3. Colour-blind safety

Colours in this chart: VERMILLION `#D55E00` (red / red-orange, hue 56°); BLUE `#0072B2` (blue / purple, hue 266°); GREY `#BBBBBB` (neutral (grey)); TEXT `#222222` (neutral (grey)); DARK_GREY `#595959` (neutral (grey)).

- Red and green next to each other: **no**. Green is used: no; red or red-orange is used: yes.
- Colour difference (CAM02-UCS ΔE) of the colours that tell groups apart, in normal vision and in the three simulations:

  | Pair | Colours | Normal | Deuteranopia | Protanopia | Tritanopia |
  |---|---|---|---|---|---|
  | highest country (RO) vs other bars | `#D55E00` / `#BBBBBB` | 40.1 | 33.7 | 38.6 | 42.4 |
  | lowest country (LU) vs other bars | `#0072B2` / `#BBBBBB` | 41.1 | 42.1 | 36.0 | 34.9 |
  | highest (RO) vs lowest (LU) | `#D55E00` / `#0072B2` | 62.4 | 56.2 | 49.1 | 59.4 |

- Colour as the only cue: checked in the chart data by `src/colourblind.py` (output in `logs/colourblind_output.txt`):
  - coloured bars = highest and lowest: yes; second cue: bold country code and value (code: bold if highlight != other); the note names LU and RO.
  - note names both highlighted countries: yes; second cue: note line in logs/charts_output.txt.
- Simulations: [deuteranopia](11-accessibility/chart1_deuteranopia.png), [protanopia](11-accessibility/chart1_protanopia.png), [tritanopia](11-accessibility/chart1_tritanopia.png).

### 4. Alternative text

**Alternative text.** Column chart of treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75) in the 27 EU countries in 2023, sorted from Romania (199.7) on the left to Luxembourg (51.7) on the right; Romania's rate is 3.9 times Luxembourg's. 10 of the 27 countries are above the EU-27 rate of 86.8, shown as a dashed line.

### 5. Changes after the check

No colour was changed. Three pairs are below 3:1 and were kept on purpose:

- The grey bars on white (1.92:1): the value of every bar is written above it in dark text (15.91:1), so the bar is not the only way to read the value.
- RO against the grey bars (2.01:1) and LU against the grey bars (2.70:1): RO and LU are also marked by a bold country code and a bold value, and the note names them. The bars are separated by white gaps, so each bar's edge is against white.

A darker grey was checked with `src/contrast.py`. The lightest grey with 3:1 on white is #949494 (3.03:1). With it, the highlighted bars would drop to 1.27:1 (RO) and 1.71:1 (LU) against the other bars, so the highest and lowest countries would stand out less.

## Chart 2 (Q1)

### 1. The chart and its title

![Scatter plot of the 27 EU countries in 2023: household out-of-pocket payments as a share of current health expenditure (8.8% to 35.5%) against treatable mortality (51.7 to 199.7 per 100,000). A higher out-of-pocket share is associated with higher treatable mortality (Spearman rho = 0.54, n = 27; without Austria and Cyprus 0.56, n = 25).](../report/figures/final/chart2.png)

Title: **A higher out-of-pocket share is associated with higher treatable mortality (Spearman rho = 0.54)**  
File: [`report/figures/final/chart2.png`](../report/figures/final/chart2.png), made with Altair 6.4.0.

### 2. Contrast

Tool: `src/contrast.py` (WCAG 2.x formula).

| Element | Kind | Foreground | Background | Ratio | Threshold | Result | If below the threshold |
|---|---|---|---|---|---|---|---|
| Title (13 pt bold) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Subtitle (11 pt) | text | `#595959` | `#FFFFFF` | 7.00:1 | 4.5:1 | pass | – |
| Notes and source line (10 pt) | text | `#595959` | `#FFFFFF` | 7.00:1 | 4.5:1 | pass | – |
| Country codes (10 pt) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Axis numbers and titles (10 pt) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Points (circles) | graphic | `#0072B2` | `#FFFFFF` | 5.19:1 | 3.0:1 | pass | – |
| Leader lines | graphic | `#595959` | `#FFFFFF` | 7.00:1 | 3.0:1 | pass | – |
| Axis lines and ticks | graphic | `#888888` | `#FFFFFF` | 3.54:1 | 3.0:1 | pass | – |
| Triangles AT and CY (fill) | graphic | `#E69F00` | `#FFFFFF` | 2.25:1 | 3.0:1 | FAIL | kept: the triangle has a dark outline (next row) |
| Triangle next to a circle | graphic | `#E69F00` | `#0072B2` | 2.30:1 | 3.0:1 | FAIL | kept: the shape (triangle or circle) and the note tell them apart |
| Triangle outline on white | graphic | `#595959` | `#FFFFFF` | 7.00:1 | 3.0:1 | pass | – |
| Triangle outline against its fill | graphic | `#595959` | `#E69F00` | 3.11:1 | 3.0:1 | pass | – |

Manual check, which I did myself in the [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) on 2026-12-29: `#595959` on `#E69F00` → 3.11:1, Pass for Graphical Objects (at least 3:1). [Screenshot](11-accessibility/Screenshot%20from%202026-12-29%2022-06-02.png)

### 3. Colour-blind safety

Colours in this chart: BLUE `#0072B2` (blue / purple, hue 266°); ORANGE `#E69F00` (orange / yellow, hue 78°); TRIANGLE_EDGE `#595959` (neutral (grey)); TEXT `#222222` (neutral (grey)); DARK_GREY `#595959` (neutral (grey)).

- Red and green next to each other: **no**. Green is used: no; red or red-orange is used: no.
- Colour difference (CAM02-UCS ΔE) of the colours that tell groups apart, in normal vision and in the three simulations:

  | Pair | Colours | Normal | Deuteranopia | Protanopia | Tritanopia |
  |---|---|---|---|---|---|
  | AT and CY (flagged) vs other countries | `#E69F00` / `#0072B2` | 64.7 | 64.4 | 56.9 | 53.5 |

- Colour as the only cue: checked in the chart data by `src/colourblind.py` (output in `logs/colourblind_output.txt`):
  - orange = triangle = flagged AT and CY: yes; second cue: shape (triangle vs circle) and the note 'Triangles: AT and CY'.
- Simulations: [deuteranopia](11-accessibility/chart2_deuteranopia.png), [protanopia](11-accessibility/chart2_protanopia.png), [tritanopia](11-accessibility/chart2_tritanopia.png).

### 4. Alternative text and long description

**Alternative text.** Scatter plot of the 27 EU countries in 2023: household out-of-pocket payments as a share of current health expenditure (8.8% to 35.5%) against treatable mortality (51.7 to 199.7 per 100,000). A higher out-of-pocket share is associated with higher treatable mortality (Spearman rho = 0.54, n = 27; without Austria and Cyprus 0.56, n = 25).

**Long description.** Each point is one EU country in 2023 (n = 27). The horizontal axis shows household out-of-pocket payments as a share of current health expenditure, from 8.8% (Luxembourg) to 35.5% (Bulgaria). The vertical axis shows treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), from 51.7 (Luxembourg) to 199.7 (Romania). The five countries with the highest treatable mortality, Romania (RO), Latvia (LV), Bulgaria (BG), Hungary (HU), Lithuania (LT), have an out-of-pocket share between 23.0% and 35.5%. The five with the lowest, Luxembourg (LU), Sweden (SE), France (FR), Belgium (BE), Netherlands (NL), have an out-of-pocket share between 8.8% and 22.1%. The five countries with the highest out-of-pocket share, Bulgaria (BG), Latvia (LV), Greece (EL), Lithuania (LT), Malta (MT), have treatable mortality between 74.3 and 189.4. Spearman's rho between the two variables is 0.54 (n = 27). Austria and Cyprus are drawn as triangles, because Eurostat flags their out-of-pocket values 'd' (definition differs): Austria 16.8% and 68.5; Cyprus 17.4% and 62.9. Without them, Spearman's rho is 0.56 (n = 25). Every point is labelled with its country code; the data of the chart are in `report/figures/data/`.

### 5. Changes after the check

**Fixed.** The first check (`logs/contrast_before_fix.txt`) found one failing pair with no reason to keep it: the orange triangles on white, 2.25:1, below the 3:1 needed for the edge of a data point. In `src/charts.py` the triangles now have a dark grey outline (`TRIANGLE_EDGE` = #595959, 7.00:1 on white and 3.11:1 against the orange), in both libraries. The script was run again, the final versions were copied again, and the ratios were computed again (table above).

Kept: the orange fill itself (2.25:1), because the outline now gives the edge; and orange next to blue (2.30:1), because the shape (triangle or circle) and the note tell the two groups apart. Vermillion instead of orange was also checked: 3.87:1 on white, but only 1.34:1 against the blue circles, and vermillion already means "highest" in chart 1.

## Chart 3 (Q3)

### 1. The chart and its title

![Scatter plot of the 27 EU countries in 2023: current health expenditure per inhabitant (1,738 to 5,381 PPS) against treatable mortality (51.7 to 199.7 per 100,000). Higher health spending per person is associated with lower treatable mortality (Spearman rho = −0.79, n = 27).](../report/figures/final/chart3.png)

Title: **Higher health spending per person is associated with lower treatable mortality (Spearman rho = −0.79)**  
File: [`report/figures/final/chart3.png`](../report/figures/final/chart3.png), made with Altair 6.4.0.

### 2. Contrast

Tool: `src/contrast.py` (WCAG 2.x formula).

| Element | Kind | Foreground | Background | Ratio | Threshold | Result | If below the threshold |
|---|---|---|---|---|---|---|---|
| Title (13 pt bold) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Subtitle (11 pt) | text | `#595959` | `#FFFFFF` | 7.00:1 | 4.5:1 | pass | – |
| Notes and source line (10 pt) | text | `#595959` | `#FFFFFF` | 7.00:1 | 4.5:1 | pass | – |
| Country codes (10 pt) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Axis numbers and titles (10 pt) | text | `#222222` | `#FFFFFF` | 15.91:1 | 4.5:1 | pass | – |
| Points (circles) | graphic | `#0072B2` | `#FFFFFF` | 5.19:1 | 3.0:1 | pass | – |
| Leader lines | graphic | `#595959` | `#FFFFFF` | 7.00:1 | 3.0:1 | pass | – |
| Axis lines and ticks | graphic | `#888888` | `#FFFFFF` | 3.54:1 | 3.0:1 | pass | – |

Manual check, which I did myself in the [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) on 2026-12-29: `#888888` on `#FFFFFF` → 3.54:1, Pass for Graphical Objects (at least 3:1). [Screenshot](11-accessibility/Screenshot%20from%202026-12-29%2022-06-21.png)

### 3. Colour-blind safety

Colours in this chart: BLUE `#0072B2` (blue / purple, hue 266°); TEXT `#222222` (neutral (grey)); DARK_GREY `#595959` (neutral (grey)).

- Red and green next to each other: **no**. Green is used: no; red or red-orange is used: no.
- Colour as the only cue: checked in the chart data by `src/colourblind.py` (output in `logs/colourblind_output.txt`):
  - one colour for all points: yes; second cue: colour carries no information; RO is marked by a bold label.
- Simulations: [deuteranopia](11-accessibility/chart3_deuteranopia.png), [protanopia](11-accessibility/chart3_protanopia.png), [tritanopia](11-accessibility/chart3_tritanopia.png).

### 4. Alternative text and long description

**Alternative text.** Scatter plot of the 27 EU countries in 2023: current health expenditure per inhabitant (1,738 to 5,381 PPS) against treatable mortality (51.7 to 199.7 per 100,000). Higher health spending per person is associated with lower treatable mortality (Spearman rho = −0.79, n = 27).

**Long description.** Each point is one EU country in 2023 (n = 27). The horizontal axis shows current health expenditure per inhabitant, from 1,738 PPS (Romania) to 5,381 PPS (Germany). PPS (purchasing power standard) is a common currency that removes differences in price levels between countries. The vertical axis shows treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), from 51.7 (Luxembourg) to 199.7 (Romania). The five countries with the highest treatable mortality, Romania (RO), Latvia (LV), Bulgaria (BG), Hungary (HU), Lithuania (LT), have health expenditure per inhabitant between 1,738 PPS and 2,382 PPS. The five with the lowest, Luxembourg (LU), Sweden (SE), France (FR), Belgium (BE), Netherlands (NL), have health expenditure per inhabitant between 4,319 PPS and 4,913 PPS. The five countries with the highest health expenditure per inhabitant, Germany (DE), Austria (AT), Netherlands (NL), Luxembourg (LU), Belgium (BE), have treatable mortality between 51.7 and 83.3. Spearman's rho between the two variables is −0.79 (n = 27). Every point is labelled with its country code; the data of the chart are in `report/figures/data/`.

### 5. Changes after the check

Nothing to change: all pairs pass, and the chart uses one colour for all points.

## Chart 4 (Q4)

### 1. The chart and its title

![Line chart of EU-27 treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), 2011 to 2023, with the y axis starting at 80. It fell from 103.4 in 2011 to 89.2 in 2019 (−13.8%), rose to 93.3 in 2021 (+4.6%), and was 86.8 in 2023, 2.6% below 2019; COVID-19 deaths, from 2020, are not counted in this rate.](../report/figures/final/chart4.png)

Title: **EU treatable mortality fell 13.8% in 2011–2019, rose 4.6% by 2021, and in 2023 was 2.6% below 2019**  
File: [`report/figures/final/chart4.png`](../report/figures/final/chart4.png), made with Datawrapper by hand, from `report/figures/data/chart4_data.csv` (y axis from 80; decision D19). Public chart: https://datawrapper.dwcdn.net/mp6Kh/

### 2. Contrast

Tool: `src/contrast.py` (WCAG 2.x formula).

| Element | Kind | Foreground | Background | Ratio | Threshold | Result | If below the threshold |
|---|---|---|---|---|---|---|---|
| Title (bold) | text | `#000000` | `#FFFFFF` | 21.00:1 | 4.5:1 | pass | – |
| Subtitle | text | `#181818` | `#FFFFFF` | 17.76:1 | 4.5:1 | pass | – |
| Y axis numbers | text | `#5A5A5A` | `#FFFFFF` | 6.90:1 | 4.5:1 | pass | – |
| X axis numbers (years) | text | `#333333` | `#FFFFFF` | 12.63:1 | 4.5:1 | pass | – |
| Values 103.4, 89.2, 86.8 | text | `#181818` | `#FFFFFF` | 17.76:1 | 4.5:1 | pass | – |
| Value 93.3 inside the grey band | text | `#181818` | `#F3F3F3` | 16.00:1 | 4.5:1 | pass | – |
| Label 'COVID-19 years' on the band | text | `#181818` | `#F3F3F3` | 16.00:1 | 4.5:1 | pass | – |
| Note under the chart (italic) | text | `#656565` | `#FFFFFF` | 5.83:1 | 4.5:1 | pass | – |
| Author, source and tool line | text | `#545454` | `#FFFFFF` | 7.57:1 | 4.5:1 | pass | – |
| EU-27 line on white | graphic | `#0072B2` | `#FFFFFF` | 5.19:1 | 3.0:1 | pass | – |
| EU-27 line inside the COVID-19 band | graphic | `#0072B2` | `#F3F3F3` | 4.67:1 | 3.0:1 | pass | – |
| COVID-19 band against white | graphic | `#F3F3F3` | `#FFFFFF` | 1.11:1 | 3.0:1 | FAIL | kept: the band is named by the text 'COVID-19 years' on it and by the note (2020-2022) |
| Horizontal gridlines on white | graphic | `#D8D8D8` | `#FFFFFF` | 1.43:1 | 3.0:1 | FAIL | kept: guide lines only; the four values named in the text are written next to the line |

Manual check, which I did myself in the [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) on 2026-12-29: `#5A5A5A` on `#FFFFFF` → 6.89:1, Pass for Normal Text, WCAG AA (at least 4.5:1). [Screenshot](11-accessibility/Screenshot%20from%202026-12-29%2022-06-40.png)

### 3. Colour-blind safety

Colours in this chart: line `#0072B2` (blue / purple, hue 266°); band `#F3F3F3` (neutral (grey)); title `#000000` (neutral (grey)); values and labels `#181818` (neutral (grey)); years `#333333` (neutral (grey)); note `#656565` (neutral (grey)); source line `#545454` (neutral (grey)); y axis numbers `#5A5A5A` (neutral (grey)); gridlines `#D8D8D8` (neutral (grey)).

- Red and green next to each other: **no**. Green is used: no; red or red-orange is used: no.
- Colour difference (CAM02-UCS ΔE) of the colours that tell groups apart, in normal vision and in the three simulations:

  | Pair | Colours | Normal | Deuteranopia | Protanopia | Tritanopia |
  |---|---|---|---|---|---|
  | COVID-19 years (band) vs other years | `#F3F3F3` / `#FFFFFF` | 3.5 | 3.5 | 3.5 | 3.5 |

- Colour as the only cue: checked in the chart data by `src/colourblind.py` (output in `logs/colourblind_output.txt`):
  - grey band = COVID-19 years 2020-2022: yes; second cue: text 'COVID-19 years' on the band and the note 'Grey band: 2020-2022'.
- Simulations of the new image with colorspacious: [deuteranopia](11-accessibility/chart4_deuteranopia.png), [protanopia](11-accessibility/chart4_protanopia.png), [tritanopia](11-accessibility/chart4_tritanopia.png).
- Datawrapper's own check, in the editor with the "Colorblind check" on and the high-contrast layout. The screenshots show which icon is selected but not its name, so the type is inferred from the colour of the line, compared with our colorspacious simulations of the same blue:
  - [Screenshot 1](11-accessibility/chart4_datawrapper_colourblind.png), first icon after "None": line #3C6DB2, closest to deuteranopia (our simulation: #3B67B1).
  - [Screenshot 2](11-accessibility/chart4_datawrapper_colourblind_2.png), second icon after "None": line #536AAB, closest to protanopia (our simulation: #5375B5).
  - In both, the line, the grey band, its label and the four values can still be seen and told apart. The editor preview is 600 × 494 px, so its shape differs from the 630 × 350 export; tritanopia is covered only by our simulation.

### 4. Alternative text

**Alternative text.** Line chart of EU-27 treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), 2011 to 2023, with the y axis starting at 80. It fell from 103.4 in 2011 to 89.2 in 2019 (−13.8%), rose to 93.3 in 2021 (+4.6%), and was 86.8 in 2023, 2.6% below 2019; COVID-19 deaths, from 2020, are not counted in this rate.

### 5. Changes after the check

**Rebuilt with another tool.** The final chart 4 was first drawn with matplotlib. It was rebuilt by hand in Datawrapper from the same data (`report/figures/data/chart4_data.csv`), because Python libraries used together count as one tool (decision D19). The checks above were run again on the new image; the matplotlib version stays in `report/figures/tests/`. The numbers are the same, so the alternative text did not change.

**Contrast fixed.** In the first Datawrapper export the y axis numbers (#A2A2A2, 2.55:1) and the line with the author, source and tool (#888888, 3.54:1) were below 4.5:1. Layout changed to "Datawrapper (high contrast)" and the export width reduced from 800 to 640 px, to fix the contrast of the axis numbers and the source line and the text size on the slide. At 640 px wide the image was too tall for the slide (1320 × 1000 px, 47.8% of the slide width), so the export size in the end became 630 × 350. The contrast is fixed: the axis numbers are now #5A5A5A (6.90:1) and the source line #545454 (7.57:1), and every text pair passes.

**Text size on the slide: fixed.** The final image is 1300 × 740 px; in the 8.3 × 4.83 in of the slide it is 8.30 in wide (62.3% of the slide width; decision D15 asks for at least 60%), and its smallest text is 10.3 pt (D15 asks for at least 10 pt).

**Kept.** Two graphical pairs are below 3:1. The COVID-19 band on white (1.11:1, lighter than the 1.23:1 of the matplotlib version) is a background zone. It is named by the text "COVID-19 years" on it (16.00:1) and by the note ("Grey band: 2020–2022"). The gridlines (1.43:1) are guide lines only: the values 103.4, 89.2, 93.3 and 86.8 are written next to the line.

A darker band was checked: with #949494, the lightest grey with 3:1 on white, the EU line would drop to 1.71:1 (now 4.67:1), below 3:1.

The y axis starts at 80, not 0. The note under the chart says so ("Y-axis starts at 80."), and the alternative text says it too.
