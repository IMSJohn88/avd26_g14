# FOGOS dataset assessment

**NOVA IMS · Analyzing and Visualizing Data · Phase 0.1B**

The prepared dataset contains **824,488 recorded rural fire events** and **136
fields**. It covers mainland Portugal and all 46 alert years from 1980 to 2025.
All population figures below were calculated from the supplied data. The local
HTML profile describes a sample.

## Provenance and grain

One row represents one recorded fire event in the core FOGOS table. The
Portuguese Rural Fire Database harmonises five historical structures from
ICNF/SGIF. For the two local files, the MD5 values matched the published v3
release (cc7a8dec7aa6c661b61e4737fc3d3031 for the CSV and
c9ae2f3beec2135c61af65eb5e11f67b for the dictionary). The Zenodo
record credits Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira and
lists a CC BY 4.0 licence. [PRFD v3 release](https://doi.org/10.5281/zenodo.24064308)

The package adds Civil Protection identifiers, administrative and terrain
layers, ERA5 weather and fire indices, IPMA risk, COS land use, population and
building density, and satellite products for vegetation, fire energy, perimeters
and severity. The local extract supplies ignition points. Polygon `geom`,
timestamp correction rules, imputation details and record-level quality tiers
are documented in the release's separate files. The 15,312-byte local dictionary
uses UTF-8 and semicolon separators and documents 137 fields, including `geom`. [PRFD file descriptions](https://zenodo.org/records/24064308)

## Inputs, preparation and validation

The notebook writes Zstandard Parquet in two local layers. The complete file
is the source for any future field selection. The BI file is the shared input
for exploratory, explanatory and storytelling notebooks and the future Power
BI report.

| File | Rows × fields | Size |
| --- | ---: | ---: |
| `_02_data/_01_raw/FOGOS.csv` | 824,488 × 136 | 856,790,272 bytes (817.10 MiB) |
| Phase 0 baseline, formerly `_02_data/_02_processed/fogos.parquet` | 824,488 × 136 | 220,420,306 bytes (210.21 MiB) |
| `_02_data/_02_processed/fogos_processed.parquet` | 824,488 × 136 | 176,820,711 bytes (168.63 MiB) |
| `_02_data/_03_bi/fogos.parquet` | 824,488 × 53 | 81,424,624 bytes (77.65 MiB) |

- DuckDB reads the UTF-8 comma-delimited event file with explicit CSV quoting,
  decimal points and an all-text schema. Python builds the collision-checked
  ASCII snake_case mapping from the header and assigns types from the
  semicolon-delimited metadata and the Phase 0 exceptions. SQL normalises
  blanks, trims typed tokens, and standardises 130 `Norte` values to
  `NORTE`. The source has zero whitespace-only cells and zero nonblank typed
  tokens requiring a trim. Other nonblank text is preserved verbatim.
- The complete file retains 36 strings, 19 64-bit integers, 75 doubles and
  six UTC nanosecond timestamps. Identifier strings retain their leading
  zeros, including 130,032 DICOFRE values in `ddccff2014`. All 449 estimated
  extinction times with fractional seconds retain their exact values.
- The CSV, original Parquet and replacement reconciled to 824,488 events,
  136 fields and 29,110,846 blanks or nulls, with matching null counts in
  every column, 46 alert years from 1980 to 2025, zero discarded rows and
  zero failed conversions. Both outputs have complete and unique `codigo`.
  The processed Parquet matched the Phase 0 baseline exactly by that key
  across every field, including doubles, categories and timestamps.
- All 53 BI fields matched the processed projection by `codigo`. PyArrow
  reopened both files and verified their field names and types, including
  UTC nanosecond timestamps. DuckDB can write columns confirmed to contain
  no nulls as required in the BI file. BI size is 77.65 MiB, below GitHub's
  regular 100 MiB (104,857,600-byte) single-file limit.
  [GitHub file size limit](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

## BI field selection

The BI layer is an explicit 53-field projection of the processed file. It
keeps one row per event, the original prepared names and units, and the same
values, including nulls. The field dictionary below gives the original names,
units and exact missingness.

| Analytical category | Selected fields and meaning |
| --- | --- |
| Identity and alert time (6) | `codigo` (SGIF fire key); `ano`, `mes`, `dia`, `hora` (alert date and hour components); `dh_inicio` (alert timestamp in UTC) |
| Ignition geography (5) | `distrito`, `concelho`, `freguesia` (harmonised district, municipality and parish); `lat_4326`, `lon_4326` (WGS84 ignition latitude and longitude) |
| Classification and cause (5) | `tipo`, `classe_area` (fire type and burned-area class); `cod_causa`, `tipo_causa`, `grupo_causa` (harmonised cause code, type and group) |
| Burned area (5) | `area_total`, `area_total_estimada` (reported and upstream-estimated total, ha); `area_pov`, `area_mato`, `area_agric` (reported forest stand, shrubland and agricultural area, ha) |
| Duration and burned area per hour (4) | `duracao_horas`, `duracao_horas_estimado` (reported and upstream-estimated hours); `ha_hora`, `ha_hora_estimado` (reported and upstream-estimated area per hour, ha/h) |
| Weather and fire weather (7) | `temperatura`, `humidade_relativa` (alert-hour air temperature, °C, and relative humidity, %); `vento_intensidade`, `vento_direcao` (alert-hour wind speed, km/h, and direction, degrees); `precepitacao` (precipitation, mm, with accumulation period to verify); `fwi`, `h_fwi` (daily and alert-hour Fire Weather Index) |
| Terrain and exposure (4) | `altitude_media`, `declive_medio` (mean cell altitude, m, and slope, %); `densidade_residentes`, `densidade_edificios` (nearest statistical subsection's residents and buildings per hectare) |
| Accessibility (3) | `dendidade_rv` (road density, m/ha); `dist_cbs_m`, `cbs` (straight-line distance, m, and nearest fire station label) |
| Operational timestamps (5) | `dh_fim`, `dh_fim_estimado` (reported and upstream-estimated extinction); `dh1_intervencao`, `dh_resolucao`, `dh_conclusao` (first intervention, resolution and conclusion) |
| Operational intervals (3) | `tempo1_intervencao`, `tempo_resolucao`, `tempo_rescaldo` (alert to intervention, intervention to resolution and resolution to conclusion, min) |
| Concurrent fire activity (4) | `n_inc_simul5000`, `n_inc_simul5000_estimado` (simultaneously active fires originating within 5 km, using reported and estimated end times); `n_inc_simul500090`, `n_inc_simul500090_estimado` (same radius and two end-time bases during the first 90 minutes) |
| Perimeter-link quality (2) | `ba_metodo`, `ba_score` (perimeter matching method and similarity score). These describe the perimeter link where available. The publisher's overall event quality tier is in a separate file. |

### Fields kept in the complete layer

The complete file retains the other 83 fields.

- Secondary event and parent identifiers, perimeter matching codes, operational
  grid and parish codes, and alternate projections add linkage or duplicate
  geography. NUTS II and III are restricted to the earliest audit band.
  Harmonised administrative labels and WGS84 coordinates cover all periods.
- Toponyms and free-text notes add local detail and linkage exposure. The
  cause code, type and group cover structured cause analysis. Alert-source,
  reignition and record-status fields have historical coverage gaps or require
  further codebook interpretation.
- EFFIS and PBSA severity, PT-FireSprd linkage, radiative energy and specialised
  vegetation indices have selective temporal or event coverage. Detailed
  fuels, land use, protected-area tags, solar exposure and ruggedness remain
  available for a later targeted projection.
- Resultant-vector weather, component and post-extinction fire indices,
  alternative administrative overlap counts and concurrent-area measures
  add narrower or overlapping detail. Fractional count fields and ambiguous
  structural hazard classes need definition checks. Keep daily and hourly FWI
  and paired local overlap counts for the initial analysis.

### Publication review

The BI file is local and Git-ignored pending explicit approval. The included
event key can link to the public PRFD tables. WGS84 coordinates, parish and
precise timestamps can also identify an incident when combined with other
records. Station labels describe the nearest facility and can add operational
context to that linkage. Cause and classification values describe incidents.
Density fields are area-level measures, and area, terrain, weather and
concurrency values can add precision to event matching when combined. The
projection excludes free-text notes, toponyms and secondary linkage codes.
The group should confirm whether the full event key, points and time precision
are appropriate for any public deliverable.

The source is PRFD v3, published 8 November 2026 by Rui Lopes Almeida, Sofia
Cerasoli and Abílio Pacheco Pereira, with the core fire record from ICNF/SGIF.
Credit the creators, link the release and the CC BY 4.0 licence, and identify
the derivative changes: field renaming and typing, blank normalisation, the
NUTS II case correction, and the BI projection. The project joined no
additional inputs. [PRFD v3 release](https://doi.org/10.5281/zenodo.24064308)
[CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)

## Identifiers and record duplication

| Identifier | Non-null | Distinct non-null | Rows in repeated values | Extra repeats |
| --- | --- | --- | --- | --- |
| `codigo` | 824,488 | 824,488 | 0 | 0 |
| `codigo_sado` | 494,523 | 291,686 | 265,800 | 202,837 |
| `ba_cod_associacao` | 824,488 | 824,488 | 0 | 0 |
| `ba_cod_estimado` | 64,023 | 64,023 | 0 | 0 |
| `idpt_fire_sprd` | 84 | 80 | 8 | 4 |
| `reacendimento_incendio_pai` | 28,783 | 15,546 | 18,176 | 13,237 |

`codigo` is complete and unique, which rules out exact full-record
duplicates. Distinct SGIF codes can still refer to similar or related
real-world occurrences.
`ba_cod_associacao` equals `codigo` in 824,488
rows. Use `ba_metodo` to identify a perimeter link within the CSV.
5,704 rows have a filled parent
reference absent from the event key. Repeated parent codes can represent
several reignitions associated with one recorded parent.

## Coverage and useful distributions

Alert timestamps run from **1980-01-30 19:55:00 UTC** to
**2025-12-31 18:10:00 UTC**. There are 8,254 records
in 2025 across 12 months (Jan–Dec). Annual row counts range
from 2,345 in 1980 to 41,638 in 2005.
These timestamps show the dates represented in the file. Historical reporting
changes can affect comparisons across years.

District, municipality, parish and WGS84 coordinate fields are complete.
There are 18 district labels,
278 municipality–district pairs and
4,031 parish–municipality–district
combinations. These are recorded labels or combinations. They do not establish
the number of legally distinct administrative units across all years. The WGS84
latitude spans 36.9668 to 42.4486° and
longitude spans -9.6170 to -6.1192°.
The publisher locates 1980–2000 events using toponyms, with median location
uncertainty of 9.5 km, and describes 2001 onward as having field coordinates.
District and point fields refer to origin. [PRFD coverage notes](https://zenodo.org/records/24064308)

| Dimension | Exact row counts |
| --- | --- |
| Fire type | Florestal 736,776, Agrícola 87,695, Queima 17 |
| Five largest recorded district counts | Porto 172,601, Braga 95,852, Viseu 73,329, Lisboa 63,068, Aveiro 61,237 |
| NUTS II | blank 494,712, NORTE 184,962, CENTRO 106,217, LISBOA 20,930, ALENTEJO 12,001, ALGARVE 5,666 |
| Burned-area class | [Area-1] 676,268, [Area1-10] 119,915, [Area10-50] 18,123, [Area100-500] 4,496, [Area-50-100] 4,088, [Area500-1000] 840, [Area+1000] 758 |
| Perimeter method | blank 760,465, BLIND 53,665, PAFA 8,763, FRP 1,595 |
| Fire Radiative Energy assignment phase | Nenhum 817,217, Poligono 7,214, Ponto 57 |

| Alert month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rows | 7,187 | 22,246 | 43,265 | 31,872 | 32,330 | 71,436 | 162,691 | 227,046 | 147,531 | 58,295 | 14,138 | 6,451 |

Selected numeric summaries use the entire non-null population for each field.
Zeros and extremes are included. Displayed values are rounded.

| Field (unit) | Non-null | Zero | Min | Median | Mean | P95 | P99 | Max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `area_total` (ha) | 824,488 | 21,274 | 0 | 0.1 | 6.54 | 6 | 70 | 65,478.29 |
| `area_total_estimada` (ha) | 824,488 | 0 | 1e-12 | 0.1 | 6.67 | 6.77 | 73.3 | 65,478.29 |
| `duracao_horas` (h) | 824,448 | 88,227 | 0 | 1 | 2.75 | 13 | 24.23 | 4,371 |
| `duracao_horas_estimado` (h) | 824,488 | 0 | 0.016667 | 1.25 | 2.92 | 14.25 | 25 | 1,249.82 |
| `tempo1_intervencao` (min) | 494,712 | 2,399 | 0 | 12 | 12.86 | 25 | 45 | 120 |
| `ha_hora` (ha/h) | 824,488 | 21,607 | 0 | 0.09375 | 19.21 | 2.22 | 17.57 | 453,180 |
| `ha_hora_estimado` (ha/h) | 824,488 | 0 | 1.2e-11 | 0.1 | 0.88115 | 2.25 | 11.25 | 7,440 |
| `fwi` (index) | 824,486 | 0 | 3.1531e-08 | 20.97 | 21.61 | 42.45 | 52.37 | 101.26 |
| `temperatura` (°C) | 824,486 | 0 | -4.93 | 21.66 | 21.67 | 31.55 | 34.97 | 46.37 |
| `humidade_relativa` (%) | 824,486 | 0 | 4.83 | 54.67 | 55.87 | 88.43 | 94.65 | 100.01 |
| `dist_cbs_m` (m) | 824,488 | 10,049 | 0 | 3,806 | 4,383.3 | 10,513 | 15,286 | 3,141,387 |

Fields can be available in very different proportions by alert period. The
following calendar bands illustrate coverage of selected fields. They are
practical groupings for the audit.

| Non-null field | 1980–2000 (329,776 rows) | 2001–2013 (355,237 rows) | 2014–2025 (139,475 rows) |
| --- | --- | --- | --- |
| `codigo_sado` | 0 (0.00%) | 355,048 (99.95%) | 139,475 (100.00%) |
| `dh1_intervencao` | 7,793 (2.36%) | 143,613 (40.43%) | 139,151 (99.77%) |
| `tempo1_intervencao` | 0 (0.00%) | 355,237 (100.00%) | 139,475 (100.00%) |
| `nuts2` | 329,776 (100.00%) | 0 (0.00%) | 0 (0.00%) |
| `nuts3` | 329,776 (100.00%) | 0 (0.00%) | 0 (0.00%) |
| `area_agric` | 0 (0.00%) | 355,237 (100.00%) | 139,475 (100.00%) |
| `cod_causa` | 329,776 (100.00%) | 124,484 (35.04%) | 122,998 (88.19%) |
| `tipo_causa` | 194,671 (59.03%) | 124,484 (35.04%) | 122,998 (88.19%) |
| `ba_metodo` | 21,184 (6.42%) | 22,667 (6.38%) | 20,172 (14.46%) |
| `gpp_8d` | 0 (0.00%) | 330,928 (93.16%) | 132,090 (94.71%) |

## Data quality and decisions deferred

- **Timing.** 0 rows have a date
  component different from the parsed UTC alert. Reported extinction precedes
  alert in 3,173 rows, and estimated
  extinction precedes alert in 0.
  Where timestamp pairs are present, 91
  first interventions precede alert, 4,706
  resolutions precede first intervention and 247
  conclusions precede resolution. Stored response-minute variables and timestamp
  availability differ. For example, `dh_conclusao` has 263,554 values and its
  latest date is 11 October 2023. All three stored response-minute fields are
  nonnegative. Check their relationship to the timestamps before deriving or
  comparing response intervals.
- **Area and duration.** The producer supplies reported and corrected or
  imputed area/duration fields. Reported and estimated area differ by over
  10⁻⁸ ha in 21,274 rows,
  including 0
  rows with positive reported area. In
  0 of
  494,712 rows with all three component
  areas present, their sum differs from the reported total by over 10⁻⁶ ha.
  Review when to use reported values, estimated values, zeros and outliers
  before selecting a cohort or calculating a rate.
- **Unresolved codes and units.** Observed reignition flags are
  blank 801,732, S 22,751, s 5. Preserve the exact source tokens pending
  a codebook. `rcm` includes 107,832 `-1` values of unconfirmed
  meaning. `perigosidade` has 17,992 non-null
  distinct strings and includes decimals. Fractions occur in
  816,223 values of `cos_n5_variedade`,
  97,892 of `dist_inc_simul5000` and
  68,151 of `dist_inc_simul500090`, despite
  dictionary count units. Their meanings, the dictionary's `[VERIFY]` entries
  and the precipitation accumulation window remain open.
- **Range checks.** Seven ERA5 relative-humidity values exceed 100% (maximum
  100.01% when rounded), and the maximum nearest-station distance is 3,141,387 m.
  Preserve these source values while their interpretation is checked. All
  coordinates fell within global latitude and longitude bounds.
- **Geography and completeness.** `nuts2` is blank for
  494,712 rows (60.00%).
  Compare coverage by period before applying NUTS or parish crosswalks. Complete
  ignition coordinates can include geocoded toponyms. An area attached to the
  ignition district can extend across district boundaries. The nearest fire
  station field is a straight-line proximity measure. The responding station,
  route and resources require additional data.
- **Selective satellite and linkage coverage.** The EFFIS and PBSA severity
  variables describe linked perimeters within their respective source windows.
  Each EFFIS class has 3,116
  filled values, each PBSA class has
  4,075 and the PT-FireSprd ID
  has 84. The data dictionary
  flags a link-score value above 0.6 as low confidence
  (19,890 rows).
  `fre_gj` is complete with 817,217 zeros. The dictionary describes this field
  for linked perimeters. The `Ponto` assignment phase also contains 57 positive
  values and describes assignment by ignition point. Interpret energy with
  `funcao` and `num_pontos_frp`.
- **Scope for exploration.** Usable dimensions include calendar time, district
  of origin, fire and cause groups, burned area, event duration, operational
  times, simultaneous fires, weather and terrain. Compare availability,
  measurement definitions and meaningful denominators within each subset.
  Exposure, dispatch staffing, service targets and causal counterfactuals
  require additional information.

## Local profiling and reproduction

YData Profiling 4.18.4 profiled **10,000 rows**
(1.21% of the file) across 125 fields.
It drew a uniform sample of row positions without replacement with pandas seed
2026. Eleven direct identifiers, geographic codes and free-text fields were
excluded from the report. Minimal settings use one worker with pairwise
correlations, interactions, missingness diagrams, text analysis, row previews
and duplicate examples disabled. The profile reported 305,363 missing cells
(24.4% within the sampled fields) and flagged right-skewed area and duration. It
observed only the uppercase `S` reignition marker, while the whole file contains
five lowercase `s` values. That difference illustrates the sampling limit for
rare categories and sparse satellite-linked subsets. Timestamp plots display
UTC clock values with the timezone label removed for YData compatibility.


The original HTML report is preserved as `_05_analysis/_00_data_profiling.html`.
The notebook defaults to `generate_profile = False`. When enabled, it draws a
uniform 10,000-row reservoir sample from the complete Parquet using one DuckDB
thread and seed 2026. This is deterministic for the same file and can select
different events from the original pandas sample. The exclusions and minimal
YData settings are retained.

The rebuilt Docker dev container uses `py_service` and Python 3.13.15.
DuckDB 2.0.1 and all 11 other direct dependencies matched their pins.
`python -m pip check` passed. The environment had approximately 15.35 GiB
of total memory, about 12 GiB available at inspection, and no finite cgroup
memory cap. Preparation uses an in-memory DuckDB connection, four threads
and a 4 GB DuckDB memory limit with temporary spill space.

Run from the repository root in an environment with the pinned requirements.

```bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=900 _03_notebooks/_00_nb_data_preparation.ipynb
```

The clean-kernel baseline comparison run took 91.5 s wall time, with 48.3 s
for the processed export, 1.3 s for the BI export and 34.5 s for validation.
The notebook measured 88.3 s from configuration through validation and
placement of both files. Saved Phase 0 cell timings total approximately
42.7 s for preparation and descriptive checks and 26.0 s for profiling.
The work performed differs between the two runs, so these measurements
give historical context only. A controlled performance comparison is
unavailable.

A clean-kernel run in a temporary directory with only the two source files
recreated both Parquets with identical SHA-256 digests. Preparation and
validation took 101.5 s, and the optional profiling cell took 25.5 s. YData
generated a self-contained HTML report with 10,000 rows and 125 fields and
emitted deprecation warnings. The original workspace HTML report passed
its pre-run SHA-256 check.

The course handout treats preparation as infrastructure for exploration,
explanation and communication. The local course examples use EM-DAT and
are separate from the FOGOS event population.

## Complete field dictionary and missingness

Each source column was read as text before conversion. Output types are
**str** for UTF-8 string, **i64** for nullable Int64, **f64** for nullable
Float64 and **UTC** for timestamp[ns, UTC]. Blank counts equal Parquet null
counts for every field. Percentages use all 824,488 rows and are rounded to
two decimals. Source definitions and `[VERIFY]` markers come from the supplied
dictionary. The `geom` dictionary entry is omitted below because it has no CSV
column.

### Event identity, alert, duration and origin

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `Codigo` → `codigo` | str | — | 0 (0%) | SGIF code of the fire (Forest Service); unique key linking all PRFD files |
| `CodigoSado` → `codigo_sado` | str | — | 329,965 (40.02%) | SADO code of the fire (Civil Protection) |
| `Ano` → `ano` | i64 | — | 0 (0%) | Year of the alert date |
| `Dia` → `dia` | i64 | — | 0 (0%) | Day of the alert date |
| `Mes` → `mes` | i64 | — | 0 (0%) | Month of the alert date |
| `Hora` → `hora` | i64 | h | 0 (0%) | Hour of the alert |
| `Tipo` → `tipo` | str | — | 0 (0%) | Fire type (forest or agricultural) |
| `DHInicio` → `dh_inicio` | UTC | date-time | 0 (0%) | Date/time of the alert (start of the fire; never imputed) |
| `DHFim` → `dh_fim` | UTC | date-time | 1,154 (0.14%) | Date/time of extinction (departure of the last firefighting team), as reported |
| `DHFimEstimado` → `dh_fim_estimado` | UTC | date-time | 0 (0%) | Date/time of extinction after the correction rules and multiple imputation (median of 10 imputations); see DHFim_Rules and Observacoes |
| `DuracaoHoras` → `duracao_horas` | f64 | h | 40 (0.00%) | Fire duration, as reported |
| `DuracaoHorasEstimado` → `duracao_horas_estimado` | f64 | h | 0 (0%) | Fire duration after the correction rules and multiple imputation (median of 10 imputations) |
| `NUTS2` → `nuts2` | str | — | 494,712 (60.00%) | NUTS II region of the point of origin |
| `NUTS3` → `nuts3` | str | — | 494,712 (60.00%) | NUTS III region of the point of origin |
| `Distrito` → `distrito` | str | — | 0 (0%) | District of the point of origin (harmonized) |
| `Concelho` → `concelho` | str | — | 0 (0%) | Municipality of the point of origin (harmonized) |
| `Freguesia` → `freguesia` | str | — | 0 (0%) | Parish of the point of origin (harmonized) |
| `Freguesia2014` → `freguesia2014` | str | — | 494,712 (60.00%) | [VERIFY] Parish of the point of origin after the 2013 administrative reorganization |
| `Local` → `local` | str | — | 135 (0.02%) | Toponym (nearest place name) of the point of origin |
| `INE` → `ine` | str | — | 0 (0%) | INE code of the parish of the point of origin |
| `DDCCFF2014` → `ddccff2014` | str | — | 494,712 (60.00%) | [VERIFY] DICOFRE code (district-municipality-parish) of the parish, 2013 reorganization |
| `QO` → `qo` | str | — | 0 (0%) | Operational grid cell (1 x 1 km) of the point of origin |
| `x_20790` → `x_20790` | f64 | m | 0 (0%) | X coordinate, EPSG:20790 (Lisbon / Portuguese National Grid) |
| `y_20790` → `y_20790` | f64 | m | 0 (0%) | Y coordinate, EPSG:20790 (Lisbon / Portuguese National Grid) |
| `x_3763` → `x_3763` | f64 | m | 0 (0%) | X coordinate, EPSG:3763 (ETRS89 / PT-TM06) |
| `y_3763` → `y_3763` | f64 | m | 0 (0%) | Y coordinate, EPSG:3763 (ETRS89 / PT-TM06) |
| `Lat_4326` → `lat_4326` | f64 | deg | 0 (0%) | Latitude, EPSG:4326 (WGS 84) |
| `Lon_4326` → `lon_4326` | f64 | deg | 0 (0%) | Longitude, EPSG:4326 (WGS 84) |
| `EstadoRegisto` → `estado_registo` | str | — | 505,410 (61.30%) | [VERIFY] Status of the record in SGIF |
| `ClassificacaoRegisto` → `classificacao_registo` | str | — | 329,776 (40.00%) | [VERIFY] Classification of the record in SGIF |
| `Observacoes` → `observacoes` | str | — | 729,005 (88.42%) | Notes; marked 'estimated' or 'anomaly' when timestamps or area were corrected or imputed |

### Cause classification

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `CodCausa` → `cod_causa` | str | — | 247,230 (29.99%) | Cause code, harmonized across periods t1-t5 to the current SGIF list |
| `TipoCausa` → `tipo_causa` | str | — | 382,335 (46.37%) | Type of cause |
| `GrupoCausa` → `grupo_causa` | str | — | 382,335 (46.37%) | Cause group |
| `DescricaoCausa` → `descricao_causa` | str | — | 382,335 (46.37%) | Description of the cause |

### Burned area and perimeter linkage

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `AreaPov` → `area_pov` | f64 | ha | 0 (0%) | Burned area of forest stands, as reported |
| `AreaMato` → `area_mato` | f64 | ha | 0 (0%) | Burned area of shrublands, as reported |
| `AreaAgric` → `area_agric` | f64 | ha | 329,776 (40.00%) | Burned area of agricultural land, as reported |
| `AreaTotal` → `area_total` | f64 | ha | 0 (0%) | Total burned area, as reported |
| `AreaTotalEstimada` → `area_total_estimada` | f64 | ha | 0 (0%) | Total burned area after multiple imputation of zero or missing values (median of 10 imputations); equal to AreaTotal when observed |
| `ClasseArea` → `classe_area` | str | — | 0 (0%) | Burned-area class |
| `BACodAssociacao` → `ba_cod_associacao` | str | — | 0 (0%) | Code of the fire used to attach the PBA perimeter (equal to Codigo for every record). Not a link indicator: linked records have a non-empty geom or a value in BAMetodo |
| `BACodEstimado` → `ba_cod_estimado` | str | — | 760,465 (92.23%) | Code of the fire proposed by the matching algorithm for the linked PBA perimeter (may differ from Codigo when the link was made manually) |
| `BAMetodo` → `ba_metodo` | str | — | 760,465 (92.23%) | Method of the PBA link: BLIND, PAFA or FRP; empty when no perimeter is linked |
| `BAScore` → `ba_score` | f64 | — | 760,465 (92.23%) | Similarity score S_ij of the PBA link (Eq. 1); lower is better; > 0.6 = low confidence |
| `BAMetodoManual` → `ba_metodo_manual` | str | — | 803,525 (97.46%) | 'Manual Introduction' when the PBA perimeter carries the fire code entered manually by ICNF; empty otherwise |

### Fire behaviour, severity and radiative energy

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `HaHora` → `ha_hora` | f64 | ha/h | 0 (0%) | Burned area per hour (AreaTotal / DuracaoHoras), as reported |
| `HaHoraEstimado` → `ha_hora_estimado` | f64 | ha/h | 0 (0%) | Burned area per hour from the estimated area and duration |
| `IDPT.FireSprd` → `idpt_fire_sprd` | str | — | 824,404 (99.99%) | Fire ID in PT-FireSprd (Benali et al., 2023), for the 84 cross-referenced major fires (column IDPT-FireSprd in the GeoPackage) |
| `Effis_Muito_Baixa_perc` → `effis_muito_baixa_perc` | f64 | % | 821,372 (99.62%) | Share of the linked perimeter in the EFFIS Very Low severity class (Sentinel-2, 2018-2025) |
| `Effis_Baixa_perc` → `effis_baixa_perc` | f64 | % | 821,372 (99.62%) | Share of the linked perimeter in the EFFIS Low severity class |
| `Effis_Média_perc` → `effis_media_perc` | f64 | % | 821,372 (99.62%) | Share of the linked perimeter in the EFFIS Moderate severity class |
| `Effis_Alta_perc` → `effis_alta_perc` | f64 | % | 821,372 (99.62%) | Share of the linked perimeter in the EFFIS High severity class |
| `Effis_Muito_Alta_perc` → `effis_muito_alta_perc` | f64 | % | 821,372 (99.62%) | Share of the linked perimeter in the EFFIS Very High severity class |
| `PBSA_Muito_Baixa_perc` → `pbsa_muito_baixa_perc` | f64 | % | 820,413 (99.51%) | Share of the linked perimeter with dNBR < 0.10 (Landsat, fires >= 100 ha, 1984-2022) |
| `PBSA_Baixa_perc` → `pbsa_baixa_perc` | f64 | % | 820,413 (99.51%) | Share of the linked perimeter with dNBR 0.10-0.27 |
| `PBSA_Média_perc` → `pbsa_media_perc` | f64 | % | 820,413 (99.51%) | Share of the linked perimeter with dNBR 0.27-0.44 |
| `PBSA_Alta_perc` → `pbsa_alta_perc` | f64 | % | 820,413 (99.51%) | Share of the linked perimeter with dNBR 0.44-0.66 |
| `PBSA_Muito_Alta_perc` → `pbsa_muito_alta_perc` | f64 | % | 820,413 (99.51%) | Share of the linked perimeter with dNBR >= 0.66 |
| `Funcao` → `funcao` | str | — | 0 (0%) | Phase in which FRE was computed: Poligono (fire with a PBA perimeter), Ponto (fire without perimeter, >= 0.5 ha of reported burned area, from the ignition point), or Nenhum (no hotspot assigned) |
| `FRE` → `fre` | f64 | MW x slot | 0 (0%) | Sum of the FRP of the hotspots assigned to the fire, one value per 15-min SEVIRI slot (FRE_GJ = 0.9 x FRE) |
| `Num_Pontos_FRP` → `num_pontos_frp` | i64 | count | 0 (0%) | Number of SEVIRI FRP hotspots assigned to the fire |
| `FRE_GJ` → `fre_gj` | f64 | GJ | 0 (0%) | Fire Radiative Energy, time-integrated SEVIRI FRP (2004-2024; fires with a linked perimeter) |

### Weather and fire weather

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `RCM` → `rcm` | str | class | 606,751 (73.59%) | IPMA rural fire risk index (RCM) |
| `Temperatura` → `temperatura` | f64 | degC | 2 (0.00%) | Air temperature at 2 m at the hour of the alert |
| `HumidadeRelativa` → `humidade_relativa` | f64 | % | 2 (0.00%) | Relative humidity at the hour of the alert |
| `VentoIntensidade` → `vento_intensidade` | f64 | km/h | 2 (0.00%) | Wind speed at 10 m at the hour of the alert |
| `VentoIntensidade_vetor` → `vento_intensidade_vetor` | f64 | km/h | 5 (0.00%) | Wind speed of the resultant wind vector |
| `VentoDirecao_vetor` → `vento_direcao_vetor` | f64 | deg | 5 (0.00%) | Wind direction of the resultant wind vector |
| `Precepitacao` → `precepitacao` | f64 | mm | 2 (0.00%) | Precipitation |
| `VentoDirecao` → `vento_direcao` | f64 | deg | 5 (0.00%) | Wind direction at the hour of the alert |
| `fwi` → `fwi` | f64 | — | 2 (0.00%) | Daily Fire Weather Index at the point of origin, alert date |
| `dsr` → `dsr` | f64 | — | 2 (0.00%) | Daily Severity Rating |
| `isi` → `isi` | f64 | — | 2 (0.00%) | Daily Initial Spread Index |
| `dc` → `dc` | f64 | — | 2 (0.00%) | Daily Drought Code |
| `dmc` → `dmc` | f64 | — | 2 (0.00%) | Daily Duff Moisture Code |
| `ffmc` → `ffmc` | f64 | — | 2 (0.00%) | Daily Fine Fuel Moisture Code |
| `bui` → `bui` | f64 | — | 2 (0.00%) | Daily Buildup Index |
| `hFWI` → `h_fwi` | f64 | — | 5 (0.00%) | Hourly FWI at the hour of the alert |
| `hFFMC` → `h_ffmc` | f64 | — | 5 (0.00%) | Hourly FFMC at the hour of the alert |
| `hISI` → `h_isi` | f64 | — | 5 (0.00%) | Hourly ISI at the hour of the alert |
| `MaxFWIh_48h_PosExtincao` → `max_fwi_h_48h_pos_extincao` | f64 | — | 15,080 (1.83%) | Maximum hourly FWI in the 48 h after extinction |
| `MaxFFMCh_48h_PosExtincao` → `max_ffmc_h_48h_pos_extincao` | f64 | — | 15,080 (1.83%) | Maximum hourly FFMC in the 48 h after extinction |
| `MaxISIh_48h_PosExtincao` → `max_isi_h_48h_pos_extincao` | f64 | — | 15,080 (1.83%) | Maximum hourly ISI in the 48 h after extinction |
| `MaxDC_48h_DiaPosExtincao` → `max_dc_48h_dia_pos_extincao` | f64 | — | 15,080 (1.83%) | Maximum daily DC in the 48 h after extinction |
| `MaxDMC_48h_PosExtincao` → `max_dmc_48h_pos_extincao` | f64 | — | 15,080 (1.83%) | Maximum DMC in the 48 h after extinction |
| `MaxBUI_48h_PosExtincao` → `max_bui_48h_pos_extincao` | f64 | — | 15,080 (1.83%) | Maximum BUI in the 48 h after extinction |

### Terrain, fuels, land use and vegetation

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `AltitudeMedia` → `altitude_media` | f64 | m | 0 (0%) | Mean altitude of the 1 x 1 km cell of the point of origin (25 m DEM) |
| `DecliveMedio` → `declive_medio` | f64 | % | 0 (0%) | Mean slope of the 1 x 1 km cell of the point of origin |
| `HorasExposicaoMedia` → `horas_exposicao_media` | f64 | h | 12,679 (1.54%) | Mean annual solar exposure at the point of origin |
| `Rugosidade` → `rugosidade` | f64 | m | 12,679 (1.54%) | Terrain ruggedness index (Riley et al., 1999) |
| `Perimetro` → `perimetro` | str | — | 810,664 (98.32%) | National forest or forest perimeter at the point of origin |
| `APS` → `aps` | str | — | 793,724 (96.27%) | Protected area (RNAP) at the point of origin |
| `ModFarsite` → `mod_farsite` | str | — | 616,513 (74.78%) | Fuel model at the point of origin (Fernandes and Loureiro, 2021) |
| `AreaManchaModFarsite` → `area_mancha_mod_farsite` | f64 | ha | 617,175 (74.86%) | Area of the fuel-model patch at the point of origin |
| `CosN5Variedade` → `cos_n5_variedade` | f64 | count | 1 (0.00%) | Number of distinct COS level-5 land-use classes in the 1 x 1 km cell |
| `Perigosidade` → `perigosidade` | str | class | 0 (0%) | Structural fire hazard level (Verde and Zezere, 2010) |
| `gpp_8d` → `gpp_8d` | f64 | kg C m-2 per 8 d | 361,470 (43.84%) | Gross primary productivity of the last 8-day composite before ignition (500 m; 2001-2025) |
| `gpp_acum_ms` → `gpp_acum_ms` | f64 | [VERIFY unit] | 330,613 (40.10%) | [VERIFY] GPP accumulated since 1 January, converted to dry matter (NPP/GPP = 0.5; 2.2 g DM per g C) |
| `fapar` → `fapar` | f64 | 0-1 | 367,096 (44.52%) | Fraction of absorbed PAR, last composite before ignition (main algorithm only) |
| `lai` → `lai` | f64 | m2 m-2 | 367,096 (44.52%) | Leaf area index, last composite before ignition (main algorithm only) |
| `ndvi` → `ndvi` | f64 | — | 335,248 (40.66%) | NDVI, last 16-day composite before ignition (good or marginal reliability) |
| `evi` → `evi` | f64 | — | 335,248 (40.66%) | EVI, last 16-day composite before ignition (good or marginal reliability) |
| `ndii7` → `ndii7` | f64 | — | 335,248 (40.66%) | NDII7 = (NIR - SWIR 2.1 um) / (NIR + SWIR 2.1 um), last 16-day composite before ignition |

### Human exposure and roads

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `DendidadeRV` → `dendidade_rv` | f64 | m/ha | 6 (0.00%) | Road density in the 1 x 1 km cell of the point of origin |
| `DensidadeResidentes` → `densidade_residentes` | f64 | inhab/ha | 26,121 (3.17%) | Resident population density of the nearest statistical subsection |
| `DensidadeEdificios` → `densidade_edificios` | f64 | buildings/ha | 23,627 (2.87%) | Building density of the nearest statistical subsection |

### Response, reignition, station proximity and concurrent fires

| Original → prepared name | Type | Unit | Blank / null, n (%) | Definition |
| --- | --- | --- | --- | --- |
| `DH1Intervencao` → `dh1_intervencao` | UTC | date-time | 533,931 (64.76%) | Date/time of the first intervention |
| `DHResolucao` → `dh_resolucao` | UTC | date-time | 676,402 (82.04%) | Date/time of the resolution |
| `DHConclusao` → `dh_conclusao` | UTC | date-time | 560,934 (68.03%) | Date/time of the conclusion |
| `Tempo1Intervencao` → `tempo1_intervencao` | f64 | min | 329,776 (40.00%) | Time between the alert and the first intervention |
| `TempoResolucao` → `tempo_resolucao` | f64 | min | 329,776 (40.00%) | Time between the first intervention and the resolution |
| `TempoRescaldo` → `tempo_rescaldo` | f64 | min | 329,776 (40.00%) | Time between the resolution and the conclusion (mop-up) |
| `Reacendimento` → `reacendimento` | str | 0/1 | 801,732 (97.24%) | Reignition flag (1 if the fire is a reignition) |
| `Reacendimento_IncendioPai` → `reacendimento_incendio_pai` | str | — | 795,705 (96.51%) | If a reignition, code of the parent fire |
| `OriginouReacendimento` → `originou_reacendimento` | i64 | 0/1 | 329,776 (40.00%) | Fire caused a reignition (0 or 1) |
| `Reacendimentos` → `reacendimentos` | i64 | count | 329,776 (40.00%) | [VERIFY] Number of reignitions originated by the fire |
| `FonteAlerta` → `fonte_alerta` | str | — | 332,772 (40.36%) | Source of the alert |
| `Dist_CBS_m` → `dist_cbs_m` | f64 | m | 0 (0%) | Straight-line distance to the nearest fire station |
| `CBS` → `cbs` | str | — | 0 (0%) | Nearest fire station (straight line) |
| `AreaTotalIncSimul5000` → `area_total_inc_simul5000` | f64 | ha | 692 (0.08%) | Sum of the burned areas of fires simultaneously active with the recorded fire and with origin within 5 km |
| `NIncSimulDistrito` → `n_inc_simul_distrito` | i64 | count | 0 (0%) | Number of fires simultaneously active (fully or partially) with the recorded fire, with origin in the same district |
| `NIncSimulConcelho` → `n_inc_simul_concelho` | i64 | count | 0 (0%) | Number of fires simultaneously active (fully or partially) with the recorded fire, with origin in the same municipality |
| `NIncSimulDistrito90` → `n_inc_simul_distrito90` | i64 | count | 0 (0%) | Number of fires active during the first 90 min after the alert of the recorded fire, with origin in the same district |
| `NIncSimulConcelho90` → `n_inc_simul_concelho90` | i64 | count | 0 (0%) | Number of fires active during the first 90 min after the alert of the recorded fire, with origin in the same municipality |
| `NIncSimul500090` → `n_inc_simul500090` | i64 | count | 0 (0%) | Number of fires active during the first 90 min after the alert of the recorded fire, with origin within 5 km |
| `DistIncSimul500090` → `dist_inc_simul500090` | f64 | count | 11 (0.00%) | [VERIFY] Number of fires active during the first 90 min after the alert, with origin in the same district and within 5 km |
| `AreaTotalIncSimul500090` → `area_total_inc_simul500090` | f64 | ha | 11 (0.00%) | Sum of the burned areas of fires active during the first 90 min after the alert, with origin in the same district and within 5 km |
| `NIncSimul5000` → `n_inc_simul5000` | i64 | count | 0 (0%) | Number of fires simultaneously active (fully or partially) with the recorded fire, with origin within 5 km |
| `DistIncSimul5000` → `dist_inc_simul5000` | f64 | count | 692 (0.08%) | [VERIFY] Number of fires simultaneously active with the recorded fire, with origin in the same district and within 5 km |
| `NIncSimul5000_Estimado` → `n_inc_simul5000_estimado` | i64 | count | 0 (0%) | As NIncSimul5000, computed with the estimated end times |
| `NIncSimulConcelho_Estimado` → `n_inc_simul_concelho_estimado` | i64 | count | 0 (0%) | As NIncSimulConcelho, computed with the estimated end times |
| `NIncSimulDistrito_Estimado` → `n_inc_simul_distrito_estimado` | i64 | count | 0 (0%) | As NIncSimulDistrito, computed with the estimated end times |
| `NIncSimul500090_Estimado` → `n_inc_simul500090_estimado` | i64 | count | 0 (0%) | As NIncSimul500090, computed with the estimated end times |
| `NIncSimulConcelho90_Estimado` → `n_inc_simul_concelho90_estimado` | i64 | count | 0 (0%) | As NIncSimulConcelho90, computed with the estimated end times |
| `NIncSimulDistrito90_Estimado` → `n_inc_simul_distrito90_estimado` | i64 | count | 0 (0%) | As NIncSimulDistrito90, computed with the estimated end times |
