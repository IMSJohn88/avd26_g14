# Stage A implementation report

**Ready for review of Chapters 1 and 2.** All three notebooks ran from fresh kernels, the processed event table reproduced byte for byte, and the five analytical answers matched the presentation evidence. The local Power BI project retains its five-page design and integration refresh until the BI phase.

The [benchmark comparisons](STAGE_A_RECONCILIATION.tsv), [field parity checks](STAGE_A_PARITY.tsv), [grouped comparisons](STAGE_A_QA.tsv), [environmental cells](STAGE_A_ENVIRONMENT.tsv) and [107-field register](PROCESSED_FIELDS.tsv) give the supporting detail. The registers contain aggregate results and column definitions.

## A. Working tree and recovery

The change was made on `terraguard_dev_report` from `f6aafdc`. The user’s report-branch brief supersedes the earlier branch and scope guidance for this stage. The initial working tree was clean. The final state is deliberately unstaged.

```text
_00_references/                       Local teaching and project material
_01_data/
  _01_raw/                            FOGOS.csv and FOGOS-metadata.csv
  _02_processed/fires.parquet          Local build
_02_notebooks/_01_nb_dataset.ipynb
_03_report/
  _01_business.md
  _02_data.md
  _03_exploratory.ipynb
  _04_explanatory.ipynb
  _05_page/
    _01_powerbi/TerraGuard2030/     Project, report and model
    _02_report/                       Reserved for the approved executive export
  _06_conclusion.md
  _07_appendices.md
_04_src/                              11 reusable Python modules
_05_documentation/                    Contracts, catalogue, evidence and this record
_06_deliverables/                     Reserved for approved files
.devcontainer/  docker/  requirements.txt  README.md  .gitignore
```

The four Markdown sources contain provisional outlines. The two chapter notebooks carry the earlier analysis and figures. The Page and deliverable directories use empty placeholders. The PBIP keeps its sibling project names one level below the approved container so its relative model binding resolves. The Dev Container, Compose, Dockerfile, Python pins, references and raw files remain in place.

Before edits, 285 files were copied and checked, including the notebooks with saved images, editable project, documentation, Python source, configuration, original processed benchmarks and all six PBIX files. The verified local archive is `.tmp/stage_a/presentation_and_implementation.zip` with SHA-256 `8771ea8df2cb13e9776e3710494938b86a30e0718601b9c3b9eff5b03c3bbde4`. Its [local manifest](../.tmp/stage_a/snapshot_checksums.tsv) contains a SHA-256 per entry. Open it into a separate private folder for recovery. The pre-executive notebook, change inventories and alternate pages remain available locally. The six PBIX files include both presentation variants and the December 13–16 snapshots. The 16 December alternative is valuable refinement evidence. The archive is ignored and local to this checkout. A separate clone does not include that evidence.

The old notebooks and the editable project moved from `_02_notebooks/` and `_03_reports/` respectively. The old 1980–2025 snapshot, 2000–2025 analytical projection and report-branch integration extract were removed from the active data tree after parity checks. The old manual export entry point was retired. The integration branch’s published file and services were untouched. Course practice data, Disaster Intelligence, classroom exercises, peer examples and caches stay outside delivery. No separately identifiable professor clarification dated 29 December 2026 was supplied in the local reference tree. The user’s instructions supply the Stage A scope.

## B. Build, lineage and contract

[Original v3 release](https://doi.org/10.5281/zenodo.24064308) · [Attribution and licence](../README.md#attribution) · [Raw-to-processed instructions](../README.md#stage-a-and-local-reproduction)

| Raw input | Bytes | Verified release MD5 |
|---|---:|---|
| `FOGOS.csv` | 856,790,272 | `cc7a8dec7aa6c661b61e4737fc3d3031` |
| `FOGOS-metadata.csv` | 15,312 | `c9ae2f3beec2135c61af65eb5e11f67b` |

The CSV has 824,488 events and 136 fields. Its dictionary has 137 records and five fields, including a geometry entry for the separate spatial product. Source verification checks hashes, row width, key uniqueness, types and dictionary coverage. The complete 1980–2025 population is typed once in a session-local DuckDB table. Calendar coverage and quality diagnostics use that release.

The old workflow created a 208,132,942-byte full snapshot, a 93,041,136-byte analysis file and a 53,678,353-byte BI projection. One execution now reads the raw inputs and writes only [the local processed file](../_01_data/_02_processed/fires.parquet). Temporary database objects support QA and a same-directory staging file protects readers during rebuilds. The file is sorted by event key, Zstandard compressed, **23,279,350 bytes**, with **110,444 distinct, nonblank event keys**. Its observed UTC coverage is 2 January 2016 16:02 to 31 December 2025 18:10. All ten years and 12 months per year are present. Alert time describes the recorded detection or report.

| UTC alert year | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Events | 16,104 | 21,006 | 12,274 | 10,831 | 9,619 | 8,186 | 10,390 | 7,525 | 6,255 | 8,254 |

The [register](PROCESSED_FIELDS.tsv) lists exact stored names, types, sources, purposes, null counts and compatibility for each field. All 68 historical import fields are present. Another 36 fields retain source details for geography, size components, alternate timestamps, recorded response intervals, workload, meteorology, fuel, terrain, vegetation and reignition checks. These include the source parent pointer used to distinguish absent and unresolvable links. The last three fields provide the administrative cutoff, seven-day parent eligibility and the earliest qualifying gap in hours. SQL aliases expose 73 of the former 75 analytical columns, with the original timestamp types restored in UTC. The lookup excludes the operational grid and free-text observations. Preparation checks notes only in the full-release quality audit. Coordinates, precise location descriptions, secondary incident keys and other unused source fields stay outside the file.

The 68 original BI-compatible fields preserve the decade’s previous values, nulls, types, labels and sort keys, including the historical sort positions of 2 and 3. Reported area uses DECIMAL(29,21), with all 268 valid zeroes retained and zero missing or negative reported totals. Exactly nine records equal 100 ha and remain in the smaller category. Unknown reignition status occurs on 11,823 records. Estimated area and duration, the original class and both reported and estimated ends are kept separately. Keys, locations and instants remain linkable. Keep this table local and project only the import fields required in the future BI model.

### Observation boundary and linkage

The full release resolves trimmed reported parent keys before restricting child years. Exact matches may fail chronology or district and municipality agreement. Parent end must be at or after parent alert and strictly before the child alert. All 6,962 recorded code-711 children were independently checked against the prior complete release. The checks found 5,994 nonblank keys, 5,944 exact matches, 5,677 valid links and 5,594 timed alerts. Of the 5,944 matches, 267 fail link rules. Another 83 miss valid end timing. The 3,291 first timed alerts in the child-period audit answer a separate question.

The complete lookup found zero matched parents before 2016 for in-scope alerts and zero timed links from cycle children to reference parents. The query accepts eligible links across periods. It checks these observed release boundaries before relying on the smaller population. The latest alert in the complete file is 31 December 2025 at 18:10 UTC. Preparation requires the full 168 hours from the reported parent end. The release-wide cutoff is persisted. Recheck the boundary and cohort before adopting any new release.

## C. Reconciliation

Both former Parquets were read from the verified pre-change snapshot for comparison only. Distinct event keys were joined in both directions. All 68 import fields and 73 retained exploration fields matched exactly across 110,444 events with zero differences in types, nulls, classifications or values. Some fields serve both readers. A separate fixed-window reconstruction checked membership, minimum hours and child multiplicity against the prior fact. There were 91,610 eligible parents and 2,913 affected across the decade, with zero eligibility or first-gap mismatches. The notebook repeats independent minimum-gap and eligibility checks before publication.

### Eight core metrics

| UTC period | M01 | M02 | Usable codes | M03 ha | M04 ha | M05 ha | M06 | M07 % | M08 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2016–2020 | 69,834 | 4,985 | 58,968 | 861,559.734339092 | 12.337253119 | 0.0542 | 625 | 0.894980% | 88.812533% |
| 2021–2025 | 40,610 | 1,977 | 39,653 | 581,312.823515710 | 14.314524095 | 0.0600 | 352 | 0.866782% | 89.090119% |

M01 counts distinct events including reignitions. M02 counts recorded code 711. Usable coverage is 84.44% and 97.64%. A separate zero-coverage group returned unavailable for M02. M03–05 use the sum, mean and median of nonnegative reported area. M06 counts strictly above 100 ha. M07 uses all area-eligible events. M08 uses all eligible reported hectares. The independent historical and new calculations agree across both periods, including the medians and rare-event area shares.

### Q1 and Q2 · Reference against cycle

| Indicator | Observed change | Fictional target |
|---|---:|---:|
| Recorded events | −41.847811% | −30% |
| Reported hectares | −32.527856% | −30% |
| Mean reported size | +16.026833% | 0% |

| Reported category | Reference contribution | Cycle contribution | Change in ha per event |
|---|---:|---:|---:|
| ≤100 ha | 1.380226136755 | 1.561697596806 | +0.181471460052 |
| >100 ha | 10.957026982630 | 12.752826498631 | +1.795799516001 |
| Overall | 12.337253119384 | 14.314524095437 | +1.977270976053 |

Each component uses the national event count in its own period. The larger category explains 90.8221249263% of the increase. Preserve the unrounded totals and inputs in the register for the later slopegraph and waterfall. Targets come from the stored fictional scenario. National changes cannot measure company performance.

### Q3 and Q4 · Cycle large fires

- **Recorded cause.** Incendiarismo - Imputáveis accounts for 134/352, or 38.07%. Median reported area is 395.60 ha versus 276.02 nationally. Two missing, 45 indeterminate and 20 reignition classifications remain in the national base. Recorded classification supports comparison and cannot establish causation.
- **Operations.** Vila Real 62, Viseu 31 and Guarda 27 total 120/352. The selected July–September, 13:00–18:59 Europe/Lisbon window contains 176/352. Across the decade all UTC year, local month and local hour checks pass. The local clock differs for 94,789 records and changes the month for 90, with no year reassignment.
- **Environment.** The daily FWI ≥30 and structural hazard ≥2 intersection has 188/352 large fires, a 53.409091% share. The conditional rate is 188/5,480, or 3.430657%. Of 40,610 cycle events, 40,473 have eligible reported area, daily FWI and structural hazard. The district, time and environment selections intersect in 36 large fires.

Each cell below shows **large / all eligible**. The first hazard band starts at zero. The top hazard band includes 5. All 25 cells match the baseline. [Machine-readable counts and both percentages](STAGE_A_ENVIRONMENT.tsv)

| Daily FWI | 0–<1 | 1–<2 | 2–<3 | 3–<4 | 4–5 |
|---|---:|---:|---:|---:|---:|
| <10 | 0 / 769 | 3 / 2,287 | 1 / 2,600 | 11 / 2,674 | 36 / 2,778 |
| 10–<20 | 0 / 829 | 0 / 2,586 | 4 / 2,244 | 7 / 1,811 | 6 / 1,255 |
| 20–<30 | 1 / 998 | 3 / 3,056 | 9 / 2,614 | 18 / 1,971 | 35 / 1,302 |
| 30–<50 | 2 / 1,167 | 18 / 3,233 | 30 / 2,375 | 37 / 1,624 | 56 / 890 |
| ≥50 | 1 / 227 | 9 / 592 | 19 / 326 | 29 / 182 | 17 / 83 |

The [distribution comparisons](STAGE_A_QA.tsv) match in all 9,597 populated groups across 16 checks. They compare grouped record counts, large counts, summed area and medians on the same keys, including unknown levels. The original five-unit FWI analysis remains in exploration. The 25 broad environmental cells serve the concentration comparison.

### Q5 · Direct links by parent period

| Cycle size | Recorded | Code 711 | Unknown | Missing reported end | Incomplete week | Eligible | Affected | Seven-day rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| >100 ha | 352 | 20 | 2 | 0 | 0 | 330 | 37 | 11.212121% |
| ≤100 ha | 40,258 | 1,957 | 955 | 37 | 12 | 37,297 | 714 | 1.914363% |

Use a usable non-reignition classification, key, nonnegative area, locality and valid reported chronology. The relative observed rate is 5.85684152449×. There were 62 qualifying linked children of affected large parents. Each parent contributes once. First links at 0, 6, 12, 24, 48, 72 and 168 hours total 0, 3, 6, 14, 24, 30 and 37. Thus 48 and 72 hours cover 64.86% and 81.08% of the 37 affected parents. The corresponding fixed-cohort rates are 24/330 and 30/330. Observed linked records cannot establish a recurrence probability under an intervention.

### Reproduction and safeguards

All 9 pinned requirements matched installed versions. Tests used Python 3.13.15, DuckDB 2.0.1, pandas 2.3.3, PyArrow 26.0.1 in the supplied environment. The Compose and Dev Container definitions were preserved. No new container build was attempted.

Each accepted dataset run used both original CSVs in a new kernel. The dataset was regenerated from its own folder and the project root. Final runs 3 and 4 used the current preparation modules. The first two successful runs also matched. Every accepted readback compared schema and both directions of the multiset difference. All four outputs had SHA-256 `d59bfb029ccaac7fd064fa8f65df67198592526a4db6b592291862fa2bce43b8`. A deliberate validation exception in a temporary directory left the previous test destination intact with no temporary staging residue. Initial development runs exposed a relation API incompatibility, a missing import, a missing path constructor and an outdated validation view. All four were resolved before acceptance.

## D. Notebook and module changes

| Notebook | Executed code cells | Saved figures | Clean runs from root and own folder |
|---|---:|---:|---|
| [_01_nb_dataset.ipynb](../_02_notebooks/_01_nb_dataset.ipynb) | 23 | 1 | Both |
| [_03_exploratory.ipynb](../_03_report/_03_exploratory.ipynb) | 65 | 64 | Both |
| [_04_explanatory.ipynb](../_03_report/_04_explanatory.ipynb) | 8 | 5 | Both |

The dataset cells cover the source, typed ingestion, coverage, treatment, field selection, full parent lookup, scope, export and readback. The exploratory notebook uses an in-memory source-name view to preserve working SQL. Its timing audit uses the retained parent keys and rejects a missing matched parent. Both downstream notebooks read only the local file. Existing figures and chart decisions remain available for the next chapter review. Original outputs are retained in the archive.

**Scope changes for review.** Reassess exploratory cells 0, 3, 9–14, 23, 29, 33, 37, 45, 49, 53–59, 61–62, 68, 86–94 and 108 using zero-based positions. Annual plots, pooled coverage, historical severity and the child-period linkage summary now cover ten years. Pre-2016 source anomalies belong to preparation QA. Keep the 2017 sensitivity, both windows and the discovery evidence. Review the explanatory notebook’s recorded design variants, investor comparisons, causality wording, final page candidates and Desktop instructions before chapter acceptance. Q2 slopegraph and waterfall, the Q5 unit-chart candidate and the final executive layout remain future decisions.

| Modules | Responsibility |
|---|---|
| `_01_common`, `_02_metrics` | Root-relative file discovery, UTC DuckDB sessions, M01–M08 and shared labels and bands. |
| `_03_large_fire_analysis`, `_04_parent_reignitions` | Strategic comparisons, decomposition, parent lookup, child-timing diagnostics and seven-day cohorts. |
| `_11_ingestion`, `_12_preparation`, `_13_validation` | Parse verified raw data, project and validate the event contract, stage and publish. The separate `_32_bi_export` was consolidated here. |
| `_21_univariate`, `_22_multivariate`, `_23_visualisation` | Decade checks, cross-tabulations, retained exploratory comparisons and chart functions. |

## E. Power BI acceptance boundary

The [editable project](../_03_report/_05_page/_01_powerbi/TerraGuard2030/TerraGuard2030.pbip) and its 248 files matched the original hashes. The local inspection covered relative PBIP → Report → SemanticModel references, JSON parsing, page order, active page and the 49 distinct direct visual measure references against 102 measure declarations. The project still contains Baseline, Refined, Overview, Detail, Vision, 213 visual definitions and the original bookmarks. All report and model bytes match, including the connection and parameter. Ignored Desktop cache and local settings remain local.

The current Import parameter points to `https://raw.githubusercontent.com/IMSJohn88/avd26_g14/terraguard_dev_integration/` with relative path `_01_data/_03_bi/fact_fires.parquet`. The new Parquet is ready for local consumption. The integration service still supplies the presentation model. No remote refresh, model edit or publication took place. Static file checks cannot certify Desktop rendering. The BI phase must configure the local path, verify Parquet precision and refresh, evaluate DAX, check navigation and one-page output and independently reopen the submitted PBIX on Windows.

## F. Remaining limitations and decisions

- No material analytical discrepancy remained after reconciliation. Registry classifications, inconsistent response ceilings, fire attribution, missing classifications and release-end censoring remain substantive limitations. Distinguish the weather distribution from conditional rates.
- The presentation-era design notes and slide sequence are historical evidence. The post-presentation brief controls the final one-page scope. Confirm the original 29 December clarification when available.
- Notebook timing labels deserve review in Chapter 3. UTC calendar diagnostics and local staffing comparisons answer different questions. Fire alert clocks cannot identify ignition time.
- The processed file stays ignored. Future sharing or submission of keyed data requires separate approval. The local archive stays outside the deliverable set.

## G. Readiness

**Ready for business and data chapter development after Stage A review.** Chapter text, chart alternatives, executive redesign, BI source cutover, Windows runtime acceptance and final Word/PDF assembly remain later work. No Git state-changing operation was performed.
