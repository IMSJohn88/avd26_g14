# TerraGuard 2030 · Event fields and Power BI compatibility

The local analytical source is `AVD_Group14/AVD_Group14_Data/AVD_Group14_Data_Fires.parquet`. It retains one row per distinct event in 2016–2025, including recorded reignitions. The original 68 import fields retain their names, types and values. The [processed register](PROCESSED_FIELDS.tsv) lists all 107 fields. The [preparation script](../../AVD_Group14_Artefacts/AVD_Group14_Data.py) builds this table.

## Attribution and linkage

Source: Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira (2026), *Portuguese Rural Fire Database (PRFD), 1980–2025*, version 3. Zenodo credits Pedro Venâncio for data collection and Raquel Onofre and João Moreira for data management. The underlying rural fire records are from ICNF/SGIF. [Source release and DOI](https://doi.org/10.5281/zenodo.24064308) · [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)

The presentation build selected 2000–2025 events and BI fields. The final preparation script selects the two five-year windows, retains exploration fields, derives calendar and analytical bands and validates the reported parent links against the complete release. The release licence permits redistribution with attribution, a licence link and an indication of changes.

SGIF keys identify fire records and can be joined to the original public database, including its more precise location data. Exact timestamps, municipalities and validated parent links can make individual incidents and related records easier to locate. The export omits names of people, exact coordinates, the fine-grained location grid and free-text notes. Cause classifications describe recorded events. Treat reports about causes as aggregate findings and keep event and parent identifiers out of default report views.

## Import context

The single-page Import model reads `Parquet.Document(File.Contents(pFiresPath))` from the local 2016–2025 file. It binds 68 existing source fields plus two cohort fields. The full processed register covers all 107 columns. See [local refresh](../../../README.md#power-bi-data-connection) and the [executive measures](SEMANTIC_MODEL_MEASURE_CATALOGUE.md).

| Additional hidden field | Power BI type | Definition |
| --- | --- | --- |
| `eligible_parent_7d` | Boolean | Eligible non-reignition parent with an observed end and 168 complete hours of follow-up. |
| `first_link_hours_7d` | Decimal number | Hours from reported end to the first valid directly linked reignition alert in (0, 168]. Blank for ineligible or unaffected parents. |

## Retained source fields

The rows marked UTC conversion express the same source instant as a timezone-free UTC timestamp. Other retained fields keep the source values, types, nulls and text blanks. In the tables, integer widths and decimal precision describe the Parquet as read by DuckDB. Use the Power BI guide to reconcile the import after refresh. The Power BI Decimal number type uses floating-point precision, and Fixed decimal number has four fractional digits. Keep the Parquet as the full-precision benchmark. Use explicit measures for hectares and counts and preserve reported zeroes. [Power Query Parquet connector](https://learn.microsoft.com/en-us/power-query/connectors/parquet) · [Power BI data types](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-data-types)

| BI field | Source | Type | Meaning and unit | Missing-value interpretation | Suggested use |
| --- | --- | --- | --- | --- | --- |
| `sgif_event_id` | Codigo | Text | Distinct SGIF event key | Complete | Distinct count. Hide the identifier in report views |
| `alert_year` | Ano | Int32 | UTC alert calendar year | Complete | Historical trends, strategy and 2017 sensitivity |
| `alert_month_utc` | Mes | Int32 | UTC alert month, 1–12 | Complete | Sort month labels |
| `alert_hour_utc` | Hora | Int32 | UTC alert hour, 0–23 | Complete | UTC hour profiles |
| `fire_type` | Tipo | Text | Recorded fire type | Unavailable when blank | Exploration breakdown |
| `district` | Distrito | Text | Harmonised mainland district | Complete | Geography and peak-year sensitivity |
| `municipality` | Concelho | Text | Harmonised municipality | Complete | Use with district for drill-down |
| `reported_area_ha` | AreaTotal | Decimal(29,21) | Summed reported event area, ha | Missing would be ineligible. Zero is retained | Primary area and severity measures |
| `estimated_area_ha` | AreaTotalEstimada | Decimal(29,21) | Estimated event area, ha | Missing would be unavailable. Zero is distinct | Sensitivity to area definition |
| `source_size_class` | ClasseArea | Text | Original reported size code | Missing would be unclassified | Audit source classes |
| `cause_code` | CodCausa | Text | Recorded cause code | Null, blank and trimmed code 0 are unusable | Keep as text. Code 711 supports M02 |
| `cause_type` | TipoCausa | Text | Recorded broad cause type | Null or blank means unavailable | Cause drill-down |
| `cause_group` | GrupoCausa | Text | Recorded cause group | Null or blank remains separate from `Indeterminadas` | Q3 recorded-cause foundation |
| `alert_source` | FonteAlerta | Text | Recorded alert channel | Null or blank means unavailable | Alert-channel comparison. See reporting limitations |
| `intervention_minutes` | Tempo1Intervencao | Int32 | Recorded first intervention interval, minutes | Unavailable when null. Zero and the 120-minute ceiling are separate | Response strata and sensitivity |
| `station_distance_m` | Dist_CBS_m | Int32 | Straight-line distance to nearest fire station, m | Unknown when null | Proximity strata |
| `simultaneous_fires_district` | NIncSimulDistrito | Int32 | Recorded active fires in district, count | Unknown when null. Zero is retained | District workload context |
| `nearby_fires_5km_90min` | NIncSimul500090 | Int32 | Active fires within 5 km in the first 90 minutes, count | Unknown when null. Zero is retained | Local workload context |
| `reported_duration_hours` | DuracaoHoras | Decimal(25,17) | Reported event duration, hours | Unknown when null. Keep source zeroes and anomalies | Duration strata |
| `estimated_duration_hours` | DuracaoHorasEstimado | Decimal(25,17) | Corrected or imputed duration, hours | Unavailable when null | Duration sensitivity |
| `daily_fwi` | fwi | Decimal(32,24) | Daily Fire Weather Index | Unavailable when null | Severity and environmental filters |
| `hourly_fwi` | hFWI | Decimal(32,24) | Hourly Fire Weather Index | Unavailable when null | Hourly environmental comparison |
| `daily_isi` | isi | Decimal(29,21) | Daily Initial Spread Index | Unavailable when null | Environmental spread context |
| `temperature_c` | Temperatura | Decimal(25,17) | Alert-hour ERA5 air temperature, °C | Unavailable when null | Environmental context |
| `relative_humidity_pct` | HumidadeRelativa | Decimal(25,17) | Alert-hour ERA5 relative humidity, % | Unavailable when null. Preserve out-of-range values for review | Environmental context |
| `wind_speed_kmh` | VentoIntensidade | Decimal(25,17) | Alert-hour ERA5 wind speed, km/h | Unavailable when null | Environmental context |
| `wind_direction_deg` | VentoDirecao | Decimal(25,17) | Alert-hour ERA5 wind direction, degrees | Unavailable when null | Circular comparison |
| `precipitation_mm` | Precepitacao | Decimal(38,30) | ERA5 precipitation, mm | Unavailable when null. Preserve source negatives | Environmental context |
| `structural_hazard` | Perigosidade | Decimal(25,17) | Structural hazard level | Unavailable when null. Sentinel −1 is separate | Severity strata within FWI |
| `ndvi` | ndvi | Decimal(13,5) | Pre-event MODIS vegetation index, unitless | Missing imagery or indicator | Vegetation strata and coverage |
| `ndii7` | ndii7 | Decimal(13,5) | Pre-event MODIS moisture index, unitless | Missing imagery or indicator | Vegetation moisture and coverage |
| `altitude_m` | AltitudeMedia | Decimal(17,9) | Mean terrain altitude at origin cell, m | Unavailable when null | Topographic context |
| `slope_pct` | DecliveMedio | Decimal(17,9) | Mean slope at origin cell, % | Unavailable when null | Topographic context |
| `ruggedness_m` | Rugosidade | Decimal(17,9) | Terrain ruggedness at origin cell, m | Unavailable when null | Topographic context |
| `alert_utc` | DHInicio · UTC conversion | Timestamp | Recorded alert time expressed in UTC | Complete | UTC provenance and historical analysis |
| `first_intervention_utc` | DH1Intervencao · UTC conversion | Timestamp | Recorded first intervention in UTC | Absent source timestamp | Inspect disagreement with recorded minutes |
| `reported_end_utc` | DHFim · UTC conversion | Timestamp | Reported end, based on last team departure, in UTC | Absent source timestamp. Chronology anomalies remain | Duration and operational quality context |

## Derived attributes

| BI field | Derivation | Type | Meaning and unit | Missing-value interpretation | Suggested use |
| --- | --- | --- | --- | --- | --- |
| `strategic_period` | Shared `create_events` from UTC year | Text | 2016–2020 or 2021–2025 locally | Complete | Two-period comparison and historical context |
| `strategic_period_sort` | Period order | Int16 | 1–3 | Complete | Sort strategic period |
| `alert_date_utc` | Date part of `alert_utc` | Date | UTC alert calendar date | Complete | Calendar grouping |
| `alert_month_name_utc` | UTC alert month | Text | Abbreviated month name | Complete | Sort by `alert_month_utc` |
| `season_utc` | UTC month | Text | Winter DJF, spring MAM, summer JJA, autumn SON | Complete | Seasonal comparisons |
| `season_utc_sort` | Season order | Int16 | Winter through autumn, 1–4 | Complete | Sort UTC season |
| `utc_hour_band` | `Hora`, thresholds 6, 12, 18 | Text | 00–05, 06–11, 12–17, 18–23 UTC | Missing category if unavailable | UTC season × hour |
| `alert_local` | `DHInicio` in Europe/Lisbon | Timestamp | Mainland wall-clock alert time, with historical daylight-saving conversion | Complete. Autumn clock times can repeat | Use UTC to order events. Use local time for schedules |
| `alert_month_local` | Local alert month | Int16 | Month 1–12 | Complete | Q4 local month order and June–August filter |
| `alert_hour_local` | Local alert hour | Int16 | Hour 0–23 | Complete | Whole-hour shift membership |
| `source_size_label` | Validated mapping of `ClasseArea` | Text | Seven source-size bands, in ha | Missing category if unclassified | Detailed severity breakdown |
| `source_size_label_sort` | Source band order | Int16 | Small to extreme, then missing | Missing category sorts last | Sort source label |
| `size_band` | Eligible reported area, strict >100 and >1,000 ha | Text | ≤100, >100–1,000 and >1,000 ha | Missing category if area is ineligible | Supporting upper-tail exploration |
| `size_band_sort` | Three-band order | Int16 | Small to extreme, then missing | Missing category sorts last | Sort the supporting three-band axis |
| `is_large` | Shared >100 reported ha definition | Boolean | Large record | Null if reported area is ineligible | M06–M08, large-fire severity and Q5 parent eligibility |
| `is_extreme` | Strict >1,000 reported ha | Boolean | Extreme record | Null if reported area is ineligible | Upper-tail breakdown |
| `has_usable_cause_code` | Shared usable-code rule | Boolean | Code available for classification | False for null, blank or legacy 0 | Coverage denominator and M02 availability |
| `is_recorded_reignition` | Exact code 711 with usable classification | Boolean | Recorded code-711 classification | Null when cause is unusable | M02. False indicates another usable cause code |
| `fwi_band` | `daily_fwi`, edges 10, 20, 30 and 50 | Text | Broad daily FWI bands | Missing category if unavailable | Historical and supporting comparisons, and the 30–<50 structural-hazard filter. The principal daily FWI chart uses `daily_fwi_5_interval` |
| `fwi_band_sort` | Daily FWI band order | Int16 | Low to high, then missing | Missing category sorts last | Sort FWI band |
| `hazard_band` | `structural_hazard`, edges 0–4 | Text | Below 0, successive bands through 4–5 | Missing category if unavailable, separate from Below 0 | Cross with daily FWI |
| `hazard_band_sort` | Hazard band order | Int16 | Below 0 to 4–5, then missing | Missing category sorts last | Sort hazard band |
| `intervention_band` | `intervention_minutes`, exploration intervals | Text | Negative, zero, 1–<15, 15–<30, 30–<60, 60–<120, exact 120 and >120 minutes | Missing category if unavailable | Display the ceiling and zeros separately |
| `intervention_band_sort` | Intervention band order | Int16 | Negative through >120, then missing | Missing category sorts last | Sort response bands |
| `has_parent_key` | Nonblank trimmed reported parent key | Boolean | Key supplied by source for a code-711 child | Null outside code 711, false for a missing key | Linkage coverage |
| `parent_sgif_id` | Exact match in complete source | Text | Matched parent SGIF key | Null outside code 711 or if unmatched | Distinct parent counts. Hide identifier in report views |
| `parent_exact_match` | Parent key resolves exactly | Boolean | Exact-key linkage stage | Null outside code 711, false if unresolved | Linkage funnel |
| `parent_link_valid` | Exact match with distinct, earlier parent in same district and municipality | Boolean | Chronology and locality stage | Null outside code 711, false for failed validation | Linkage funnel |
| `parent_end_timing_valid` | Valid link and parent start ≤ reported end < child alert | Boolean | Eligible reported-end timing | Null outside code 711, false for ineligible timing | Timing denominator |
| `post_end_gap_hours` | Child alert minus reported parent end | Double | Positive elapsed hours for eligible linked alerts | Null if timing is ineligible | 24-, 48- and 72-hour timing shares |
| `is_first_timed_alert` | Rank eligible linked children within each parent and child alert period by alert instant, then child key | Boolean | Marks the first eligible child in that child period | Null if timing is ineligible | Child-period linkage audit |

## Semantic model calculated attributes

These attributes are derived in the model from the existing Parquet fields.

| Attribute | Definition |
| --- | --- |
| `principal_size` and `principal_size_sort` | Disjoint ≤100 ha and >100 ha categories using the validated `is_large` flag. Missing or negative area is Unclassified and sorts last. |
| `cause_display` | Nine Baseline groups. The six largest pooled named causes by reported large-fire area across both periods are imputable deliberate fires, transport and communications, reignitions, natural causes, pasture burning and smoking. Indeterminate, Other populated causes and Missing classification are separate. Use `cause_group` for the full source comparison. |
| `alert_weekday_utc` | Weekday of the recorded UTC alert, Monday = 1 to Sunday = 7. Missing UTC time is blank. |
| `alert_month_name_local` | Abbreviated month from `alert_local`, sorted by `alert_month_local`. Blank if the local alert is unavailable. Q4 month axis. |
| `alert_weekday_name_local` and `alert_weekday_local_sort` | Weekday from `alert_local`, ordered Monday to Sunday with keys 1–7. Blank if the local alert is unavailable. Q4 weekday axis. |
| `daily_fwi_5_interval` and `daily_fwi_5_lower` | Display label and lower sort bound from numerical `daily_fwi`. Half-open five-unit bins run from 0–<5 through 65–<70, with ≥70 pooled. Null or negative FWI is blank. Baseline daily FWI axis. |
| Q4 broad FWI and joint cell | The refined matrix uses the existing broad grouping with 0–<10 made explicit. The bubble category combines the broad FWI and structural hazard labels. Existing sort keys supply ordinal positions, with valid hazard positions renumbered 1–5. |

The six Q4 charts use the strategic period assigned by the UTC alert year. Local month, weekday and individual hour draw from the already-converted Europe/Lisbon alert fields. The model performs no second timezone conversion.

The calculated `_LargeParentReignitionCurve` table has 14 rows, seven elapsed-hour checkpoints per parent period at 0, 6, 12, 24, 48, 72 and 168 hours. It uses only the existing fact table. A valid large parent has a usable non-711 classification, distinct key, recorded locality, positive area above 100 ha, valid UTC alert/end chronology and seven days before the last alert in the same release. The earliest direct validated code-711 link supplies the numerator. The model uses `parent_link_valid`, `parent_end_timing_valid` and `post_end_gap_hours`, and evaluates the first eligible link across child alert periods. The cohort follows the parent’s UTC alert period. Parents eligible at seven days are the fixed denominator at every checkpoint, including parents with no observed link. The share among parents affected within seven days is a separate measure. The child-period `is_first_timed_alert` flag serves the linkage audit independently.

## Additional source fields in the local table

The table below explains the historical import selection. The processed file retains the sensitivity and exploratory fields. It omits free text and the operational grid. The original parent lookup key remains available locally as `source_parent_key`. The two cohort fields and UTC cutoff are documented in the field register.

| Source columns outside the existing BI import | Reason |
| --- | --- |
| Dia | Day is available from the UTC alert date |
| QO, Observacoes | Fine-grained location and free text increase linkage or disclosure risk. District and municipality suffice |
| AreaPov, AreaMato, AreaAgric | Land-cover component totals are outside the approved comparisons. Reported and estimated totals cover severity |
| DHResolucao, DHConclusao, DHFimEstimado, TempoResolucao, TempoRescaldo | Later incident milestones are outside first-intervention and reported-end analysis. The estimated duration remains available |
| Reacendimento, Reacendimento_IncendioPai, OriginouReacendimento, Reacendimentos | Legacy or alternate recurrence indicators have different semantics. The trimmed reported parent key is used in lookup only. The matched identifier and eligibility stages retain the validated evidence |
| HorasExposicaoMedia, ModFarsite, AreaManchaModFarsite, RCM, CosN5Variedade | Additional, partly overlapping fuel, exposure and risk fields with coverage or definition limitations |
| VentoIntensidade_vetor, VentoDirecao_vetor | The retained non-vector alert wind measurements cover the planned exploration |
| dsr, dc, dmc, ffmc, bui, hFFMC, hISI | Keep the daily and hourly FWI measures and daily ISI for the planned severity comparisons |
| NIncSimul5000, NIncSimul5000_Estimado, NIncSimulDistrito_Estimado, NIncSimul500090_Estimado | Retain the validated district and first-90-minute 5 km workload proxies for the report. Alternative and estimated versions remain available for sensitivity work |
| gpp_8d, gpp_acum_ms, fapar, lai, evi | NDVI and NDII7 reproduce the selected vegetation findings. Additional MODIS indicators remain available upstream |

## Metric definitions

The exploratory supplement defines M01–M08. The principal report populations and units are summarised below. [Exploratory supplement](../../AVD_Group14_Artefacts/AVD_Group14_Notebook.ipynb)

| Question and measure | Population and denominator |
| --- | --- |
| Q1 recorded events, reported area and overall mean | Distinct SGIF events, summed eligible reported hectares, and mean hectares across all eligible events, including valid zeros. Compare 2016–2020 with 2021–2025. Observed change uses the reference value as denominator. Favourable variance is the fictional target minus observed change in percentage points. |
| Q2 size contribution and share of increase | Each category’s reported hectares divided by all recorded events in that period. Both periods have complete eligible reported area. Compare fires ≤100 ha and >100 ha. Share of increase divides a category’s change in contribution by the overall change with the category filter cleared. |
| Q3 severity by recorded cause | In 2021–2025, mean and median reported hectares among records strictly above 100 ha in each displayed cause group. Counts and summed area describe that group. |
| Q4 counts and conditional environmental rates | In 2021–2025, district and local calendar charts count events above 100 reported ha. Environmental rates divide that count by all events with eligible reported area in the displayed environmental stratum, including smaller fires. |
| Q5 cumulative linked-reignition rate | Among eligible 2021–2025 non-reignition parents above 100 reported ha, count each parent once by its first valid direct child link at or before each checkpoint. The full seven-day eligible parent cohort is the denominator throughout. The affected-parent share instead uses only parents with a valid link within seven days. |

### Semantic model measure mapping

The numbered references below describe the presentation-era lineage. Resolve the current names using the [measure catalogue](SEMANTIC_MODEL_MEASURE_CATALOGUE.md).

| Question | Report measures and filter behavior |
| --- | --- |
| Q1 | `_19` compares observed changes with `_20` fictional targets, and `_21` gives favourable variance in pp. The full-period measures replace alert calendar filters, including local month and weekday, and retain other analytical context. `_77` and `_78` are the overall means. `_79` and `_80` provide reference and cycle values in indicator units. Large-fire severity remains available through `_09`, `_16`–`_18` and `_75`. |
| Q2 | `_76` clears the principal size and sort filters from the denominator and retains period and other context. `_01`, `_03`, `_81` and `_82` give category count, area and shares. `_04` and `_05` give category mean and median. `_88` and `_89` evaluate contributions by period, `_90` takes their difference and `_91` divides by the all-size increase. `_92` supplies the three ordered inputs from the disconnected `_Q2WaterfallSteps` table. The chart generates the closing total. |
| Q3 | `_09` gives mean severity with `_06` count, `_28` area, `_75` median and `_16` reference mean. |
| Q4 | `_06` counts large fires and `_75` gives median reported hectares. `_95` clears the district context for the national benchmark. `_97` shows zero in populated calendar or environmental cells with no large fires. `_98` uses `_07` and `_87` for the same valid FWI × hazard cell on both refined pages. Eligibility requires nonnegative daily FWI, structural hazard from 0 to 5 inclusive and nonnegative reported area. The Refined cells show percentages from `_98`. Q4 callouts and the notebook retain the counts. `_99` retains the combined format and `_100`–`_102` support the ordinal bubble axes and shared rate colours. Baseline retains the daily five-unit intervals and focused hazard comparison. |
| Q5 | `_83` counts affected parents, `_84` counts the fixed seven-day eligible cohort, `_85` is the cumulative observed rate, and `_86` is the share among parents affected within seven days. The administrative cutoff is the latest UTC alert in the same fact release. The refined charts use `_86` and show the fixed affected cohort via `_103`. The two observed seven-day rates and their ratio use `_104`–`_106` and the headline text uses `_107`. `_108` and `_109` display the same affected-parent shares on either side of the 48-hour checkpoint. |

The [explanatory notebook](../Chapters/_04_explanatory.ipynb) gives the analytical evidence for the five comparisons. The saved model query tests the executive page.
