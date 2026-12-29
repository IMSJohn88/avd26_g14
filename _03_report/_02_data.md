# 2. Data sources

## National fire records

Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira (2026), *Portuguese Rural Fire Database (PRFD), 1980–2025*, version 3. [Zenodo release and DOI](https://doi.org/10.5281/zenodo.24064308) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The authors harmonised rural fire records from Portugal’s Institute for Nature Conservation and Forests (ICNF), drawn from the national fire information system (SGIF), and added environmental data. The original CSV covers mainland Portugal from 1980 to 2025 and contains **824,488 events and 136 fields**. Each row represents one recorded event. A linked reignition has its own event key.

The analysis retains **110,444 distinct events** across two equal five-year windows. The 2016–2020 reference contains 69,834 events and the 2021–2025 operating cycle contains 40,610. Equal windows give each period five complete seasonal cycles. Exceptional years and changes in recording practice can still affect comparisons. Earlier records support quality checks and parent lookup during preparation. The proposed 2026–2030 strategy lies beyond the observations.

## From release to analytical table

The [dataset notebook](../_02_notebooks/_01_nb_dataset.ipynb) verifies the two release files, assigns explicit types and checks event keys, missing values and chronology. It matches reported parent keys against the full release before filtering by UTC alert year. It then derives size classes, calendar fields, weather bands and follow-up eligibility and validates the exported table on readback.

The resulting local file, `_01_data/_02_processed/fires.parquet`, contains 107 fields. District and municipality locate the alert. Reported and estimated area, duration and the source size class describe severity. Cause codes and groups describe the recorded classification. Weather, fire danger, vegetation and structural hazard describe conditions around the recorded origin. Parent identifiers and reported end times support follow-up analysis. The [appendices](_07_appendices.md) provide the reproduction steps and field definitions.

## Limits on interpretation

**Cause coverage.** A usable cause code was present for 58,968 of 69,834 reference events (84.44%) and 39,653 of 40,610 cycle events (97.64%). Cause groups were missing for 10,866 and 957 events respectively. A further 22,067 and 13,145 records explicitly classified the cause as indeterminate. National totals retain both groups. Better classification can change the apparent cause mix.

**Burned area.** Reported hectares are available for every retained event. The analysis keeps all 268 reported zeroes and uses the estimated series, which imputes zero or missing areas, for sensitivity checks. A large fire exceeds **100 reported hectares**. Events at exactly 100 ha remain in the smaller category. Related events may cover the same ground, so the sum can exceed the unique land area burned.

**Operational timing.** The alert marks when the fire was reported. Ignition may have occurred earlier. UTC alert year assigns the comparison period. Operational schedules use Europe/Lisbon time, including daylight saving. Local conversion moved 90 alerts into a different month across the decade, with no change of year.

**Reignition coverage.** Cause code 711 identifies recorded reignitions. Of 1,977 such cycle alerts, 1,502 supplied a parent key and 1,424 passed the matching, location, chronology and reported-end checks. An unlinked alert can still represent a real recurrence.

The seven-day comparison requires a parent with a usable cause other than 711, known locality and a valid recorded end at least 168 hours before the last alert on 31 December 2025 at 18:10 UTC. Twelve otherwise eligible cycle events ended too late for complete follow-up. Each eligible parent counts once if its first valid direct link occurs within seven days of its reported end. These records describe observed associations. Testing whether monitoring changes outcomes requires a separate evaluation.
