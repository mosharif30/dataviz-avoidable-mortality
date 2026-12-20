# Alternative texts of the final charts

Written by `python src/alt_texts.py`; every number is read from `data/analysis`. Short text: for the `alt` attribute of the image. Long description: for the scatter plots, next to the chart or linked from it.

## Chart 1

![Column chart of treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75) in the 27 EU countries in 2023, sorted from Romania (199.7) on the left to Luxembourg (51.7) on the right; Romania's rate is 3.9 times Luxembourg's. 10 of the 27 countries are above the EU-27 rate of 86.8, shown as a dashed line.](chart1.png)

**Alternative text.** Column chart of treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75) in the 27 EU countries in 2023, sorted from Romania (199.7) on the left to Luxembourg (51.7) on the right; Romania's rate is 3.9 times Luxembourg's. 10 of the 27 countries are above the EU-27 rate of 86.8, shown as a dashed line.

## Chart 2

![Scatter plot of the 27 EU countries in 2023: household out-of-pocket payments as a share of current health expenditure (8.8% to 35.5%) against treatable mortality (51.7 to 199.7 per 100,000). A higher out-of-pocket share is associated with higher treatable mortality (Spearman rho = 0.54, n = 27; without Austria and Cyprus 0.56, n = 25).](chart2.png)

**Alternative text.** Scatter plot of the 27 EU countries in 2023: household out-of-pocket payments as a share of current health expenditure (8.8% to 35.5%) against treatable mortality (51.7 to 199.7 per 100,000). A higher out-of-pocket share is associated with higher treatable mortality (Spearman rho = 0.54, n = 27; without Austria and Cyprus 0.56, n = 25).

**Long description.** Each point is one EU country in 2023 (n = 27). The horizontal axis shows household out-of-pocket payments as a share of current health expenditure, from 8.8% (Luxembourg) to 35.5% (Bulgaria). The vertical axis shows treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), from 51.7 (Luxembourg) to 199.7 (Romania). The five countries with the highest treatable mortality, Romania (RO), Latvia (LV), Bulgaria (BG), Hungary (HU), Lithuania (LT), have an out-of-pocket share between 23.0% and 35.5%. The five with the lowest, Luxembourg (LU), Sweden (SE), France (FR), Belgium (BE), Netherlands (NL), have an out-of-pocket share between 8.8% and 22.1%. The five countries with the highest out-of-pocket share, Bulgaria (BG), Latvia (LV), Greece (EL), Lithuania (LT), Malta (MT), have treatable mortality between 74.3 and 189.4. Spearman's rho between the two variables is 0.54 (n = 27). Austria and Cyprus are drawn as triangles, because Eurostat flags their out-of-pocket values 'd' (definition differs): Austria 16.8% and 68.5; Cyprus 17.4% and 62.9. Without them, Spearman's rho is 0.56 (n = 25). Every point is labelled with its country code; the data of the chart are in `report/figures/data/`.

## Chart 3

![Scatter plot of the 27 EU countries in 2023: current health expenditure per inhabitant (1,738 to 5,381 PPS) against treatable mortality (51.7 to 199.7 per 100,000). Higher health spending per person is associated with lower treatable mortality (Spearman rho = −0.79, n = 27).](chart3.png)

**Alternative text.** Scatter plot of the 27 EU countries in 2023: current health expenditure per inhabitant (1,738 to 5,381 PPS) against treatable mortality (51.7 to 199.7 per 100,000). Higher health spending per person is associated with lower treatable mortality (Spearman rho = −0.79, n = 27).

**Long description.** Each point is one EU country in 2023 (n = 27). The horizontal axis shows current health expenditure per inhabitant, from 1,738 PPS (Romania) to 5,381 PPS (Germany). PPS (purchasing power standard) is a common currency that removes differences in price levels between countries. The vertical axis shows treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), from 51.7 (Luxembourg) to 199.7 (Romania). The five countries with the highest treatable mortality, Romania (RO), Latvia (LV), Bulgaria (BG), Hungary (HU), Lithuania (LT), have health expenditure per inhabitant between 1,738 PPS and 2,382 PPS. The five with the lowest, Luxembourg (LU), Sweden (SE), France (FR), Belgium (BE), Netherlands (NL), have health expenditure per inhabitant between 4,319 PPS and 4,913 PPS. The five countries with the highest health expenditure per inhabitant, Germany (DE), Austria (AT), Netherlands (NL), Luxembourg (LU), Belgium (BE), have treatable mortality between 51.7 and 83.3. Spearman's rho between the two variables is −0.79 (n = 27). Every point is labelled with its country code; the data of the chart are in `report/figures/data/`.

## Chart 4

![Line chart of EU-27 treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), 2011 to 2023, with the y axis starting at 80. It fell from 103.4 in 2011 to 89.2 in 2019 (−13.8%), rose to 93.3 in 2021 (+4.6%), and was 86.8 in 2023, 2.6% below 2019; COVID-19 deaths, from 2020, are not counted in this rate.](chart4.png)

**Alternative text.** Line chart of EU-27 treatable mortality (age-standardised treatable deaths per 100,000 inhabitants under 75), 2011 to 2023, with the y axis starting at 80. It fell from 103.4 in 2011 to 89.2 in 2019 (−13.8%), rose to 93.3 in 2021 (+4.6%), and was 86.8 in 2023, 2.6% below 2019; COVID-19 deaths, from 2020, are not counted in this rate.
