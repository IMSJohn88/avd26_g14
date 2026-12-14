# TerraGuard 2030 · Power BI fact table

`_02_data/_03_bi/fact_fires.parquet` contains one row per distinct SGIF record in mainland Portugal from 2000 to 2025, including recorded reignitions. The workflow reads `fogos_analysis.parquet` and uses the complete `fogos.parquet` only for parent linkage. The [explanatory notebook](../_03_notebooks/_03_nb_explanation.ipynb) builds and validates the export. This is the single export prepared for manual publication in `IMSJohn88/avd26_g14`. Raw and intermediate datasets remain local.

## Attribution and linkage

Source: Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira (2026), *Portuguese Rural Fire Database (PRFD), 1980–2025*, version 3. Zenodo credits Pedro Venâncio for data collection and Raquel Onofre and João Moreira for data management. The underlying rural fire records are from ICNF/SGIF. [Source release and DOI](https://doi.org/10.5281/zenodo.24064308) · [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)

Group 14 adapted the source by selecting the 2000–2025 events and BI fields, renaming columns, deriving calendar and analytical bands, standardising timestamp representations and validating the reported parent-fire links. The release licence permits redistribution with attribution, a licence link and an indication of changes.

SGIF keys identify fire records and can be joined to the original public database, including its more precise location data. Exact timestamps, municipalities and validated parent links can make individual incidents and related records easier to locate. The export omits names of people, exact coordinates, the fine-grained location grid and free-text notes. Cause classifications describe recorded events. Treat reports about causes as aggregate findings and keep event and parent identifiers out of default report views.

## GitHub connection

Set `pRepositoryURL` to the raw repository URL through the published branch, tag or commit, with a trailing slash. See the [README](../README.md#power-bi-data-connection) for the integration-branch value. The Power Query source expression to test after manual publication is:

```powerquery
let
    Source = Web.Contents(
        pRepositoryURL,
        [RelativePath = "_02_data/_03_bi/fact_fires.parquet"]
    ),
    FactFires = Parquet.Document(Binary.Buffer(Source))
in
    FactFires
```

Use anonymous access. Verify that the raw URL returns the Parquet binary and that Power BI imports 528,809 rows and reconciles the benchmark totals. GitHub web requests return streamed binaries. Microsoft documents buffering as a workaround for unsupported Parquet locations, with file-size and memory limitations, so test import and refresh with the published file. [Web.Contents reference](https://learn.microsoft.com/en-us/powerquery-m/web-contents) · [Parquet connector limitations](https://learn.microsoft.com/en-us/power-query/connectors/parquet#limitations-and-considerations)

## Retained source fields

The rows marked UTC conversion express the same source instant as a timezone-free UTC timestamp. Other retained fields keep the source values, types, nulls and text blanks. In the tables, integer widths and decimal precision describe the Parquet as read by DuckDB. Confirm the GitHub-backed Parquet import and benchmark totals in Phase 4B. The Power BI Decimal number type uses floating-point precision, and Fixed decimal number has four fractional digits. Keep the Parquet as the full-precision benchmark. Use explicit measures for hectares and counts and preserve reported zeroes. [Power Query Parquet connector](https://learn.microsoft.com/en-us/power-query/connectors/parquet) · [Power BI data types](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-data-types)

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
| `cause_group` | GrupoCausa | Text | Recorded cause group | Null or blank remains separate from `Indeterminadas` | Q4 and Wildfire Explorer |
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
| `strategic_period` | Shared `create_events` from UTC year | Text | 2000–2015, 2016–2020 or 2021–2025 | Complete | Period slicer and fixed story cohorts |
| `strategic_period_sort` | Period order | Int16 | 1–3 | Complete | Sort strategic period |
| `alert_date_utc` | Date part of `alert_utc` | Date | UTC alert calendar date | Complete | Calendar grouping |
| `alert_month_name_utc` | UTC alert month | Text | Abbreviated month name | Complete | Sort by `alert_month_utc` |
| `season_utc` | UTC month | Text | Winter DJF, spring MAM, summer JJA, autumn SON | Complete | Seasonal comparisons |
| `season_utc_sort` | Season order | Int16 | Winter through autumn, 1–4 | Complete | Sort UTC season |
| `utc_hour_band` | `Hora`, thresholds 6, 12, 18 | Text | 00–05, 06–11, 12–17, 18–23 UTC | Missing category if unavailable | UTC season × hour |
| `alert_local` | `DHInicio` in Europe/Lisbon | Timestamp | Mainland wall-clock alert time, with historical daylight-saving conversion | Complete. Autumn clock times can repeat | Use UTC to order events. Use local time for schedules |
| `alert_month_local` | Local alert month | Int16 | Month 1–12 | Complete | June–August filter |
| `alert_hour_local` | Local alert hour | Int16 | Hour 0–23 | Complete | Whole-hour shift membership |
| `source_size_label` | Validated mapping of `ClasseArea` | Text | Seven source-size bands, in ha | Missing category if unclassified | Detailed severity breakdown |
| `source_size_label_sort` | Source band order | Int16 | Small to extreme, then missing | Missing category sorts last | Sort source label |
| `size_band` | Eligible reported area, strict >100 and >1,000 ha | Text | ≤100, >100–1,000 and >1,000 ha | Missing category if area is ineligible | Q2 bars and waffle share the same bands |
| `size_band_sort` | Three-band order | Int16 | Small to extreme, then missing | Missing category sorts last | Sort Q2 band |
| `is_large` | Shared >100 reported ha definition | Boolean | Large record | Null if reported area is ineligible | M06–M08 and large-fire mean |
| `is_extreme` | Strict >1,000 reported ha | Boolean | Extreme record | Null if reported area is ineligible | Upper-tail breakdown |
| `has_usable_cause_code` | Shared usable-code rule | Boolean | Code available for classification | False for null, blank or legacy 0 | Coverage denominator and M02 availability |
| `is_recorded_reignition` | Exact code 711 with usable classification | Boolean | Recorded code-711 classification | Null when cause is unusable | M02. False indicates another usable cause code |
| `fwi_band` | `daily_fwi`, edges 10, 20, 30 and 50 | Text | Established daily FWI intervals | Missing category if unavailable | Explorer filter |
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
| `is_first_timed_alert` | First eligible alert per parent and fixed child period, ordered by alert instant then child key | Boolean | One earliest observed timed alert per parent and strategic period | Null if timing is ineligible | Parent-level timing in the fixed period cohort |

## Source columns left in the analytical layer

| Source columns excluded from the BI projection | Reason |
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

## Phase 4B measure handoff

| Measure family | Decisions about filter context |
| --- | --- |
| M01–M08 | Distinct-count SGIF keys. Keep eligible zero areas. M02 is unavailable when no usable cause code exists in the current population. Return blank for shares with empty denominators. Follow the [shared definitions](../_08_src/_02_metrics.py) |
| Strategic period and investor expectations | Keep the full 2016–2020 and 2021–2025 cohorts fixed on the story pages. Average the comparator without 2017 across four years. Scope the severity mean to >100 ha. Store fictional targets in measures or model configuration |
| Event and reported-area shares | Remove the category axis filter when calculating the total. Keep the agreed period, geography and eligible population. Q2 bars and waffle use the same event and area denominators |
| District changes and peak-year sensitivity | Preserve district while applying reference and cycle filters. Find the peak from that district’s annual cycle hectares. Compare the remaining four-year annual mean with the full five-year reference mean. Apply the same earliest-year tie rule as the validation |
| Cause and classification coverage | Include missing and indeterminate groups in Q4 totals. Guard the event-share denominator against filtering on the displayed cause group. Report usable-code coverage separately |
| Environmental and operational | Report eligible records per stratum. Preserve exposure limits and intervention caveats. Use the local month and hour for June–August schedule alignment, with inclusive start and exclusive end. The fixed shifts each budget 1,104 hours per summer |
| Reignition and linked timing | Keep code 711, matched links and eligible timing denominators distinct. The earliest-alert flag refers to the fixed child-period cohort. Recompute eligibility and ordering if a later visual intentionally defines first alert in another population. The linked observations give no parent recurrence probability |

The story pages use their agreed analytical populations. Wildfire Explorer can recalculate for selected periods, years, districts, municipalities, seasons, size bands, causes and FWI bands. The same fields support environmental risk intelligence through FWI, hazard and vegetation, preventive surveillance through recorded causes, intelligent early detection through alert geography and timing, emergency response intelligence through intervention and workload, and post-fire thermal monitoring through linked timing.

Planned pages are Baseline, Refined, Alternatives, The Page, Wildfire Explorer and optional Strategic Service Opportunities. The first four are the principal academic deliverables. Phase 4B should verify import and filter behaviour before implementing the baseline visuals.
