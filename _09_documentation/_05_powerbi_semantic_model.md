# TerraGuard Analytics — Power BI source and semantic model

## Report dataset

Use `_02_data/_03_bi/fogos_report.parquet`, a Zstandard Parquet made by projecting
ten fields from the existing 53-field analytical file. It retains all 824,488
recorded events, 46 alert years (1980–2025) and 18 mainland districts. It has
820,657 distinct projected value tuples and 3,831 additional occurrences of
those tuples. All occurrences are required for valid counts.

| Field | Parquet type | Nulls | Use |
| --- | --- | ---: | --- |
| `ano` | int64 | 0 | Fixed historical periods and 2017 sensitivity |
| `mes` | int64 | 0 | June–September cohort |
| `distrito` | string | 0 | Ignition-district rank and volume |
| `area_total` | double | 0 | Reported hectares and the ≥100 ha and ≥1,000 ha thresholds |
| `area_total_estimada` | double | 0 | Estimated hectares for sensitivity |
| `fwi` | double | 2 | Daily Fire Weather Index band |
| `humidade_relativa` | double | 2 | Relative humidity at alert (%) |
| `declive_medio` | double | 0 | Mean slope at ignition (%) |
| `grupo_causa` | string | 382,335 | Recorded group and classification coverage |
| `tipo` | string | 0 | Fire type, including `Florestal` |

The file is **12,282,751 bytes (11.71 MiB)**, a reduction of **69,141,873 bytes
(65.94 MiB, 84.92%)** from 81,424,624 bytes (77.65 MiB). The export was run
from a clean kernel using only section H of the preparation notebook. Open
that notebook at the repository root or notebook folder and run that cell
on its own with the analytical Parquet present. The cell stages the export,
checks the schema, coverage, null counts and area totals, and verifies exact
multiset equality with bidirectional DuckDB `EXCEPT ALL` before replacing the
report file. Reported and estimated totals are 5,392,482.96 and 5,503,439.16 ha.
Both match the analytical source. The physical field metadata matched too.
A second run from the notebook folder in an isolated workspace produced
a file with the same SHA-256 digest. [Preparation notebook](../_03_notebooks/_00_nb_data_preparation.ipynb)

## Existing Power BI project and connection

The project opens from
[`TerraGuard_Analytics.pbip`](../_06_reports/TerraGuard_Analytics/TerraGuard_Analytics.pbip).
Its PBIR report references the sibling semantic model by relative path. The
single existing report page is blank. The model uses TMDL at compatibility
level 1606, with a single M Import partition for `fact_fires`. The ten imported
columns use the names and types shown above.

The existing Power Query parameter `Data_URL` has the value below. Desktop
stored its metadata type as `Any` and the value is text. The parameter
definition and partition expression were preserved.

```text
https://raw.githubusercontent.com/IMSJohn88/avd26_g14/main/_02_data/_03_bi/
```

```powerquery
let
    Source = Parquet.Document(
        Binary.Buffer(
            Web.Contents(
                Data_URL,
                [RelativePath = "fogos_report.parquet"]
            )
        )
    )
in
    Source
```

Use **Anonymous** authentication, **Public** privacy and **Import** storage
mode. The user confirmed the GitHub import before the model edits. Refresh
and DAX execution against the edited model are pending. Desktop cache and
local settings stay outside version control.
[PBIP external editing](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-external-editing) ·
[Power Query Parquet connector](https://learn.microsoft.com/en-us/power-query/connectors/parquet)

## Implemented model

The model keeps one row per recorded event and uses `COUNTROWS` so repeated
projected rows still count. Year, month and the raw environmental fields
default to **Don't summarize**. The two area fields retain Sum.

| Calculated fields | Definition |
| --- | --- |
| `FWI Band` and `FWI Band Order` | Daily FWI below 30 or at least 30 |
| `Humidity Band` and `Humidity Band Order` | Relative humidity at alert <40%, 40–<60% or ≥60% |
| `Slope Band` and `Slope Band Order` | Mean terrain slope at ignition ≤10%, >10% to ≤20%, or >20% |
| `Cause Status` | Blank group → Missing. `Indeterminadas` → Indeterminate. Other recorded groups → Substantive |

The three band labels sort by their hidden numeric order columns. Missing
environmental readings remain blank. The one summer humidity reading above
100% stays in the ≥60% band. Q3 uses separate humidity and slope analyses
over June–September 2016–2025. Q4 uses the same period and the FWI-and-area-
complete population before selecting the two displayed groups.

| Disconnected table | Purpose |
| --- | --- |
| `Comparison Period` | Three scenarios for Q1 and Q2. Full decades 2006–2015 and 2016–2025 use ten calendar years. The sensitivity excluding 2017 uses nine. `Period` sorts by hidden `Period Order`. Other configuration fields are hidden |
| `Q2 Districts` | A list calculated from the distinct source districts. `RANKX` enumerates all district values, and `TREATAS` applies each candidate to the fact table. A four-district display selection leaves the ranking population at 18 |

Both supporting tables expose their usable axis labels. The model has no
relationships. The period table stores calendar definitions, and the rank
measures calculate the results from the imported events.

### Measures and changes from the handoff

The [fact table definition](../_06_reports/TerraGuard_Analytics/TerraGuard_Analytics.SemanticModel/definition/tables/fact_fires.tmdl)
contains the DAX, descriptions and numeric formats for **54 measures**.

| Display folder | Count | Measures and context |
| --- | ---: | --- |
| 00 Base Measures | 14 | Recorded events, reported and estimated area, large and very large counts and shares, area by size and forest type, and substantive cause coverage |
| 01 Historical Impact | 10 | Fixed-period totals, annual means, indices and changes against 2006–2015. The third scenario supplies the 2017-exclusion result |
| 02 Geography | 6 | District counts and reported or estimated area, plus the corresponding national ranks |
| 03 Weather and Terrain | 8 | Seasonal cohort helpers and separate applicable counts, qualifying counts and shares for humidity and slope |
| 04 Causes | 7 | Counts, shares, high-FWI large-fire counts, and full-cohort substantive cause coverage |
| 05 Headline Indicators | 7 | Fixed national 2016–2025 counts and shares |
| 06 Strategic Ambition | 2 | Fictional ≤0.70% planning constant for 2027–2031 and implied relative reduction from the historical pooled share |

The standalone `Substantive Reported Area` measure was folded into
`Substantive Reported Area Share`, its sole consumer. The fixed recent
measures clear fact filters and then apply 2016–2025 to reusable base
measures. The Q4 substantive numerator explicitly clears both cause filters
before applying the substantive classification, matching the coverage
denominator's cause-independent scope. Period totals and shared seasonal
helpers are hidden in the report field list and remain available to DAX.
Estimated-area measures were retained for the historical and geographic
sensitivity checks.

Q1's slopegraph should use the first two period labels and index 100 for
2006–2015. The third label supplies the sensitivity annotation. For Q2, use
`Q2 Districts[District]` with the period axis. For Q3, use separate views by
humidity and slope. For Q4, show both within-group rates and absolute
high-FWI large-fire counts, with cohort-wide coverage. The historical share
describes observed fires and the ambition is a planning assumption.

## Validation status

- **DuckDB checked** the approved Parquet locally against the explanatory
  notebook's expected numbers. All Q1 comparisons, Q2 ranks, 12 Q3 cells, four
  Q4 comparisons, classification coverage, and headline results reconciled.
- **Static model checks passed** for file structure, indentation and delimiters,
  names, dependencies, lineage tags, sort targets, numeric formats and
  partition definitions. The generated Web connection was preserved
  byte for byte. The blank report, PBIP pointers, cache and settings are
  unchanged. The container has no Desktop runtime or TOM/TMDL validator,
  so this is a structural check and DAX review.
- **Desktop pending** for parsing and loading the edited definitions, refreshing
  the two calculated tables and seven columns, and evaluating the measures.

[Explanatory notebook](../_03_notebooks/_02_nb_explanatory.ipynb) ·
[Explanatory handoff](./_04_explanatory_visualisations.md) ·
[TMDL reference](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview)

## Desktop validation

Open the existing PBIP and refresh it. Verify the ten imported source fields
and seven calculated columns in `fact_fires`. Use the following three
blocks in DAX Query View. Each block contains one or more result sets.

### 1. Base measures, headlines and Q1

```dax
EVALUATE
ROW (
    "Imported events", [Recorded Fires],
    "Reported ha", [Reported Burned Area],
    "Estimated ha", [Estimated Burned Area],
    "Large fires, all years", [Large Fires],
    "Very large fires, all years", [Very Large Fires],
    "Recent fires", [Recent Fires],
    "Recent large fires", [Recent Large Fires],
    "Recent very large fires", [Recent Very Large Fires],
    "Recent large fire share", [Recent Large Fire Share],
    "Recent very large fire share", [Recent Very Large Fire Share],
    "Recent very large area share", [Recent Very Large Area Share],
    "Recent forest type area share", [Recent Forest Type Area Share],
    "Fictional ambition", [Fictional Large Fire Ambition],
    "Implied relative reduction", [Ambition Relative Reduction]
)

EVALUATE
SUMMARIZECOLUMNS ( fact_fires[Cause Status], "Events", [Recorded Fires] )

EVALUATE
SUMMARIZECOLUMNS (
    'Comparison Period'[Period Order], 'Comparison Period'[Period],
    "Fires per year", [Q1 Annual Fires],
    "Reported ha per year", [Q1 Annual Reported Area],
    "Estimated ha per year", [Q1 Annual Estimated Area],
    "Fires index", [Q1 Fires Index], "Area index", [Q1 Reported Area Index],
    "Fires change", [Q1 Fires Change], "Area change", [Q1 Reported Area Change]
)
ORDER BY 'Comparison Period'[Period Order]
```

Expected totals are **824,488** fires, **5,392,482.96 reported ha** and
**5,503,439.16 estimated ha**. All-year large and very large counts are **6,397**
and **779**. Recent counts are **110,444**, **986** and **182**, with pooled shares
**0.893%** large and **0.165%** very large. Very large and forest-type shares of
reported area are **72.59%** and **98.96%**. The ambition is **0.70%** and its
implied relative reduction is **21.6%**. Across all years, cause status
counts are **382,335 Missing**, **243,837 Indeterminate** and **198,316
Substantive**. Percentage values returned without display formatting are
fractions.

| Period | Annual fires | Reported ha/year | Estimated ha/year | Fires index | Area index | Fires change | Area change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2006–2015 | 23,152.4 | 81,858.91 | 84,956.18 | 100.0 | 100.0 | 0.0% | 0.0% |
| 2016–2025 | 11,044.4 | 144,287.26 | 144,405.66 | 47.7 | 176.3 | −52.3% | +76.3% |
| 2016–2025 excluding 2017 | 9,937.6 | 100,327.95 | 100,459.51 | 42.9 | 122.6 | −57.1% | +22.6% |

### 2. Q2 district ranking

```dax
EVALUATE
ROW ( "Eligible districts", COUNTROWS ( 'Q2 Districts' ) )

EVALUATE
SUMMARIZECOLUMNS (
    'Comparison Period'[Period Order], 'Q2 Districts'[District],
    TREATAS ( { "Guarda", "Coimbra", "Castelo Branco", "Porto" }, 'Q2 Districts'[District] ),
    "Reported rank", [Q2 Area Rank], "Estimated rank", [Q2 Estimated Area Rank],
    "Reported area", [Q2 District Reported Area], "Estimated area", [Q2 District Estimated Area],
    "Count rank", [Q2 Count Rank], "Fires", [Q2 District Fires]
)
ORDER BY 'Comparison Period'[Period Order], 'Q2 Districts'[District]
```

Expect **18 eligible districts** and 12 displayed rows. For an all-district
check, remove the `TREATAS` line and rerun. Expect 54 rows with identical ranks
for the four featured districts.

| District | Reported ranks in scenario order | Estimated ranks | Recent count and rank |
| --- | --- | --- | --- |
| Guarda | 1 / 2 / 1 | 1 / 2 / 1 | 3,004 · #14 |
| Coimbra | 14 / 1 / 6 | 13 / 1 / 6 | 3,221 · #13 |
| Castelo Branco | 11 / 3 / 5 | 11 / 3 / 5 | 3,467 · #12 |
| Porto | 7 / 11 / 11 | 7 / 11 / 11 | 24,501 · #1 |

### 3. Q3 cells and Q4 cause coverage

```dax
EVALUATE
FILTER (
    SUMMARIZECOLUMNS (
        fact_fires[Humidity Band Order], fact_fires[Humidity Band],
        fact_fires[FWI Band Order], fact_fires[FWI Band],
        "Fires", [Q3 Humidity Fires], "Large fires", [Q3 Humidity Large Fires],
        "Share", [Q3 Humidity Large Fire Share]
    ),
    [Fires] > 0
)
ORDER BY fact_fires[Humidity Band Order], fact_fires[FWI Band Order]

EVALUATE
FILTER (
    SUMMARIZECOLUMNS (
        fact_fires[Slope Band Order], fact_fires[Slope Band],
        fact_fires[FWI Band Order], fact_fires[FWI Band],
        "Fires", [Q3 Slope Fires], "Large fires", [Q3 Slope Large Fires],
        "Share", [Q3 Slope Large Fire Share]
    ),
    [Fires] > 0
)
ORDER BY fact_fires[Slope Band Order], fact_fires[FWI Band Order]

EVALUATE
FILTER (
    SUMMARIZECOLUMNS (
        fact_fires[grupo_causa], fact_fires[FWI Band Order], fact_fires[FWI Band],
        TREATAS (
            { "Queimadas para gestão de pasto para gado", "Incendiarismo - Imputáveis" },
            fact_fires[grupo_causa]
        ),
        "Fires", [Q4 Cause Fires], "Large fires", [Q4 Cause Large Fires],
        "Share", [Q4 Cause Large Fire Share], "High FWI large fires", [Q4 High FWI Large Fires]
    ),
    [Fires] > 0
)
ORDER BY fact_fires[grupo_causa], fact_fires[FWI Band Order]

EVALUATE
FILTER (
    SUMMARIZECOLUMNS (
        fact_fires[FWI Band Order], fact_fires[FWI Band],
        "Applicable fires", [Q4 Coverage Cohort], "Substantive fires", [Q4 Substantive Cause Fires],
        "Coverage", [Q4 Cause Coverage],
        "Coverage with two groups selected",
            CALCULATE (
                [Q4 Cause Coverage],
                fact_fires[grupo_causa] IN { "Queimadas para gestão de pasto para gado", "Incendiarismo - Imputáveis" }
            )
    ),
    [Applicable fires] > 0
)
ORDER BY fact_fires[FWI Band Order]
```

For Q3, each panel totals **68,972** applicable fires and **766** large fires.
Entries below are large fires / applicable events.

| Separate stratum | FWI <30 | FWI ≥30 |
| --- | ---: | ---: |
| Humidity <40% | 68 / 5,021 | 424 / 12,414 |
| Humidity 40–<60% | 67 / 15,624 | 133 / 8,470 |
| Humidity ≥60% | 42 / 22,069 | 32 / 5,374 |
| Slope ≤10% | 28 / 16,800 | 165 / 13,085 |
| Slope >10–20% | 56 / 15,983 | 205 / 8,601 |
| Slope >20% | 93 / 9,931 | 219 / 4,572 |

| Q4 check | FWI <30 | FWI ≥30 |
| --- | ---: | ---: |
| Pasture management | 24/1,238 · 1.94% | 54/612 · 8.82% |
| Incendiarismo - Imputáveis | 71/7,672 · 0.93% | 225/6,127 · 3.67% |
| Full seasonal cause coverage | 21,657/42,714 · 50.7% | 16,181/26,258 · 61.6% |

The fixed high-FWI count column shows **54** for pasture management and **225**
for the arson-related group on both band rows. Coverage should be identical
with and without the selected cause groups.

Save the PBIP after the Desktop outputs match. The semantic model is the
Phase 4A checkpoint. Report visuals follow in Phase 4B after review.

## Publication and validation

The ten-field extract omits record identifiers, coordinates, exact timestamps,
municipality and parish, fire stations, operational response, concurrent
fires, and unused environmental and linkage variables. Year, month, district,
exact area and weather, and cause can still be combined to link distinctive
events to public source records. At 11.71 MiB the file is below the regular
GitHub limit of 100 MiB (104,857,600 bytes). The ten-field report Parquet
has been reviewed and approved for public distribution. It is the only
dataset eligible for staging under the current ignore rules.

Credit the Portuguese Rural Fire Database v3, released 8 November 2026 by
Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira, with core data
from ICNF/SGIF. Alongside the source link and CC BY 4.0 licence, record the
project's renaming, typing, blank normalisation, NUTS II spelling correction
and the analytical and ten-field report projections. No additional inputs
were joined.
[PRFD v3 release](https://doi.org/10.5281/zenodo.24064308) ·
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ·
[GitHub file size limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

