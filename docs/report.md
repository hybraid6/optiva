# Optiva: Analytical Report (draft)

_Healthcare capacity, supplies and waste · 10Alytics Global Hackathon 2026, Health track._

> Synthetic data: all figures are simulated for this challenge and do not describe any real health system.

Status: sections 1–5 drafted from `notebooks/02_historical_eda.ipynb` (Step 2), section 6 from `notebooks/03_strain_recovery_efficiency.ipynb` (Step 3) and the section 7 baseline from `notebooks/04_synthetic_data.ipynb` (Step 4). Forecast results (Step 5) are in section 7; the Optiva ordering comparison and environmental impact follow after Steps 6–7.

## Executive summary

1. **The acute shock was absorbed.** ICU occupancy rose from 72.3% before the pandemic to 81.8% in the acute phase (+9.5 points) and was back to 72.2% in the post-pandemic phase.
2. **The worst strain came after the shock.** A&E 4-hour performance hit its low in 2022 Q3 (64.6%), during the recovery phase, and in 2024 Q4 was still 8.9 points below its pre-pandemic level (72.2% vs 81.1%).
3. **Elective recovery split.** Average waits rose from 9.0 weeks in 2019 to 17.0 in 2021. The Nordics and Germany were back near their 2019 levels by late 2022; the UK was still at twice its 2019 level in 2024 (15.5 weeks), 4.0 weeks longer than the EU average.
4. **The UK spends less and its workforce is more strained.** UK health spending was 86% of the EU average per person (USD 4,781 vs USD 5,537 a year). UK vacancy rates were higher than every EU country in every year (13.6% vs an EU average of 7.2% in 2024), and UK burnout fell 4.2 points after 2022, the smallest fall among the 19 high-income countries.
5. **Few regions fully recovered, and recovery is a national story.** Only 19 of 212 regions were back within 10% of their 2019 A&E and elective-wait levels in 2024, all in high-income countries. Pre-pandemic resources explain about a quarter of the differences and none within countries. In 2024 Q4, 7 of the 10 most strained regions were in the UK.

**Headline recommendation.** Treat recovery as a problem of releasing capacity, not only buying it. Target the regions where strain outlasted the acute phase (A&E performance, elective backlogs, vacancies), act first on options that free up existing capacity and retain staff, and track every action against its baseline. This is the loop Optiva is built to support. The data shows associations, not causes, so each action needs to be tested and reviewed.

## Detailed analysis

### 1. Pandemic shock in acute care

![ICU occupancy by quarter](figures/01_icu_occupancy_by_quarter.png)

ICU occupancy averaged 72.3% before the pandemic and 81.8% in the acute phase, peaking at 84.4% in 2021 Q1. Every country rose, from +0.5 points (Australia) to +19.9 (Egypt), with a median of +9.8; the largest rises were in Egypt, Nigeria, the Netherlands, Ethiopia and Rwanda.

![ICU change by country](figures/02_icu_change_by_country.png)

![A&E 4-hour performance by quarter](figures/03_ae_4hr_by_quarter.png)

A&E 4-hour performance fell for nine quarters after 2020 Q2 to its low of 64.6% in 2022 Q3; 30 of 32 countries hit their own low during 2022. It had recovered to 72.2% by 2024 Q4.

![Respiratory illness by quarter](figures/04_respiratory_by_quarter.png)

Recorded respiratory illness rose from 8.9% to 10.7% of the population per quarter in the acute phase (peak 11.2% in 2021 Q1) and returned to its pre-pandemic level in 2023 Q1.

### 2. Elective backlog and recovery

![Elective wait change by country](figures/05_elective_change_by_country.png)

Waits roughly doubled (+75% to +125%) in 18 of 32 countries between 2019 and 2021. All five Western Pacific countries rose far less (+19% to +39%); Ireland, the Netherlands, Germany and France rose more, France most (from 9.8 to 31.4 weeks).

![Nordic and German waits](figures/06_nordic_germany_elective.png)

Denmark, Finland, Germany and Sweden were back within 10% of their 2019 level by 2022 Q3, and Norway by 2022 Q4.

![UK vs EU elective waits](figures/07_uk_vs_eu_elective.png)

UK waits were 1.1 weeks shorter than the EU average in 2019 but 4.0 weeks longer in 2024, having overtaken it in 2022.

### 3. Health spending

![UK vs EU spending](figures/08_uk_vs_eu_spend.png)

The UK spent 86–87% of the EU average per person in every year; the dollar gap widened from USD 680 to USD 820 because both grew about 23%. Only Spain and Italy spent less. Weighting EU countries by population narrows the gap to 5%.

### 4. Workforce under strain

![Burnout by year](figures/09_burnout_by_year.png)

Burnout rose from 58.1 in 2018 to a peak of 72.3 in 2022 and fell to 63.7 in 2024. Vacancy rates peaked at 11.1% in the same year.

![Vacancy vs burnout](figures/10_vacancy_vs_burnout.png)

Each extra point of vacancy goes with about 1.2 more burnout points (r = 0.58); the link holds within each year (r = 0.35 to 0.49) and after removing region and year effects (r = 0.50).

![UK vs EU vacancy](figures/11_uk_vs_eu_vacancy.png)

![Burnout change, high-income countries](figures/12_burnout_change_high_income.png)

UK burnout fell 4.2 points between 2022 and 2024, against an average fall of 8.8 in the other 18 high-income countries; in 2024 the UK had the highest burnout of the group.

### 5. Long-running disease trends

![Cardiovascular disease and diabetes by WHO region](figures/13_cvd_diabetes_by_who_region.png)

Recorded cardiovascular disease and diabetes rose steadily in every WHO region (about 0.15 and 0.12 points a year) with no pandemic break. Cardiovascular levels differ mainly with population age (crude rate); diabetes is age-adjusted, and its highest region (Eastern Mediterranean) is Egypt alone.

![Cancer incidence, high vs low income](figures/14_cancer_high_vs_low_income.png)

Recorded cancer incidence rose 3.5% in high-income countries and fell 11.3% in low-income ones, where all four countries fell. Because "recorded" depends on diagnosis and registration, the fall more likely signals weaker detection than less cancer.

### 6. Strain, recovery and efficiency (core objective)

![Associations: all regions vs within countries](figures/15_associations_pooled_vs_within.png)

A region's resources do not tell you its strain. Links seen across all regions vanish when regions are compared within the same country and year, where every correlation is between −0.03 and +0.06: for example more staff with shorter waits (r = −0.29) and more vacancies with poorer A&E (r = −0.42). Strain therefore has to be measured directly.

![Strain score by quarter](figures/17_strain_score_by_quarter.png)

The strain score averages five standardised indicators (ICU occupancy, A&E 4-hour reversed, elective wait, vacancy, burnout). It peaked in the recovery phase (0.68, against −0.61 before the pandemic). No region-quarter reached the *act* band (1.0 or more) before the pandemic, against 23.9% in recovery.

![Most strained regions, 2024 Q4](figures/18_most_strained_2024q4.png)

In 2024 Q4, 7 of the 10 most strained regions were in the UK, led by GBR-R05 (1.26), driven mainly by very high vacancy and burnout. 26 regions were among the most strained in at least 75% of all quarters (persistent pressure); 13 were strained only during the acute phase (temporary).

![Recovery by country](figures/19_recovery_by_country.png)

ICU occupancy recovered everywhere, but only 19 regions were back within 10% of 2019 on both A&E and elective waits (7 of them in Finland); 113 were back on neither, including all 16 low-income regions.

![Efficiency by country](figures/20_efficiency_by_country.png)

Spending and staffing explain half of the differences in outcomes between countries. New Zealand and Finland achieve the most for their resources (+0.82); Brazil (−0.79) and Italy (−0.77) the least; the UK slightly better than expected (+0.16).

### 7. Capacity, supplies, waste and procurement (Optiva demo)

![Stock and expiry under the usual ordering rule](figures/24_synthetic_stock_and_expiry.png)

**Baseline (synthetic data).** Under a common just-in-case ordering rule (order for the busiest month of the past year, plus 20%), test kits hold 12–18 weeks of stock. 5.0% of test-kit demand was written off over 2018–2024, peaking at 15.9% in 2022 as orders kept following the 2020 surge. Infusion sets and reagent kits hold about 7 weeks of stock without expiring.

![Supply forecast accuracy](figures/26_supply_forecast_accuracy.png)

**Forecasts (Step 5).** Optiva's supply forecasts, 1–7 weeks ahead, cut weighted error by 10–34% against the best simple baseline in the 2024 test year (test kits: 11.0% vs 16.6%). They are just as accurate for regions the model never saw. ICU occupancy forecasts beat "same as this week" by 13% four weeks ahead (1.40 vs 1.61 points).

![GBR-R05 ICU forecast](figures/28_gbr05_icu_forecast.png)

For the demo region GBR-R05, the model forecasts about 87% ICU occupancy through January 2025, above the 85% target. The comparison of forecast-based ordering against the usual rule follows in Step 6.

### 8. Environmental impact (Optiva demo)

_To follow after Steps 5–7._

## Method notes

- Group figures are means across region-quarters (or region-years), so each region counts equally. Country comparisons average each country first, then average countries equally; the EU average is the mean of the 10 EU members.
- Phases follow `date.pandemic_phase`: pre-pandemic 2018 Q1–2020 Q1, acute 2020 Q2–2021 Q3, recovery 2021 Q4–2022 Q4, post-pandemic 2023 Q1–2024 Q4.
- "Similar" elective change = a rise of 75–125%; "recovered" elective wait = first quarter at or below 110% of the country's 2019 average; "returned" respiratory illness = first quarter after the peak at or below the pre-pandemic mean.
- Strain score = mean of five standardised indicators (act ≥ 1.0); recovery = within 10% of the region's 2019 level in 2024; efficiency = actual minus expected outcome index given log spending and staff per 1,000.
- Synthetic operational data: weekly, anchored to the challenge values; see `synthetic_data_dictionary.md`.
- Full measures, filters and periods for each finding: `methodology.md` §3–5.

## Caveats

- All data is simulated. Mortality, cardiovascular and cancer measures are crude rates, so levels reflect population age.
- Correlations are associations, not causes.
- The Eastern Mediterranean and South-East Asia regions contain one country each.
