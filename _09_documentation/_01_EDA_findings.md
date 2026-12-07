# FOGOS exploratory findings

**NOVA IMS · Analyzing and Visualizing Data · Phase 1 handoff**

## Executive summary

Recent recorded fires are numerous in different places from where the most
hectares burned. Porto recorded 22.2% of fires in 2016–2025 and 4.0% of
reported area. Coimbra recorded 2.9% of fires and 15.2% of area. Across the
110,444 recent records, the largest 1% account for 89.75% of reported
hectares and 89.71% of estimated hectares. The geographic and concentration
results support distinct candidate questions about event volume and large
fires. The record area of 2017 drives the direction of the recent comparison
in mean annual hectares.

The 2014–2025 operational cohort supports first-intervention comparisons by
weather, district and proximity. Early intervals are highly concentrated at
12 minutes, and the reported and estimated overlap fields classify recent
events very differently. Treat those fields as measurement questions before
using them as indicators of performance or capacity.

## Population and definitions

| Working period | Records | Main use |
| --- | ---: | --- |
| 1980–2025 | 824,488 | Historical patterns, coverage and era differences |
| 2001–2025 | 494,712 | Modern operating context and the response measurement break |
| 2014–2025 | 139,475 | Response with nearly complete first-intervention timestamps |
| 2016–2025 | 110,444 | Recent strategic context |

The periods overlap. One row represents one recorded event. Analyses use all
applicable records. Reported event hectares are the primary impact measure.
Upstream estimates are used for sensitivity and for duration where historical
zeros or missing values matter. Estimated duration includes correction and
imputation. Hectares attributed to the ignition place sum event footprints
and can count a place more than once. Magnitude in hectares differs from
ecological severity. Stored response minutes and subtractions of UTC
timestamps are compared explicitly before interpreting response. See the
notebook for bin definitions, exclusions, counts and percentile calculations.
[EDA notebook, §1–9](../_03_notebooks/_01_nb_EDA.ipynb)

## Principal findings

| Dimension | Evidence and interpretation | Exploratory figure |
| --- | --- | --- |
| Annual frequency and impact | From 2001–2015 (384,268 events) to 2016–2025 (110,444), mean annual records dropped from 25,618 to 11,044 and mean annual reported area went from 135,638 to 144,287 ha. Of the recent 1,442,873 ha, 539,921 ha (37.4%) belong to 2017. The other nine years averaged 100,328 ha/year, below the prior period mean. Annual volume and hectares correlate at 0.70 across the recent ten years and 0.50 across the prior 15. | §2 · [annual_frequency_impact.png](../_05_analysis/_01_EDA/annual_frequency_impact.png) |
| Season and UTC alert hour | July–September represented 59,447/110,444 recent events (53.8%) and 998,345/1,442,873 ha (69.2%). In 1980–2000 the respective shares were 75.8% of 329,776 records and 89.0% of 1,915,047 ha. The recent count peaks at 15:00 UTC (11,517 records, 10.4%), and area peaks in the 14:00 UTC bin (248,354 ha, 17.2%). This bins whole-event area by alert hour. | §2 · [seasonality_utc.png](../_05_analysis/_01_EDA/seasonality_utc.png) |
| District volume and area | Of 110,444 recent events and 1,442,873 ha, Porto had 24,501 events (rank 1) and 57,676 ha (rank 11), with a 0.04 ha median. Coimbra had 3,221 events (rank 13) and 219,609 ha (rank 1), with a 0.03 ha median. These rankings persist with estimated area. Coimbra, Guarda and Castelo Branco together account for 41.6% of hectares and 8.8% of events. In 2006–2015, Guarda led by area with 121,310/818,589 ha. Within recent Coimbra, 119 Arganil records account for 103,782/219,609 ha. | §3 · [district_frequency_impact.png](../_05_analysis/_01_EDA/district_frequency_impact.png) |
| Size and concentration | In 2016–2025, the median reported size is 0.06 ha and the mean is 13.06 ha. The 182 events at or above 1,000 ha account for 72.59% of hectares. Among 110,444 events, the largest 1,105, 5,523 and 11,045 account for 89.75%, 96.95% and 98.43% reported, versus 89.71%, 96.93% and 98.42% estimated. At 100 ha, classification counts change from 986 reported to 989 estimated. All size calculations keep zeros and extremes. | §4 · [burned_area_concentration.png](../_05_analysis/_01_EDA/burned_area_concentration.png) |
| Duration and area per hour | In 1980–2000, 87,591/329,776 reported durations equal zero. The mean reported rate was 46.90 ha/h, compared with 0.94 estimated. In 2014–2025 the reported median and P95 were 0.77 and 3.83 h among 139,435 filled values (21 zeros and 40 missing). Estimated duration covered all 139,475 records and had median 0.77 h and P95 3.78 h. Use estimated duration for working cross-era comparisons with the reported check alongside it. | §4 · [duration_area_rate.png](../_05_analysis/_01_EDA/duration_area_rate.png) |
| Environment | Of 110,443 recent events with daily FWI and reported hectares, 69/29,207 (0.24%) reach 100 ha with FWI below 10 versus 689/30,333 (2.27%) at FWI of at least 30. June–September shares are 7/6,250 (0.11%) and 589/26,258 (2.24%). Median estimated duration is similar in the two summer bands (0.67 and 0.70 h). Low versus high humidity quartiles show 2.24% versus 0.19% reaching 100 ha (27,611 events in each). Temperature, wind, altitude and slope comparisons are in the notebook. Precipitation requires verification of its accumulation window. | §5 · [weather_and_fire_outcomes.png](../_05_analysis/_01_EDA/weather_and_fire_outcomes.png) |
| First intervention | All 152,744 records in 2001–2005 have exactly 12 stored minutes and lack a first-intervention timestamp. In 2014–2025 the stored median is 12 min, mean 14.76 min, P90 26 min and P95 34 min across 139,475 records. P90 is 20 min in Coimbra (4,204 events) and 39 in Vila Real (9,060), and varies from 23 in 2014 to 29 in 2024 and 28 in 2025. Of 139,151 comparable timestamp pairs, 138,947 match the stored value exactly, including all 701 zero-minute records. Excluding zeros raises P90 to 27 min. The later milestones need separate audits. For example, 3,953/116,887 recent resolution pairs reverse the order of resolution and first intervention. | §6 · [operational_response.png](../_05_analysis/_01_EDA/operational_response.png) |
| Proximity and overlap | In 2014–2025, first-intervention P90 is 18 min below 2 km at positive distances (25,796 events), 30 min at 5–<10 km (43,215) and 39 min at 10–<20 km (10,261). Twelve events at 50 km or more include a 3,141 km maximum. Among 139,475 events, the estimated first-90-minute overlap count is zero for 127,006, while the reported field has 11 zeros. The reported count is exactly one higher for 129,131 events. The estimated zero and 1–4 overlap groups each have a 26-min P90 (127,006 and 12,419 events). | §7 · [station_proximity_overlap.png](../_05_analysis/_01_EDA/station_proximity_overlap.png) |
| Recorded cause | A substantive group is available for 63,409/110,444 recent events (57.4%), up from 99,678/384,268 (25.9%) in 2001–2015. The recent cohort has 35,212 explicitly indeterminate and 11,823 missing groups. Among substantive groups (1,224,537 reported ha), the source's Incendiarismo - Imputáveis category accounts for 18,088 events (28.5%) and 570,616 ha (46.6%). Natural causes account for 1,045 events (1.6%) and 111,019 ha (9.1%). Different coverage limits historical composition comparisons. | §8 · [cause_coverage_impact.png](../_05_analysis/_01_EDA/cause_coverage_impact.png) |

## Combined comparisons

- **District × month × impact.** Across both decades, the calendar covers all
  18 districts (231,524 events in 2006–2015 and 110,444 in 2016–2025). All
  five recent area-leading districts peaked in August in 2006–2015. In
  2016–2025, Coimbra peaked in October at 119,895/219,609 ha (54.6%), while
  Guarda peaked in August at 116,849/199,645 ha (58.5%). Coimbra recorded
  144,369 ha in 2017 alone (65.7% of its decade). Check year-by-year recurrence
  before using a pooled monthly peak as a calendar benchmark.
  [§9.1 · district_impact_calendar.png](../_05_analysis/_01_EDA/district_impact_calendar.png)
- **FWI × intervention × size.** In 2014–2025, 139,474 events have daily
  FWI, stored intervention minutes and reported hectares. At FWI ≥30, 264
  of 15,282 events (1.73%) reached 100 ha in the 0–10-minute band versus 158
  of 5,039 (3.14%) above 20 minutes. For June–September (87,671 complete
  cases), the same contrasts are 230/13,619 (1.69%) and 132/4,034 (3.27%).
  With estimated area, they are 1.69% and 3.30%. At FWI below 10, seasonal
  cells have only 1–5 large events and the ordering changes. The association
  identifies candidates for review and cannot estimate the impact of a
  faster response.
  [§9.2 · weather_response_large_fires.png](../_05_analysis/_01_EDA/weather_response_large_fires.png)
- **Distance × roads × response.** With the 2014–2025 road-density median
  of 249.24 m/ha as the split, P90 at 2–<5 versus 5–<10 km was 22 versus
  26 min above the median (36,653 and 13,647 events), and 26 versus 33 min
  at or below it (22,762 and 29,568 events). This supports investigating
  proximity within comparable contexts. Road density and proximity do not
  identify the response route. [§7 · station_proximity_overlap.png](../_05_analysis/_01_EDA/station_proximity_overlap.png)

## Candidate directions and questions

| Direction | Data-answerable candidate question | Decision relevance and explanatory option |
| --- | --- | --- |
| Seasonal preparedness | Which districts had peak burned-area months different from the national pattern in 2016–2025, and how did district peaks compare with 2006–2015? | Time regional readiness reviews using district-month area shares and the share attributable to the peak year. Paired heatmaps or small multiples. Check year-to-year recurrence (§2, §9.1). |
| Geographic planning | Where do districts rank differently by recorded volume and total hectares, and which rank gaps persist across both decades and area definitions? | Choose priorities for high event volume and high observed impact using volume and area ranks. Paired dots or a slopegraph. Ignition location and absent exposure denominators constrain interpretation (§3). |
| Large-fire preparedness | What share of recent hectares is in the largest 1%, 5% and 10% of records under both area definitions? | Decide whether to track rare high-impact fires separately. Cumulative share curve and exact cutoffs. The estimated series includes upstream imputation (§4). |
| Environmental intelligence | How does the share reaching 100 ha vary across daily FWI bands in recent recorded fires, and is the ordering retained in June–September? | Choose weather context for historical briefings using large-event counts and shares within bands. Aligned dots or lines. The denominator is recorded fires with FWI and area (§5). |
| Operational access | How does P90 stored first-intervention time vary across nearest-station distance bands and road-density groups in 2014–2025? | Choose access strata for a service review. Grouped dots with counts, median and P90. Nearest-station distance measures straight-line proximity (§6–7). |
| Joint operational review | Within daily FWI bands, how does the share reaching 100 ha vary across intervention-time bands, and which differences persist in June–September? | Identify incident strata for case review. Annotated heatmap of conditional shares and counts. Comparisons are observational and some cells are sparse (§9.2). |
| Prevention by recorded cause | Among events with a substantive cause group in 2016–2025, which groups account for the highest event and hectare shares? | Compare categories for prevention review. Paired dots for volume and hectares with separate classification coverage. Unclassified events can change the ranking (§8). |

## Phase 2 review

- Agree which decision the organisation needs to make, then choose the
  primary metric and a comparison period. Volume, hectares and response
  support different decisions. Review the dependence of recent area totals
  and district seasonality on exceptional years.
- Confirm the early 12-minute convention and whether the two overlap fields
  count the focal event in the same way. Their 90-minute windows can
  include fires after the intervention. For workload or capacity decisions,
  the available measures would need resource and dispatch context.
- Confirm which inputs the decision requires. Location-day exposure is
  needed for absolute risk. Actual responding stations, routes and dispatch
  logs are needed for route or staffing claims. The PRFD annex and audit
  files are candidates for record-level imputation and quality flags if
  those become important. These inputs were outside the Phase 1 analysis.

## Reproduction and attribution

Run from the repository root with the pinned environment. The notebook reads
the local BI Parquet and regenerates the eleven PNGs. All PNGs and displayed
outputs aggregate events by analytical group. The BI Parquet remains
Git-ignored pending explicit publication approval.

~~~bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 _03_notebooks/_01_nb_EDA.ipynb
~~~

The final clean-kernel run took approximately 8.3 seconds wall time.
All 13 code cells ran successfully. The notebook reconciles applicable
event, area and complete-case totals. Each of the 11 exported PNGs matches
the corresponding embedded notebook image byte for byte. SHA-256 checks
verified the original CSV and metadata, both Parquets, and the preparation
notebook.

Source is the Portuguese Rural Fire Database (PRFD v3, 1980–2025), created by
Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira, with core records
from ICNF/SGIF. The local derivative uses explicit typing, blank normalisation,
one NUTS II spelling correction and an analytical field projection. The Phase 1
figures apply the described cohort filters and aggregate measures.
[PRFD v3 release](https://doi.org/10.5281/zenodo.24064308) ·
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ·
[Dataset assessment](./_00_data_assessment.md)
