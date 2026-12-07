# FOGOS exploratory findings

**NOVA IMS · Analyzing and Visualizing Data · Phase 1 and Phase 2.1 handoff**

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

## Phase 2.1 targeted extension

Use the full 2016–2025 cohort of **110,444 recorded events** and **1,442,873
reported hectares** unless a subset is stated. Reported hectares remain the
primary measure. Numeric size bands use inclusive lower bounds, independently
of the source area class. The notebook audits both. Estimated area tests
threshold and rank sensitivity. Duration is the producer's estimated hours.
[Notebook §10](../_03_notebooks/_01_nb_EDA.ipynb)

### Classification and cause coverage

| Fire type as recorded | Events | Reported ha | Median ha / estimated h | ≥100 ha | ≥1,000 ha |
| --- | ---: | ---: | ---: | ---: | ---: |
| Florestal | 87,492 | 1,427,907 | 0.07 / 0.87 | 975/87,492 (1.11%) | 181/87,492 (0.207%) |
| Agrícola | 22,935 | 14,913 | 0.03 / 0.52 | 11/22,935 (0.048%) | 1/22,935 (0.004%) |
| Queima | 17 | 52 | 2.00 / 3.67 | 0/17 | 0/17 |

Florestal makes up 79.2% of events and 99.0% of hectares. Using estimated
area changes the Florestal count at 100 ha from 975 to 978 and leaves all
counts at 1,000 ha the same. Preserve the separation between recorded fire type
`tipo`, harmonised cause code `cod_causa`, source cause type
`tipo_causa`, and cause group `grupo_causa`. For example, 5,968
Florestal and 216 Agrícola records have the source pasture-management
cause group. The broader Intencional cause type covers 19,880 records in
six groups. Incendiarismo - Imputáveis is one of those groups. The Queima
fire type has 17 records and zero substantive classifications. Its median
should be read with that small denominator.

A substantive cause group appears on 63,409/110,444 records (57.4%) and
1,224,537/1,442,873 reported ha (84.9%). The other records have either a
missing group (11,823 events, 28,109 ha) or an explicit Indeterminadas group
(35,212 events, 190,226 ha).

| Coverage split | Records with a substantive group | Hectares with a substantive group |
| --- | --- | --- |
| Numeric area <1 ha | 49,795/91,928 (54.2%) | 7,600/11,879 ha (64.0%) |
| Numeric area ≥100 ha | 809/986 (82.0%) | 1,103,299/1,283,965 ha (85.9%) |
| Numeric area ≥1,000 ha | 153/182 (84.1%) | 908,243/1,047,419 ha (86.7%) |
| Florestal / Agrícola | 49,952/87,492 (57.1%) / 13,457/22,935 (58.7%) | 1,212,915/1,427,907 ha (84.9%) / 11,622/14,913 ha (77.9%) |
| 2016 / 2025 | 8,070/16,104 (50.1%) / 5,838/8,254 (70.7%) | 111,053/167,807 ha (66.2%) / 251,024/270,695 ha (92.7%) |
| Porto / Coimbra | 4,853/24,501 (19.8%) / 2,875/3,221 (89.3%) | 20,299/57,676 ha (35.2%) / 219,558/219,609 ha (99.98%) |
| Daily FWI <30 / ≥30 | 44,936/80,110 (56.1%) / 18,473/30,333 (60.9%) | 181,989/220,574 ha (82.5%) / 1,042,549/1,222,298 ha (85.3%) |

The FWI split omits one record with missing FWI and zero hectares.
The notebook gives the remaining annual, district and source-class results.
The source class containing exactly 100 ha ends at that value, which is why
the numerical ≥100 comparison uses hectares directly. Larger events receive
a substantive group more often, and coverage varies widely by district.
Avoid extrapolating the classified mix to missing or indeterminate records.
[§10.1 · targeted_type_cause_coverage.png](../_05_analysis/_01_EDA/targeted_type_cause_coverage.png)

The arson-related source group Incendiarismo - Imputáveis accounted for
18,088 events, 347 large events (≥100 ha) and 570,616 ha. It makes up 16.4%
of all events, 35.2% of all large events and 39.5% of all hectares. Among
substantive groups these shares are 28.5%, 42.9% and 46.6%, respectively.
The pasture-management group had 6,184 events (5.6% of all), 163 large
events (16.5% of 986) and 99,877 ha (6.9% of all). Forest or farm residue
burning had 8,987 events and 17 large events, illustrating how much the
mix can differ within source groups for land practices. Reignitions
(6,962 events, 76 large, 123,352 ha), natural causes (1,045, 24,
111,019 ha), transport and communications accidents (3,544, 37,
123,452 ha), and machinery accidents (2,597, 47, 44,228 ha) also
separate frequency from magnitude. The selected groups' ≥100 counts are
unchanged under estimated area. Treat the source labels as recorded
classification and show both denominators in any prevention comparison.
[§10.1 · Group comparisons](../_03_notebooks/_01_nb_EDA.ipynb)

### Weather, terrain and recorded causes

| Observed comparison | Evidence, sensitivity and interpretation |
| --- | --- |
| Humidity within FWI bands | Among 68,972 June–September complete records, 26,258 have daily FWI ≥30. Within that band, 424/12,414 (3.42%) at <40% alert humidity reached 100 ha, versus 32/5,374 (0.60%) at ≥60%. With FWI <30 the corresponding values are 68/5,021 (1.35%) and 42/22,069 (0.19%). The all-month cohort (110,443 complete) shows the same ordering. Estimated area changes the high-FWI dry numerator by one. At FWI ≥30 the dry and humid groups have similar median durations (0.73 and 0.67 h). |
| Slope within FWI bands | At daily FWI ≥30, 219/4,572 summer fires (4.79%) on slopes >20% reached 100 ha versus 165/13,085 (1.26%) on slopes ≤10%. Estimated medians were 1.07 and 0.58 h. For the same comparison, 2016–2020 gives 144/3,055 (4.71%) versus 98/7,904 (1.24%) and 2021–2025 gives 75/1,517 (4.94%) versus 67/5,181 (1.29%). The endpoints are unchanged under estimated area. |
| Pasture management × FWI | In June–September, 54/612 recorded pasture-management burns at FWI ≥30 reached 100 ha (8.82%), versus 24/1,238 at FWI <30 (1.94%). The groups recorded 29,186 and 14,910 ha and median sizes of 1.15 and 0.50 ha. The shares were 8.94% and 1.75% across all months. Omitting 2017 gives 40/510 (7.84%) and 20/1,085 (1.84%). |
| Incendiarismo - Imputáveis × FWI | In June–September, 225/6,127 (3.67%) reached 100 ha at FWI ≥30, versus 71/7,672 (0.93%) below 30. The respective reported totals were 386,713 and 51,135 ha, with median sizes of 0.11 and 0.08 ha. Without 2017 the shares are 179/5,068 (3.53%) and 62/6,866 (0.90%). This group accounts for 225/589 (38.2%) of all high-FWI summer large events and 225/473 (47.6%) of classified ones. |

Across summer events, substantive group coverage is 16,181/26,258 (61.6%)
at FWI ≥30 and 21,657/42,714 (50.7%) below 30. Among large events those
figures are 473/589 (80.3%) and 153/177 (86.4%). Terrain, cause and alert
weather describe the recorded event context. FWI incorporates weather,
and the bins do not isolate independent effects. All probabilities in the
tables are empirical shares of recorded fires. Exposures for ignition risk
are outside this dataset. [§10.2 · targeted_weather_terrain.png](../_05_analysis/_01_EDA/targeted_weather_terrain.png) ·
[§10.3 · targeted_cause_fwi.png](../_05_analysis/_01_EDA/targeted_cause_fwi.png)

Natural causes at high FWI have 19 large events among 346 in summer and
11/284 without 2017. For forest or farm residue burning the same counts
are 4/699 and 3/593. These sparse comparisons do not support a stable
fine ranking. The pasture-management group has the largest point share in
the selected chart, while the arson-related group contributes the most
large events of the selected groups. The choice of metric matters.
Median duration adds little separation to the humidity contrast. Subgroup
analyses by more humidity, cause or district categories would further
thin the counts. The extension prioritises FWI, humidity and slope.
Altitude is described in the district context. The precipitation
definition remains unresolved, and the Phase 1 response work provides
context without an expanded causal or capacity analysis.

### Geography and exceptional years

| Ignition district | 2006–2015 area rank | Recent reported ha and rank | Recent ≥100 / ≥1,000 ha counts | Recent without 2017 reported ha, rank and ≥100 ha share |
| --- | ---: | --- | --- | --- |
| Porto | 7 | 57,676 ha · 11th | 83 / 5 of 24,501 | 49,762 ha · 11th · 69/19,770 (0.35%) |
| Coimbra | 14 | 219,609 ha · 1st | 29 / 12 of 3,221 | 75,239 ha · 6th · 13/2,480 (0.52%) |
| Guarda | 1 | 199,645 ha · 2nd | 113 / 25 of 3,004 | 126,065 ha · 1st · 71/2,365 (3.00%) |
| Castelo Branco | 11 | 180,490 ha · 3rd | 52 / 20 of 3,467 | 79,002 ha · 5th · 31/2,831 (1.10%) |

Ranks use all 18 districts. Cohort denominators are 231,524 in 2006–2015,
110,444 in 2016–2025 and 89,438 in the sensitivity. Estimated hectares
give the same ranks for these four districts in both recent scenarios.
Coimbra's 12 fires of ≥1,000 ha account for 212,554 ha (96.8%) of its
recent total. Guarda remains a large-area priority under the omission.
Porto's 23,145/24,501 Florestal share (94.5%) exceeds Coimbra's
2,077/3,221 (64.5%), while their high-FWI shares are 3,851/24,501
(15.7%) and 1,082/3,221 (33.6%). Guarda and Castelo Branco record high
FWI on 1,346/3,004 (44.8%) and 1,910/3,467 fires (55.1%). Porto's
median origin slope (13.29%) exceeds Guarda's (11.18%), which illustrates
why the pooled slope contrast alone cannot explain their rank gap.
Guarda's median origin altitude is about 630 m, versus 194 m in Porto.
Recorded cause mixes also differ: the arson-related group leads classified
area in Castelo Branco (136,868 ha across 1,028 events), whereas the
natural group leads in Coimbra (83,091 ha across 53 events, only two
≥100 ha). Consider classification coverage and concentration before
using those differences for prioritisation. All comparisons attribute
area to the ignition district. [§10.4 · targeted_district_robustness.png](../_05_analysis/_01_EDA/targeted_district_robustness.png)

### Revised candidate directions

| Dimension | Role in a four-question story |
| --- | --- |
| Historical frequency and impact | Strong context for a preparedness brief. A recent mean can change direction under a single-year sensitivity. |
| Large-fire concentration | Strong headline candidate. Reported and estimated views agree closely. |
| Geographical prioritisation | Strong if backed by period and extreme-year checks. Use counts and area to distinguish decisions around volume and impact. |
| Fire classification and causes | Strong for a prevention-specific decision if classification coverage shares the frame. Size, type and cause group address different questions. |
| Weather and terrain | Strong for the recorded large-fire tail. Prefer interpretable joint strata with event counts and repeat-period comparisons. |
| Operational response | Retain Phase 1 questions and supporting context. Early response convention and overlap definitions constrain its role in the prevention story. |

**Proposal A · Prioritise preparedness for high-impact fires**

A possible decision is where and under what historical conditions to focus
pre-season readiness reviews. This is the stronger starting option because
the core comparisons use the full recorded event population or
well-covered incident conditions.

| Candidate business question | Supporting evidence and possible chart | Historical comparator and limitation |
| --- | --- | --- |
| How have recorded volume and total area changed across recent and prior periods? | 11,044 versus 25,618 events/year, and 144,287 versus 135,638 ha/year. Aligned lines or paired annual averages. | 2001–2015 vs 2016–2025, and recent with/without 2017. Reporting differs across eras. |
| What share of area is in the largest 1%, 5% and 10% of records? | Top 1% contributed 89.75% of reported hectares. Ranked cumulative share curve. | Estimated-area version as a same-period check and the all-event denominator. Repeated land footprint is possible. |
| Which ignition districts rank high by hectares, and which priorities persist across periods and without 2017? | Guarda ranks 1st/2nd across decades and 1st without 2017. Paired dots or a rank slopegraph with count context. | 2006–2015 and recent ranks, with an exceptional-year sensitivity. Location is the origin and ranks are absolute counts or area. |
| Under which joint weather and terrain conditions is the share of recorded fires reaching 100 ha highest? | Summer FWI ≥30 and slope >20% had 4.79% versus 1.26% at slope ≤10%. Grouped dots with counts. | Compare FWI bands and the two recent five-year intervals. These conditions can overlap and the denominator contains only recorded events. |

**Proposal B · Prioritise prevention reviews by recorded cause**

A possible decision is which cause groups and contexts merit prevention
analysis by a fictional wildfire-intelligence organisation. Use this route
if the decision can act on source cause groups with visible coverage.

| Candidate business question | Supporting evidence and possible chart | Historical comparator and limitation |
| --- | --- | --- |
| Which fire types carry most recorded events and hectares, and how often do the records reach 100 or 1,000 ha? | Florestal has 79.2% of events, 99.0% of hectares and 975/986 of large fires. Paired shares or a headline figure with a compact rate view. | Same-decade event share versus hectare share and estimated size thresholds. The Queima category has 17 events. |
| Which groups are disproportionately represented among large fires and total hectares? | Arson-related group has 16.4% of all events, 35.2% of all ≥100 ha events and 39.5% of area. Paired group shares with coverage. | All-event and substantive-only baselines, with separate missing and indeterminate groups. Coverage rises with size. |
| How does the large-fire share for supported cause groups differ by daily FWI, and does it persist in summer and without 2017? | Pasture management 8.82% versus 1.94% and arson-related 3.67% versus 0.93% in summer. Paired dots with large counts. | Same group below and above FWI 30, then summer and 2017 sensitivity. Avoid sparse rankings and causal claims. |
| Where do area burden and substantive cause coverage support district-level prevention comparisons? | Porto has 19.8% cause coverage, Coimbra 89.3%, Guarda 84.2% and Castelo Branco 79.5%. Dot chart comparing coverage and area with denominators. | Historical district-area ranks and recent all-hectare versus classified-hectare coverage. Classification opportunity is uneven and area is concentrated. |

Both proposals use observed comparisons. A future actual-versus-plan
comparison would need an agreed measure, period and defensible fictional
plan value defined at the next gate. Select the decision and review the
limits of recorded cause data before narrowing the questions. The
original Phase 1 candidates above remain available. [Power BI reference
review and planning lessons](./_02_powerbi_reference_review.md)

## Reproduction and attribution

Run from the repository root with the pinned environment. The notebook reads
the local BI Parquet and regenerates the 15 PNGs. All PNGs and displayed
outputs aggregate events by analytical group. The BI Parquet remains
Git-ignored pending explicit publication approval.

~~~bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 _03_notebooks/_01_nb_EDA.ipynb
~~~

The original Phase 1 run took approximately 8.3 seconds wall time. The
extended notebook reconciles applicable event, area, classification and
complete-case totals. The Phase 2.1 clean-kernel run took about 9.9 seconds,
with all 17 code cells executed. All 15 PNGs matched the embedded notebook
images byte for byte. The original 11 figures, original data, both Parquets,
the preparation notebook, dependency pins and all 287 reference files
passed their pre-run SHA-256 checks.

Source is the Portuguese Rural Fire Database (PRFD v3, 1980–2025), created by
Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira, with core records
from ICNF/SGIF. The local derivative uses explicit typing, blank normalisation,
one NUTS II spelling correction and an analytical field projection. The Phase 1
figures apply the described cohort filters and aggregate measures.
[PRFD v3 release](https://doi.org/10.5281/zenodo.24064308) ·
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ·
[Dataset assessment](./_00_data_assessment.md)
