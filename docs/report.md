# Optiva: Analytical Report

_Healthcare capacity, supplies and waste · 10Alytics Global Hackathon 2026, Health track._

> Synthetic data: all figures are simulated for this challenge and do not describe any real health system.

Team DAYTAH (Ameerah, Damilare, Obinna). Every number comes from the notebooks in `notebooks/` (01–06); measures, filters, periods and formulas are in the method notes below and in `methodology.md`. The Optiva app presents the same results.

## Executive summary

1. **The acute shock was absorbed, but the worst strain came after it.** ICU occupancy rose from 72.3% before the pandemic to 81.8% in the acute phase (+9.5 points) and was back to 72.2% after it. A&E 4-hour performance hit its low later, in 2022 Q3 (64.6%), during the recovery phase, and in 2024 Q4 was still 8.9 points below its pre-pandemic level (72.2% vs 81.1%).
2. **Elective recovery split.** Average waits rose from 9.0 weeks in 2019 to 17.0 in 2021. The Nordics and Germany were back near their 2019 levels by late 2022; the UK was still at twice its 2019 level in 2024 (15.5 weeks), 4.0 weeks longer than the EU average.
3. **The UK spends less and its workforce is more strained.** UK health spending was 86% of the EU average per person (USD 4,781 vs USD 5,537 a year). UK vacancy rates were higher than every EU country in every year (13.6% vs an EU average of 7.2% in 2024), and UK burnout fell 4.2 points after 2022, the smallest fall among the 19 high-income countries.
4. **Few regions fully recovered, and resources explain little of who did.** Only 19 of 212 regions were back within 10% of their 2019 A&E and elective-wait levels in 2024, all in high-income countries. Pre-pandemic resources explain about a quarter of the differences, and none within countries. In 2024 Q4, 7 of the 10 most strained regions were in the UK.
5. **Freeing up capacity and ordering by forecast serve more patients without consuming more (Optiva demo).**
   - **ICU:** the 9 regions forecast above the 85% target can get back to it by cutting average stays by 0–4% (4.4 hours per stay at most). Buying the same capacity would take 128 beds, about USD 173 million and at least 3,660 t CO₂e.
   - **Supplies:** ordering by forecast held a third of the stock of the usual rule in 2024 and cut test-kit write-offs from 2.05% to 0.27% of use. That avoided about USD 2.1 million of write-offs and 14 t of waste. In exchange, it ran short on 0.005–0.05% of use.

**Headline recommendation.** Treat recovery as a problem of releasing capacity, not only buying it. Target the regions where strain outlasted the acute phase (A&E performance, elective backlogs, vacancies), act first on options that free up existing capacity and retain staff, and track every action against its baseline. This is the loop Optiva is built to support: in the demo it closes every forecast ICU gap without buying a bed, and cuts stock held by two-thirds. The data shows associations, not causes, so each action needs to be tested and reviewed.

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

UK vacancy rates were above every EU country in every survey year: 12.9% on average over 2018–2024, against 7.8% for the EU average. The UK peaked at 16.7% in 2022 and was still at 13.6% in 2024, against 7.2% for the EU.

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

### 7. Capacity, supply availability, wastage and procurement (Optiva demo)

![Stock and expiry under the usual ordering rule](figures/24_synthetic_stock_and_expiry.png)

**Baseline (synthetic data).** Under a common just-in-case ordering rule (order for the busiest month of the past year, plus 20%), test kits hold 12–18 weeks of stock. 5.0% of test-kit demand was written off over 2018–2024, peaking at 15.9% in 2022 as orders kept following the 2020 surge. Infusion sets and reagent kits hold about 7 weeks of stock without expiring.

![Supply forecast accuracy](figures/26_supply_forecast_accuracy.png)

**Forecasts (Step 5).** Optiva's supply forecasts, 1–7 weeks ahead, cut weighted error by 10–34% against the best simple baseline in the 2024 test year (test kits: 11.0% vs 16.6%). They are just as accurate for regions the model never saw. ICU occupancy forecasts beat "same as this week" by 13% four weeks ahead (1.40 vs 1.61 points).

![GBR-R05 ICU forecast](figures/28_gbr05_icu_forecast.png)

For the demo region GBR-R05, the model forecasts about 87% ICU occupancy through January 2025, above the 85% target.

**Strain flags (Step 6).** Each week, every region gets a normal / watch / act level for ICU (forecast vs the 85% target), A&E and elective waits (vs the region's 2019 level), staff (vs other regions) and supplies, each with its reason. On 30 December 2024, 141 of 212 regions had at least one *act* flag. Most were driven by elective waits, which were still more than 20% above 2019 in 122 regions. 9 regions were forecast above the ICU target.

![ICU early-warning accuracy](figures/30_icu_warning_accuracy.png)

Four weeks ahead, the ICU *act* flag caught 61% of the weeks above 85% in 2024, and 71% of its flags came true, against 57% and 64% for "occupancy is high now". The edge grows with the warning time.

![GBR-R05 ICU options](figures/31_gbr05_icu_options.png)

**Recommendations: free up → reallocate → buy.** For GBR-R05, Optiva compares three options over the 4-week forecast window:
- **Shorter stays:** a 10% shorter average ICU stay frees 74 beds and saves about USD 4.2 million and 192 t CO₂e.
- **Staff idle beds:** reopening 79 idle, equipped beds with nurses from other UK regions below target costs about USD 1.8 million.
- **Add beds:** 21 new beds cost USD 28 million and at least 600 t CO₂e, and need 118 more nurses.

The free-up-first plan needs only a 2.3% cut (about 2 hours per stay).

![Stay cut needed](figures/32_icu_stay_cut_needed.png)

The same holds for all 9 regions forecast above target. Stay cuts of 0–4% close every gap. Over 4 weeks this saves about USD 5.9 million, 269 t CO₂e and 4.6 t of waste, compared with 128 beds and about USD 173 million to buy the same capacity.

![GBR-R05 test-kit stock](figures/33_gbr05_test_kit_stock.png)

**Forecast-based ordering.** Optiva orders the forecast use until the next delivery, plus a safety stock that would have covered 99% of the forecast misses in 2023, minus the stock still usable before it expires. Replayed through 2024 from the same starting stock as the usual rule, it held GBR-R05's test-kit stock at about 3 weeks instead of 12.

![Ordering by item](figures/34_ordering_by_item.png)

Across all 212 regions, Optiva held 2.5–3.8 weeks of stock against 7.2–12.6. Test-kit write-offs fell from 2.05% to 0.27% of use, and every kit Optiva wrote off had been bought under the usual rule. In exchange, it ran short on 0.005–0.05% of use (73 of 33,708 region-item-weeks), where the usual rule never did.

![Safety-stock trade-off](figures/35_service_level_tradeoff.png)

A safety-stock dial sets this trade-off. Against the usual rule without its 20% padding, Optiva still holds less than half the stock. At the end of 2024, Optiva would place almost no orders in the next cycle, against 10 million units under the usual rule. It also suggests 11 transfers that move 36,992 test kits due to expire in 4 southern-hemisphere regions (in their summer) to same-country regions that will use them in time.

### 8. Environmental impact (Optiva demo)

![Environmental impact](figures/36_environmental_impact.png)

Closing the 9 forecast ICU gaps by building beds would add about 3,660 t CO₂e from construction alone (3,220–4,110 t). Optiva's plan instead avoids about 269 t over 4 weeks (46–385 t), because patients ready to leave ICU move to a ward bed-day with a smaller footprint. In 2024, ordering by forecast cut the waste from expired stock from about 17 t to 2 t (ranges 10–66 t and 1–9 t), because expiry fell for short-shelf-life test kits.

Priced with sourced factors (`data/reference/footprint_factors.csv`, methodology §8). Ranges use the low and high factor values.

| Action | Cost | Waste | CO₂e |
| --- | --- | --- | --- |
| ICU plan for the 9 regions above target (shorter stays, 4 weeks) | USD 5.9 million saved | 4.6 t avoided | 269 t avoided |
| Alternative: add 128 ICU beds | USD 173 million capital (139–208 million) | not counted | ≥ 3,660 t from construction (3,220–4,110 t) |
| Ordering by forecast, 2024: write-offs avoided | USD 2.1 million (0.9–3.2 million) | 14 t (9–58 t) | 32 t |
| Ordering by forecast, 2024: less stock held | USD 32 million less tied up (21–61 million) | — | — |
| Ordering by forecast, 2024: less bought (mostly one-off) | USD 31 million (21–61 million) | — | 6,700 t (6,400–10,500 t) |

**How to read this.**
- ICU savings come from moving bed-days from ICU to a ward: 93 kg CO₂e and 1.6 kg of waste less per bed-day (Prasad et al. 2021).
- Construction CO₂e covers the bed space only, so it is a lower bound.
- The CO₂e of supplies is the embodied footprint of the units not bought or not wasted. Test kits use a plastic-only value, so their CO₂e is understated.
- Several factors rest on a single study or a practitioner estimate. All are listed with their sources.

## Actionable insights

Recommendations for the board, framed for this scenario. Each one names the evidence behind it and what the data cannot show.

1. **Put recovery effort where strain outlasted the shock.**
   - **Evidence:** in 2024 Q4, 7 of the 10 most strained regions were in the UK. They are driven mainly by vacancy and burnout (average z-scores of 2.1 and 1.2, against 0.7 each for ICU occupancy and waits).
   - **Action:** prioritise workforce retention and the elective backlog in these regions, rather than acute capacity.
   - **Caveat:** the strain score is partly built from vacancy and burnout, so this identifies where pressure is, not what caused it.
2. **Free up ICU capacity before buying it.**
   - **Evidence:** every region forecast above 85% can return to target with stays 0–4% shorter. Buying the gap would cost USD 173 million and 717 nurses who would have to be recruited.
   - **Action:** start with daily discharge planning for patients ready to leave ICU.
   - **Caveat:** the effect assumes ward beds are free downstream. It is bounded by, but not proven by, the published 12.8% of avoidable ICU time, so pilot it in one region and track it.
3. **Order supplies by forecast, starting with short-shelf-life items.**
   - **Evidence:** test-kit write-offs fell from 2.05% to 0.27% of use, and stock held fell by about two-thirds.
   - **Action:** set safety stock to cover 99% of past forecast misses, and review shortfalls monthly.
   - **Caveat:** the usual rule is an assumed status quo, and the forecasts learn rules built into the synthetic data. Run the forecast-based rule alongside current ordering for a quarter before switching.
4. **Move stock that will expire to regions that will use it.**
   - **Evidence:** at the end of 2024, 37,360 test kits were due to expire in 4 southern-hemisphere regions. Eleven same-country transfers would use 36,992 of them in time.
   - **Caveat:** transport cost and emissions are not counted.
5. **Treat vacancies and burnout as one problem.**
   - **Evidence:** they move together (r = 0.58). The link holds within each year and after removing region and year effects.
   - **Action:** target retention in the highest-vacancy regions.
   - **Caveat:** the data cannot say whether vacancies drive burnout or burnout drives vacancies.
6. **Learn from the systems that recovered.**
   - **Evidence:** Denmark, Finland, Germany, Sweden and Norway were back within 10% of their 2019 waits by late 2022, while the UK and France were not.
   - **Action:** compare how those systems manage their waiting lists before copying anything.
   - **Caveat:** the dataset has no policy variables, so it shows who recovered, not why.
7. **Read falling disease rates as a detection question first.**
   - **Evidence:** recorded cancer incidence fell 11.3% in low-income countries while rising in high-income ones.
   - **Action:** invest in diagnosis and registration before reading falls as improvement.
   - **Caveat:** recorded rates depend on detection, and the crude rates also reflect population age.
8. **Track every action against a baseline and a comparison.**
   - **Action:** use Optiva's tracker to record each action's baseline, target, owner and review date.
   - **Caveat:** compare with similar regions or the same weeks last year, because a before-and-after change alone does not prove the action worked.

## Method notes

**Headline numbers.** The measure, filter, period and formula behind each number in the executive summary.

| Finding | Number | Measure | Filter / cut | Period | Formula |
| --- | --- | --- | --- | --- | --- |
| 1 | ICU 72.3% → 81.8% → 72.2% | `icu_occupancy_pct` | All 212 regions | Pre-pandemic (2018 Q1–2020 Q1), acute (2020 Q2–2021 Q3), post (2023 Q1–2024 Q4) | Mean of region-quarters in each phase |
| 1 | A&E low 64.6% (2022 Q3); 72.2% vs 81.1% | `ed_4hr_pct` | All regions | Each quarter; 2024 Q4 vs pre-pandemic phase | Quarterly mean; lowest quarter; difference |
| 2 | Waits 9.0 → 17.0 weeks | `elective_wait_weeks` | All regions | 2019 vs 2021 | Annual mean of region-quarters |
| 2 | Nordics and Germany back by late 2022 | `elective_wait_weeks` | SWE, NOR, DNK, FIN, DEU | 2021 Q1–2024 Q4 | First quarter at or below 110% of the country's 2019 mean |
| 2 | UK 15.5 weeks, twice 2019; +4.0 vs EU | `elective_wait_weeks` | UK vs the 10 EU members | 2019 and 2024 | Country annual means; EU = unweighted mean of members |
| 3 | UK spend 86% of EU (USD 4,781 vs 5,537) | `health_spend_per_capita_usd` | UK vs EU members | 2018–2024 | Country means over the period; ratio |
| 3 | UK vacancy 13.6% vs EU 7.2% | `vacancy_rate_pct` | UK vs EU members | Survey year 2024 (all years for "every year") | Country means of region values |
| 3 | UK burnout −4.2, smallest fall | `burnout_index` | 19 high-income countries | 2022 vs 2024 | Country mean change |
| 4 | 19 of 212 regions recovered | `ed_4hr_pct`, `elective_wait_weeks` | All regions | 2024 vs each region's 2019 | A&E ≥ 90% and waits ≤ 110% of the region's 2019 mean |
| 4 | Resources explain about a quarter, none within countries | Recovery gap; 2019 resources | All regions | 2019 → 2024 | OLS R² = 0.25; correlations within country-years −0.03 to +0.06 |
| 4 | 7 of the 10 most strained regions in the UK | Strain score | All regions | 2024 Q4 | Mean of five z-scores (ICU, −A&E, waits, vacancy, burnout) |
| 5 | 9 regions back to 85% with 0–4% shorter stays | Synthetic weekly ICU data and forecasts | Regions with forecast peak > 85% | 4 weeks from 30 Dec 2024 | Stay cut = (B − 0.85 × staffed beds) ÷ B, where B = forecast peak beds in use |
| 5 | Buying instead: 128 beds, USD 173m, ≥ 3,660 t CO₂e | As above, plus published factors | Same 9 regions | One-off | Beds = gap rounded up per region; × USD 1.353m and × 28.6 t per bed |
| 5 | A third of the stock; test-kit write-offs 2.05% → 0.27%; USD 2.1m and 14 t avoided | Synthetic supplies; 2024 replay | 212 regions × 3 items | 2024, same starting stock | Weeks of stock = average stock ÷ average weekly use; write-offs ÷ use; units × published factors |
| 5 | Shortfalls on 0.005–0.05% of use | Synthetic supplies; 2024 replay | 212 regions × 3 items | 2024 | Unmet units ÷ use, by item |

**General rules.**


- Group figures are means across region-quarters (or region-years), so each region counts equally. Country comparisons average each country first, then average countries equally; the EU average is the mean of the 10 EU members.
- Phases follow `date.pandemic_phase`: pre-pandemic 2018 Q1–2020 Q1, acute 2020 Q2–2021 Q3, recovery 2021 Q4–2022 Q4, post-pandemic 2023 Q1–2024 Q4.
- "Similar" elective change = a rise of 75–125%; "recovered" elective wait = first quarter at or below 110% of the country's 2019 average; "returned" respiratory illness = first quarter after the peak at or below the pre-pandemic mean.
- Strain score = mean of five standardised indicators (act ≥ 1.0); recovery = within 10% of the region's 2019 level in 2024; efficiency = actual minus expected outcome index given log spending and staff per 1,000.
- Synthetic operational data: weekly, anchored to the challenge values; see `synthetic_data_dictionary.md`.
- Decision logic (Step 6): strain rules, ICU options and the ordering replay are defined in `methodology.md` §7; footprint factors and sources in §8. Optiva's safety stock is set from 2023 forecast errors only, and 2024 is the test year.
- Full measures, filters and periods for each finding: `methodology.md` §3–5.

## Caveats

- All data is simulated. Mortality, cardiovascular and cancer measures are crude rates, so levels reflect population age.
- Correlations are associations, not causes.
- The Eastern Mediterranean and South-East Asia regions contain one country each.
- The usual ordering rule is an assumed status quo; footprint factors come from different countries and studies, and costs vary widely by country.
