# Beyond Fire Counts · Explanatory visualisations

**Phase 3 handoff for TerraGuard Analytics**

The four standalone figures follow Mei Chen's 2027 preparedness decision
from the national impact comparison to places, environments and prevention
priorities. The notebook keeps the exploration references, design decisions,
exact aggregate inputs and validation queries. [Business definition](./_03_business_definition.md) ·
[Executed notebook](../_03_notebooks/_02_nb_explanatory.ipynb)

## Primary figures

| Agreed question | Action title, answer and figure design |
| --- | --- |
| **Q1. Has the reduction in recorded fire frequency been accompanied by a reduction in burned area?** | **Plan for impact as fire counts fall.** From 2006–2015 to 2016–2025, mean annual fire counts fell from 23,152 to 11,044 (−52.3%) while mean annual reported area rose from 81,859 to 144,287 ha (+76.3%). Equal-decade clustered columns replace the annual lines. Each measure uses its own earlier value as index 100 and keeps the original annual values on the bars. [Q1 primary](../_05_analysis/_02_explanatory/q1_frequency_impact.png) |
| **Q2. Which geographical priorities persist beyond exceptional fire years?** | **Keep Guarda on the preparedness shortlist.** Guarda retains an area rank of first or second across all three views. Coimbra and Castelo Branco fall when 2017 is set aside. Porto stays eleventh by area despite ranking first by recent fire count. Paired dots compare the complete recent ranks with the separate sensitivity, against the full national rank scale. A compact side column restores the historical benchmark and another gives recent fire counts and ranks. [Q2 primary](../_05_analysis/_02_explanatory/q2_geographical_priorities.png) |
| **Q3. Which combinations of weather and terrain are associated with a higher proportion of large fires?** | **Review dryness and steep terrain at high FWI.** At FWI ≥30, 4.79% on slopes above 20% reached 100 ha, versus 1.26% on slopes of 10% or less. The corresponding low- and high-humidity shares are 3.42% and 0.60%. Two aligned, zero-based bar panels preserve all intermediate strata, use a single rate scale and label every denominator. [Q3 primary](../_05_analysis/_02_explanatory/q3_weather_terrain.png) |
| **Q4. Which recorded ignition causes warrant particular prevention attention under adverse fire-weather conditions?** | **Investigate pasture burns and arson-related fires.** At FWI ≥30, the pasture-management group reaches 8.82% and the arson-related group contributes 225 large fires versus 54. Keep the two source groups from the broader exploration and separate the within-group percentage dots from high-FWI count bars. Direct labels give both the numerator and denominator, and the footer gives group-classification coverage. [Q4 primary](../_05_analysis/_02_explanatory/q4_cause_weather.png) |

### Numerical checks and limits

**Q1.** There were 231,524 prior-decade and 110,444 recent-decade records.
Annual means use ten years per decade and the reported totals are
818,589.05 and 1,442,872.56 ha. The comparable estimates are 84,956 and
144,406 ha/year. Omitting 2017 leaves 89,438 recent records and 100,328
reported ha/year across nine years, **22.6% above 2006–2015**. The earlier
EDA comparison used 2001–2015 as its historical baseline. The agreed
equal decades answer a different comparison. Reporting changes may affect
the observed volume. [Q1 figure](../_05_analysis/_02_explanatory/q1_frequency_impact.png)

| Q2 ignition district | 2006–2015 area rank | 2016–2025 area rank | Recent rank without 2017 | Recent fire count and rank |
| --- | ---: | ---: | ---: | --- |
| Guarda | 1 | 2 | 1 | 3,004 · #14 |
| Coimbra | 14 | 1 | 6 | 3,221 · #13 |
| Castelo Branco | 11 | 3 | 5 | 3,467 · #12 |
| Porto | 7 | 11 | 11 | 24,501 · #1 |

Ranks cover all 18 mainland districts. The four examples show persistent
high area, exceptional-year sensitivity or high volume. Estimated area
preserves the displayed ranks in both recent scenarios. In the prior
decade it moves Coimbra from 14th to 13th in the national ranking. Geography refers to the point of
ignition. [Q2 figure](../_05_analysis/_02_explanatory/q2_geographical_priorities.png)

| Q3 separate stratum | FWI <30 | FWI ≥30 |
| --- | ---: | ---: |
| Alert humidity <40% | 68/5,021 · 1.35% | 424/12,414 · 3.42% |
| Alert humidity 40–<60% | 67/15,624 · 0.43% | 133/8,470 · 1.57% |
| Alert humidity ≥60% | 42/22,069 · 0.19% | 32/5,374 · 0.60% |
| Mean origin slope ≤10% | 28/16,800 · 0.17% | 165/13,085 · 1.26% |
| Mean origin slope >10–20% | 56/15,983 · 0.35% | 205/8,601 · 2.38% |
| Mean origin slope >20% | 93/9,931 · 0.94% | 219/4,572 · 4.79% |

Each panel uses the applicable 68,972 June–September 2016–2025 records
with daily FWI, reported area and the relevant contextual variable.
Within FWI ≥30, the steep versus gentle slope contrast holds in
2016–2020 (144/3,055 vs 98/7,904) and 2021–2025 (75/1,517 vs 67/5,181).
Estimated area preserves the slope endpoint numerators. One dry,
high-FWI record crosses the threshold under estimated area. FWI
incorporates weather, and the panels represent separate stratifications.
The rates describe recorded fires reaching a size threshold. Ignition
risk needs exposure data. [Q3 figure](../_05_analysis/_02_explanatory/q3_weather_terrain.png)

| Q4 recorded group | FWI <30 | FWI ≥30 | Without 2017, <30 / ≥30 |
| --- | ---: | ---: | --- |
| Queimadas para gestão de pasto para gado | 24/1,238 · 1.94% | 54/612 · 8.82% | 20/1,085 · 1.84% / 40/510 · 7.84% |
| Incendiarismo - Imputáveis | 71/7,672 · 0.93% | 225/6,127 · 3.67% | 62/6,866 · 0.90% / 179/5,068 · 3.53% |

The chart uses the same June–September period and FWI/area-complete cohort
as Q3, then selects the two source cause groups. Substantive groups cover
21,657/42,714 records (50.7%) below FWI 30 and 16,181/26,258 (61.6%) at
FWI ≥30. Across all recent months, they cover 63,409/110,444 events
(57.4%) and 1,224,537/1,442,873 ha (84.9%). The arson-related group accounts
for 570,616 ha (39.5% of all recent reported area). Estimated area preserves
the displayed Q4 case counts. Coverage gaps and other differences across
recorded groups limit interpretation. [Q4 figure](../_05_analysis/_02_explanatory/q4_cause_weather.png)

## Candidate headline indicators

| Indicator | Evidence or status |
| --- | --- |
| Annual fire count change | **−52.3%** · 23,152.4 to 11,044.4 events/year |
| Annual reported burned-area change | **+76.3%** · 81,858.91 to 144,287.26 ha/year |
| Recent hectares attributable to fires ≥1,000 ha | **72.59%** · 1,047,419 of 1,442,873 reported ha |
| Recent fires ≥1,000 ha | **182** · **0.165%** of 110,444 events |
| Recent hectares attributable to Florestal records | **98.96%** · 1,427,907 of 1,442,873 reported ha |
| Observed recent pooled share of fires ≥100 ha | **0.893%** · 986 of 110,444 events |
| Fictional 2027–2031 pooled share ambition | **≤0.70%** · a **21.6%** relative reduction from the unrounded observed baseline |

Use the sum of qualifying events divided by the sum of all recorded events
for both pooled shares. The target is a fictional strategic assumption for
an outcome TerraGuard aims to support. Future actuals, feasibility and effects
remain outside the analysis. Keep both the observed period and the assumption
label visible in any later target comparison.

## Two alternatives and Power BI implementation

| Figure | Native Power BI approach to review in the next phase |
| --- | --- |
| Q1 grouped columns | Use a clustered column chart with period on the category axis and two index measures. Label the original annual means, or add an adjacent numeric comparison if the native label cannot show both. A two-period line visual can carry the slopegraph if both baseline labels remain legible. |
| Q2 rank dots | Use a native matrix with district rows, area rank by scenario and recent counts/rank. Highlight Guarda and label the 2017 scenario. Rank against all 18 before restricting the displayed districts. A native scatter can be evaluated when the exact dot layout is important. |
| Q3 grouped bars | Use two clustered bar visuals linked to the same FWI colours, category order and rate scale. Carry case counts and denominators in labels, a compact table or tooltips with a visible summary. The matrix alternative maps to a native matrix with conditional fill on a common scale. |
| Q4 paired dots and count bars | Use two aligned native visuals, with clustered share bars for the paired comparison if the dot labelling is awkward. Keep the high-FWI count on a separate axis with the same cause ordering. Add visible coverage text. |

- **Q1 indexed slopegraph.** Opposing slopes communicate the direction
  quickly and suit Mei Chen's preference. The two series start at the
  same index, which requires separate labels for the underlying annual
  measures. Conventional clustered columns make index magnitudes easier to
  read against a zero baseline. Prefer the slopegraph for the future page
  if both starting labels can be kept legible. Use the primary columns if
  layout or format makes them clearer. [Q1 alternative](../_05_analysis/_02_explanatory/q1_alternative.png)
- **Q3 conditional-formatting matrix.** A common 0–5% scale makes high
  cells easy to find, and each cell keeps the identical percentage and
  case denominator. Colour intensity is harder to compare precisely than
  aligned bar lengths. Prefer the primary bars for comparison and use
  the matrix for compact, exact lookup. Both preserve the same 12 values
  and thresholds. [Q3 alternative](../_05_analysis/_02_explanatory/q3_alternative.png)

The six figures use charcoal and green, restrained comparisons, concise
action titles, numerical reasons, descriptive titles, units and sources.
Zero-based bars preserve magnitude comparisons. Q2 and Q4 include explicit
decision annotations. The alternative formats answer the same questions
with the same data and make the trade-offs visible. The Power BI approaches
are planning options. [Reference review](./_02_powerbi_reference_review.md)

## Recommendations

1. **Track impact with volume.** TerraGuard can track reported hectares and
   the pooled large-fire share alongside recorded counts. Use the historical
   benchmarks to interpret each outcome.
2. **Prioritise recurring geographical reviews.** Include Guarda and use
   exceptional-season scenarios in reviews for Coimbra and Castelo Branco.
3. **Build context into preparedness intelligence.** Include daily FWI and
   separate humidity and origin-slope comparisons when flagging historically
   higher-impact recorded contexts.
4. **Investigate two prevention priorities.** Review weather-sensitive
   pasture practices with land managers and review the larger arson-related
   burden with appropriate partners. Report observed classification,
   coverage and absolute counts.

TerraGuard can control its review schedule, metrics and products. These
actions aim to influence preparedness and prevention outcomes, which
depend on customers and other conditions. The evidence supports neither
causal effects nor predicted savings.

## Reproduction and source

Run locally in the pinned environment from the repository root.

~~~bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 _03_notebooks/_02_nb_explanatory.ipynb
~~~

The clean-kernel run completed all nine code cells in about 5.5 seconds.
The six 2046 × 1188 PNGs matched the notebook images byte for byte and
were inspected as rendered figures. The notebook checked the two
alternative pairs' shared inputs and reconciled the figures to the EDA
counts, ranks and denominators. SHA-256 verified all 323 protected data,
reference, code, prior chart and dependency files. The dependency
compatibility check passed.

Portuguese Rural Fire Database v3, Rui Lopes Almeida, Sofia Cerasoli and
Abílio Pacheco Pereira, CC BY 4.0. Phase 3 filters and aggregates the
prepared BI projection. [PRFD v3 release](https://doi.org/10.5281/zenodo.24064308) ·
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
