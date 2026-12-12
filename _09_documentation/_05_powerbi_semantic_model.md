# TerraGuard Analytics — Power BI source and semantic model

## Local report source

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

## Initial build in Power BI Desktop

The Linux development environment could generate and query the Parquet.
There was no TerraGuard PBIP in `_06_reports/` and no available Desktop
runtime. The model below is prepared for the Desktop-created project.

1. On Windows, create a blank Power BI Desktop report. Save as a **Power BI
   Project** at `_06_reports/TerraGuard_Analytics.pbip` if the installed
   version supports it. Use the PBIR and TMDL outputs that Desktop generates.
   If Power BI Project is unavailable, record the Desktop version and stop at
   that point for review.
2. In Power Query create the text parameter `ReportParquetPath` with the full
   host path of the local report Parquet as the current value. Create a blank
   query named `fact_fires` and use the M below. Apply the query in Import
   mode and verify Whole Number for year/month, Decimal Number for the five
   numeric measures or context variables, and Text for district, cause and
   type. If Desktop fails to infer those types, set the corresponding types
   explicitly. Preserve nulls and repeated rows.
3. Save the project in the shared workspace. **Return control once Desktop
   has saved the PBIP and its Report and SemanticModel directories with the
   ten-field import applied.** The next step is to inspect the generated
   definitions, apply the prepared calculations and reconcile DAX in Desktop.

```powerquery
let
    Source = Parquet.Document(File.Contents(ReportParquetPath))
in
    Source
```

The parameter value is a temporary local setting in the model definition.
Before any public release, replace the local path with a neutral value and
document how to configure it. Keep Desktop cache and local settings out of
source control, and review the model's expressions and saved queries for
paths. Test refresh with a new copy. No public source URL is configured.
[Power BI projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) ·
[Parquet connector](https://learn.microsoft.com/en-us/power-query/connectors/parquet)

## Model tables, columns and sorting

The imported `fact_fires` table keeps the source field names. Counts use
`COUNTROWS`. Add two disconnected tables. `Comparison Period` supplies the
two Q1 decades and the Q2 sensitivity scenario, including fixed calendar
year divisors. `Q2 Districts` is a source-derived list of 18 districts. Its
separate filter context lets the rank measures enumerate all districts
even when the visual shows four, and the measures pass each candidate district
to the fact table. There are no relationships or date dimensions in this model.

Create each table separately in Desktop. Sort Period by Period Order and
hide the period bounds, divisor, omitted year and sort key from Report view.
An omitted year of 0 represents a complete period.

```dax
Comparison Period =
DATATABLE (
    "Period", STRING, "Period Order", INTEGER,
    "First Year", INTEGER, "Last Year", INTEGER,
    "Omitted Year", INTEGER, "Years", INTEGER,
    {
        { "2006–2015", 1, 2006, 2015, 0, 10 },
        { "2016–2025", 2, 2016, 2025, 0, 10 },
        { "2016–2025 excluding 2017", 3, 2016, 2025, 2017, 9 }
    }
)

Q2 Districts =
SELECTCOLUMNS ( DISTINCT ( fact_fires[distrito] ), "District", fact_fires[distrito] )
```

Add each of the following as a calculated column on `fact_fires`. Sort the
three band labels by their matching order columns and hide the order columns.
Blank environmental readings stay blank. The one summer humidity reading
above 100% remains in the ≥60% band. Cause Status distinguishes missing,
explicitly indeterminate and substantive groups. The area thresholds live
in measures. The cutoffs are project analytical definitions.

```dax
FWI Band Order =
VAR FWIValue = fact_fires[fwi]
RETURN IF ( NOT ISBLANK ( FWIValue ), IF ( FWIValue < 30, 1, 2 ) )

FWI Band =
SWITCH ( fact_fires[FWI Band Order], 1, "FWI <30", 2, "FWI ≥30" )

Humidity Band Order =
VAR Humidity = fact_fires[humidade_relativa]
RETURN IF ( NOT ISBLANK ( Humidity ), SWITCH ( TRUE (), Humidity < 40, 1, Humidity < 60, 2, 3 ) )

Humidity Band =
SWITCH ( fact_fires[Humidity Band Order], 1, "<40%", 2, "40–<60%", 3, "≥60%" )

Slope Band Order =
VAR Slope = fact_fires[declive_medio]
RETURN IF ( NOT ISBLANK ( Slope ), SWITCH ( TRUE (), Slope <= 10, 1, Slope <= 20, 2, 3 ) )

Slope Band =
SWITCH ( fact_fires[Slope Band Order], 1, "≤10%", 2, ">10–20%", 3, ">20%" )

Cause Status =
VAR Cause = fact_fires[grupo_causa]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( Cause ), "Missing",
        Cause = "Indeterminadas", "Indeterminate",
        "Substantive"
    )
```

## DAX measures

After creating the columns and tables, paste the following block into Desktop's
DAX Query View. Run it before using **Update model with changes** to add the
measures. The final row tests the source row count and key headline values.
Apply model formats after loading the measures. Use Whole Number for event
counts and ranks, Decimal Number for annual means, indices and hectares,
and Percentage for share, coverage, change and ambition measures. Display
the historical baseline with three decimal places and the ambition with two.
[Power BI DAX Query View](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view)

```dax
DEFINE
    // Base event and area measures
    MEASURE fact_fires[Recorded Fires] = COUNTROWS ( fact_fires )
    MEASURE fact_fires[Reported Burned Area] = SUM ( fact_fires[area_total] )
    MEASURE fact_fires[Estimated Burned Area] = SUM ( fact_fires[area_total_estimada] )

    MEASURE fact_fires[Large Fires] =
        COALESCE ( CALCULATE ( [Recorded Fires], KEEPFILTERS ( fact_fires[area_total] >= 100 ) ), 0 )
    MEASURE fact_fires[Very Large Fires] =
        COALESCE ( CALCULATE ( [Recorded Fires], KEEPFILTERS ( fact_fires[area_total] >= 1000 ) ), 0 )
    MEASURE fact_fires[Large Fire Share] = DIVIDE ( [Large Fires], [Recorded Fires] )
    MEASURE fact_fires[Very Large Fire Share] = DIVIDE ( [Very Large Fires], [Recorded Fires] )
    MEASURE fact_fires[Very Large Reported Area] =
        CALCULATE ( [Reported Burned Area], KEEPFILTERS ( fact_fires[area_total] >= 1000 ) )
    MEASURE fact_fires[Very Large Area Share] =
        DIVIDE ( COALESCE ( [Very Large Reported Area], 0 ), [Reported Burned Area] )
    MEASURE fact_fires[Forest Type Reported Area] =
        CALCULATE ( [Reported Burned Area], KEEPFILTERS ( fact_fires[tipo] = "Florestal" ) )
    MEASURE fact_fires[Forest Type Area Share] =
        DIVIDE ( COALESCE ( [Forest Type Reported Area], 0 ), [Reported Burned Area] )
    MEASURE fact_fires[Substantive Cause Count] =
        COALESCE ( CALCULATE ( [Recorded Fires], KEEPFILTERS ( fact_fires[Cause Status] = "Substantive" ) ), 0 )
    MEASURE fact_fires[Substantive Cause Coverage] =
        DIVIDE ( [Substantive Cause Count], [Recorded Fires] )

    MEASURE fact_fires[Substantive Reported Area] =
        CALCULATE ( [Reported Burned Area], KEEPFILTERS ( fact_fires[Cause Status] = "Substantive" ) )
    MEASURE fact_fires[Substantive Reported Area Share] =
        DIVIDE ( COALESCE ( [Substantive Reported Area], 0 ), [Reported Burned Area] )

    // Measures shared by the national and district period comparisons
    MEASURE fact_fires[Period Recorded Fires] =
        VAR FirstYear = SELECTEDVALUE ( 'Comparison Period'[First Year] )
        VAR LastYear = SELECTEDVALUE ( 'Comparison Period'[Last Year] )
        VAR OmittedYear = SELECTEDVALUE ( 'Comparison Period'[Omitted Year] )
        RETURN
            IF (
                HASONEVALUE ( 'Comparison Period'[Period] ),
                CALCULATE (
                    [Recorded Fires],
                    fact_fires[ano] >= FirstYear && fact_fires[ano] <= LastYear
                        && fact_fires[ano] <> OmittedYear
                )
            )
    MEASURE fact_fires[Period Reported Area] =
        VAR FirstYear = SELECTEDVALUE ( 'Comparison Period'[First Year] )
        VAR LastYear = SELECTEDVALUE ( 'Comparison Period'[Last Year] )
        VAR OmittedYear = SELECTEDVALUE ( 'Comparison Period'[Omitted Year] )
        RETURN
            IF (
                HASONEVALUE ( 'Comparison Period'[Period] ),
                CALCULATE (
                    [Reported Burned Area],
                    fact_fires[ano] >= FirstYear && fact_fires[ano] <= LastYear
                        && fact_fires[ano] <> OmittedYear
                )
            )
    MEASURE fact_fires[Period Estimated Area] =
        VAR FirstYear = SELECTEDVALUE ( 'Comparison Period'[First Year] )
        VAR LastYear = SELECTEDVALUE ( 'Comparison Period'[Last Year] )
        VAR OmittedYear = SELECTEDVALUE ( 'Comparison Period'[Omitted Year] )
        RETURN
            IF (
                HASONEVALUE ( 'Comparison Period'[Period] ),
                CALCULATE (
                    [Estimated Burned Area],
                    fact_fires[ano] >= FirstYear && fact_fires[ano] <= LastYear
                        && fact_fires[ano] <> OmittedYear
                )
            )

    // Q1 uses the national cohort and the calendar divisor selected by the period axis
    MEASURE fact_fires[Q1 Annual Fires] =
        DIVIDE ( CALCULATE ( [Period Recorded Fires], REMOVEFILTERS ( fact_fires ) ), SELECTEDVALUE ( 'Comparison Period'[Years] ) )
    MEASURE fact_fires[Q1 Annual Reported Area] =
        DIVIDE ( CALCULATE ( [Period Reported Area], REMOVEFILTERS ( fact_fires ) ), SELECTEDVALUE ( 'Comparison Period'[Years] ) )
    MEASURE fact_fires[Q1 Annual Estimated Area] =
        DIVIDE ( CALCULATE ( [Period Estimated Area], REMOVEFILTERS ( fact_fires ) ), SELECTEDVALUE ( 'Comparison Period'[Years] ) )
    MEASURE fact_fires[Q1 Fires Index] =
        VAR Benchmark = CALCULATE ( [Q1 Annual Fires], FILTER ( ALL ( 'Comparison Period' ), 'Comparison Period'[Period Order] = 1 ) )
        RETURN 100 * DIVIDE ( [Q1 Annual Fires], Benchmark )
    MEASURE fact_fires[Q1 Reported Area Index] =
        VAR Benchmark = CALCULATE ( [Q1 Annual Reported Area], FILTER ( ALL ( 'Comparison Period' ), 'Comparison Period'[Period Order] = 1 ) )
        RETURN 100 * DIVIDE ( [Q1 Annual Reported Area], Benchmark )
    MEASURE fact_fires[Q1 Fires Change] =
        VAR IndexValue = [Q1 Fires Index]
        RETURN IF ( NOT ISBLANK ( IndexValue ), IndexValue / 100 - 1 )
    MEASURE fact_fires[Q1 Reported Area Change] =
        VAR IndexValue = [Q1 Reported Area Index]
        RETURN IF ( NOT ISBLANK ( IndexValue ), IndexValue / 100 - 1 )

    // Q2 restores only the selected district after clearing fact filters
    MEASURE fact_fires[Q2 District Fires] =
        VAR District = SELECTEDVALUE ( 'Q2 Districts'[District] )
        RETURN IF (
            NOT ISBLANK ( District ),
            CALCULATE (
                CALCULATE ( [Period Recorded Fires], TREATAS ( { District }, fact_fires[distrito] ) ),
                REMOVEFILTERS ( fact_fires )
            )
        )
    MEASURE fact_fires[Q2 District Reported Area] =
        VAR District = SELECTEDVALUE ( 'Q2 Districts'[District] )
        RETURN IF (
            NOT ISBLANK ( District ),
            CALCULATE (
                CALCULATE ( [Period Reported Area], TREATAS ( { District }, fact_fires[distrito] ) ),
                REMOVEFILTERS ( fact_fires )
            )
        )
    MEASURE fact_fires[Q2 District Estimated Area] =
        VAR District = SELECTEDVALUE ( 'Q2 Districts'[District] )
        RETURN IF (
            NOT ISBLANK ( District ),
            CALCULATE (
                CALCULATE ( [Period Estimated Area], TREATAS ( { District }, fact_fires[distrito] ) ),
                REMOVEFILTERS ( fact_fires )
            )
        )
    MEASURE fact_fires[Q2 Area Rank] =
        VAR CurrentArea = [Q2 District Reported Area]
        RETURN IF (
            NOT ISBLANK ( CurrentArea ),
            RANKX ( ALL ( 'Q2 Districts'[District] ), [Q2 District Reported Area], CurrentArea, DESC, SKIP )
        )
    MEASURE fact_fires[Q2 Estimated Area Rank] =
        VAR CurrentArea = [Q2 District Estimated Area]
        RETURN IF (
            NOT ISBLANK ( CurrentArea ),
            RANKX ( ALL ( 'Q2 Districts'[District] ), [Q2 District Estimated Area], CurrentArea, DESC, SKIP )
        )
    MEASURE fact_fires[Q2 Count Rank] =
        VAR CurrentCount = [Q2 District Fires]
        RETURN IF (
            NOT ISBLANK ( CurrentCount ),
            RANKX ( ALL ( 'Q2 Districts'[District] ), [Q2 District Fires], CurrentCount, DESC, SKIP )
        )

    // Q3 and Q4 share the FWI-and-area-complete seasonal cohort
    MEASURE fact_fires[Season Recorded Fires] =
        CALCULATE (
            [Recorded Fires],
            fact_fires[ano] >= 2016 && fact_fires[ano] <= 2025,
            fact_fires[mes] >= 6 && fact_fires[mes] <= 9,
            KEEPFILTERS ( NOT ISBLANK ( fact_fires[fwi] ) ),
            KEEPFILTERS ( NOT ISBLANK ( fact_fires[area_total] ) )
        )
    MEASURE fact_fires[Season Large Fires] =
        COALESCE ( CALCULATE ( [Season Recorded Fires], KEEPFILTERS ( fact_fires[area_total] >= 100 ) ), 0 )

    MEASURE fact_fires[Q3 Humidity Fires] =
        CALCULATE ( [Season Recorded Fires], KEEPFILTERS ( NOT ISBLANK ( fact_fires[humidade_relativa] ) ) )
    MEASURE fact_fires[Q3 Humidity Large Fires] =
        CALCULATE ( [Season Large Fires], KEEPFILTERS ( NOT ISBLANK ( fact_fires[humidade_relativa] ) ) )
    MEASURE fact_fires[Q3 Humidity Large Fire Share] = DIVIDE ( [Q3 Humidity Large Fires], [Q3 Humidity Fires] )
    MEASURE fact_fires[Q3 Slope Fires] =
        CALCULATE ( [Season Recorded Fires], KEEPFILTERS ( NOT ISBLANK ( fact_fires[declive_medio] ) ) )
    MEASURE fact_fires[Q3 Slope Large Fires] =
        CALCULATE ( [Season Large Fires], KEEPFILTERS ( NOT ISBLANK ( fact_fires[declive_medio] ) ) )
    MEASURE fact_fires[Q3 Slope Large Fire Share] = DIVIDE ( [Q3 Slope Large Fires], [Q3 Slope Fires] )

    MEASURE fact_fires[Q4 Cause Fires] =
        CALCULATE (
            [Season Recorded Fires],
            KEEPFILTERS ( fact_fires[grupo_causa] IN { "Queimadas para gestão de pasto para gado", "Incendiarismo - Imputáveis" } )
        )
    MEASURE fact_fires[Q4 Cause Large Fires] =
        CALCULATE (
            [Season Large Fires],
            KEEPFILTERS ( fact_fires[grupo_causa] IN { "Queimadas para gestão de pasto para gado", "Incendiarismo - Imputáveis" } )
        )
    MEASURE fact_fires[Q4 Cause Large Fire Share] = DIVIDE ( [Q4 Cause Large Fires], [Q4 Cause Fires] )
    MEASURE fact_fires[Q4 High FWI Large Fires] =
        CALCULATE (
            CALCULATE ( [Q4 Cause Large Fires], fact_fires[FWI Band Order] = 2 ),
            REMOVEFILTERS ( fact_fires[fwi], fact_fires[FWI Band], fact_fires[FWI Band Order] )
        )
    MEASURE fact_fires[Q4 Coverage Cohort] =
        CALCULATE ( [Season Recorded Fires], REMOVEFILTERS ( fact_fires[grupo_causa], fact_fires[Cause Status] ) )
    MEASURE fact_fires[Q4 Substantive Cause Fires] =
        CALCULATE (
            [Season Recorded Fires],
            REMOVEFILTERS ( fact_fires[grupo_causa] ),
            fact_fires[Cause Status] = "Substantive"
        )
    MEASURE fact_fires[Q4 Cause Coverage] =
        DIVIDE ( COALESCE ( [Q4 Substantive Cause Fires], 0 ), [Q4 Coverage Cohort] )

    // Executive measures have a fixed 2016–2025 national context
    MEASURE fact_fires[Recent Fires] =
        CALCULATE ( [Recorded Fires], FILTER ( ALL ( fact_fires ), fact_fires[ano] >= 2016 && fact_fires[ano] <= 2025 ) )
    MEASURE fact_fires[Recent Large Fires] =
        CALCULATE ( [Large Fires], FILTER ( ALL ( fact_fires ), fact_fires[ano] >= 2016 && fact_fires[ano] <= 2025 ) )
    MEASURE fact_fires[Recent Very Large Fires] =
        CALCULATE ( [Very Large Fires], FILTER ( ALL ( fact_fires ), fact_fires[ano] >= 2016 && fact_fires[ano] <= 2025 ) )
    MEASURE fact_fires[Recent Large Fire Share] = DIVIDE ( [Recent Large Fires], [Recent Fires] )
    MEASURE fact_fires[Recent Very Large Fire Share] = DIVIDE ( [Recent Very Large Fires], [Recent Fires] )
    MEASURE fact_fires[Recent Very Large Area Share] =
        CALCULATE ( [Very Large Area Share], FILTER ( ALL ( fact_fires ), fact_fires[ano] >= 2016 && fact_fires[ano] <= 2025 ) )
    MEASURE fact_fires[Recent Forest Type Area Share] =
        CALCULATE ( [Forest Type Area Share], FILTER ( ALL ( fact_fires ), fact_fires[ano] >= 2016 && fact_fires[ano] <= 2025 ) )

    // Fictional strategy assumption, pooled over 2027–2031
    MEASURE fact_fires[Fictional Large Fire Ambition] = 0.007
    MEASURE fact_fires[Ambition Relative Reduction] =
        VAR Baseline = [Recent Large Fire Share]
        RETURN IF ( Baseline > 0, 1 - DIVIDE ( [Fictional Large Fire Ambition], Baseline ) )

EVALUATE
    ROW (
        "Imported rows", [Recorded Fires],
        "Recent fires", [Recent Fires],
        "Recent large fires", [Recent Large Fires],
        "Recent very large fires", [Recent Very Large Fires],
        "Recent large fire share", [Recent Large Fire Share],
        "Recent very large fire share", [Recent Very Large Fire Share],
        "Recent very large area share", [Recent Very Large Area Share],
        "Recent forest type area share", [Recent Forest Type Area Share],
        "Fictional ambition", [Fictional Large Fire Ambition],
        "Relative reduction", [Ambition Relative Reduction]
    )
```

## Numerical reconciliation and Desktop checks

DuckDB recalculated the following results from the ten-field export. The
reference values come from the explanatory notebook. DAX was reviewed
against the source columns and fixed contexts. The actual Desktop model,
DAX engine and refresh are still pending. [Explanatory notebook](../_03_notebooks/_02_nb_explanatory.ipynb)

| Metric | Expected result | Actual result | Validation method | Status |
| --- | --- | --- | --- | --- |
| Source grain, types and coverage | 824,488 events, ten ordered fields with original types, 46 years, 18 districts | All matched, with zero multiset differences | PyArrow and DuckDB bidirectional `EXCEPT ALL` | Passed |
| Base area totals | 5,392,482.96 reported ha and 5,503,439.16 estimated ha | 5,392,482.96 and 5,503,439.16 ha | DuckDB source/export sums | Passed |
| Q1 annual frequency and reported area | 23,152.4 → 11,044.4 fires, 81,858.91 → 144,287.26 ha | Same. Changes −52.3% and +76.3% | DuckDB, fixed ten-year divisors | Passed |
| Q1 area sensitivity | 100,327.95 reported ha/year without 2017, +22.6% against 2006–2015 | Same. Estimated means are 84,956.18, 144,405.66 and 100,459.51 ha/year across the three scenarios | DuckDB, nine-year divisor after omission | Passed |
| Q2 ranks | Guarda 1/2/1, Coimbra 14/1/6, Castelo Branco 11/3/5, Porto 7/11/11 | Same. Porto has 24,501 recent events and is first by count. Estimated area gives Coimbra 13/1/6 and preserves the other displayed ranks | DuckDB window ranks across 18 districts per scenario | Passed |
| Q3 environmental comparisons | All 12 numerator/denominator pairs shown below | All 12 pairs matched. Each panel has 68,972 events and 766 large fires | DuckDB separate strata, June–September 2016–2025 | Passed |
| Q4 recorded causes | Pasture 24/1,238 and 54/612. Arson-related 71/7,672 and 225/6,127 | Same. 1.94%, 8.82%, 0.93% and 3.67%, respectively. The comparison holds without 2017 | DuckDB grouping and separate 2017 check | Passed |
| Cause coverage | Seasonal 21,657/42,714 and 16,181/26,258. Recent all-month coverage 57.4% of events and 84.9% of hectares | 50.7% and 61.6% seasonally. 63,409 of 110,444 records and 1,224,537.36 of 1,442,872.56 ha across all months | DuckDB across the full applicable cohorts | Passed |
| Recent headlines | 110,444 events, 986 at ≥100 ha, 182 at ≥1,000 ha. Shares 0.893% and 0.165%. Very large events account for 72.59% of area. Forest-type share 98.96% | Same. Area numerators are 1,047,419.33 and 1,427,907.43 ha, respectively | DuckDB 2016–2025 counts and area sums | Passed |
| Fictional ambition | Pooled share ≤0.70% for 2027–2031, 21.6% relative reduction | 21.5915% from the unrounded historical pooled share | Arithmetic using the DuckDB baseline | Passed |
| DAX and Desktop | Import refreshes and all measures return the matching results | No Desktop runtime in the Linux workspace | Pending Windows Desktop verification | Pending |

### Q3 cell-level reference

Entries show qualifying fires / applicable events. All are reported-area
counts. Estimated area adds one threshold crossing to the dry humidity cell
and the intermediate slope cell at FWI ≥30, leaving the endpoint slope
contrast unchanged.

| Separate stratum | FWI <30 | FWI ≥30 |
| --- | ---: | ---: |
| Humidity <40% | 68 / 5,021 | 424 / 12,414 |
| Humidity 40–<60% | 67 / 15,624 | 133 / 8,470 |
| Humidity ≥60% | 42 / 22,069 | 32 / 5,374 |
| Slope ≤10% | 28 / 16,800 | 165 / 13,085 |
| Slope >10–20% | 56 / 15,983 | 205 / 8,601 |
| Slope >20% | 93 / 9,931 | 219 / 4,572 |

### Desktop acceptance

Use DAX Query View or temporary validation tables. Verify the headline row
from the measure block, then run these grouped queries after saving the
measures to the model.

```dax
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

EVALUATE
SUMMARIZECOLUMNS (
    'Comparison Period'[Period Order], 'Q2 Districts'[District],
    TREATAS ( { "Guarda", "Coimbra", "Castelo Branco", "Porto" }, 'Q2 Districts'[District] ),
    "Reported rank", [Q2 Area Rank], "Estimated rank", [Q2 Estimated Area Rank],
    "Reported area", [Q2 District Reported Area], "Estimated area", [Q2 District Estimated Area],
    "Count rank", [Q2 Count Rank], "Fires", [Q2 District Fires]
)
ORDER BY 'Comparison Period'[Period Order], 'Q2 Districts'[District]

EVALUATE
SUMMARIZECOLUMNS (
    fact_fires[Humidity Band Order], fact_fires[Humidity Band], fact_fires[FWI Band],
    "Fires", [Q3 Humidity Fires], "Large fires", [Q3 Humidity Large Fires],
    "Share", [Q3 Humidity Large Fire Share]
)
ORDER BY fact_fires[Humidity Band Order], fact_fires[FWI Band]

EVALUATE
SUMMARIZECOLUMNS (
    fact_fires[Slope Band Order], fact_fires[Slope Band], fact_fires[FWI Band],
    "Fires", [Q3 Slope Fires], "Large fires", [Q3 Slope Large Fires],
    "Share", [Q3 Slope Large Fire Share]
)
ORDER BY fact_fires[Slope Band Order], fact_fires[FWI Band]

EVALUATE
SUMMARIZECOLUMNS (
    fact_fires[grupo_causa], fact_fires[FWI Band],
    TREATAS (
        { "Queimadas para gestão de pasto para gado", "Incendiarismo - Imputáveis" },
        fact_fires[grupo_causa]
    ),
    "Fires", [Q4 Cause Fires], "Large fires", [Q4 Cause Large Fires],
    "Share", [Q4 Cause Large Fire Share]
)

EVALUATE
SUMMARIZECOLUMNS (
    fact_fires[FWI Band],
    "Applicable fires", [Q4 Coverage Cohort], "Substantive fires", [Q4 Substantive Cause Fires],
    "Coverage", [Q4 Cause Coverage],
    "Coverage with two groups selected",
        CALCULATE (
            [Q4 Cause Coverage],
            fact_fires[grupo_causa] IN { "Queimadas para gestão de pasto para gado", "Incendiarismo - Imputáveis" }
        )
)
```

Q3 and Q4 qualifying counts return zero with a valid denominator. The rates
return blank when the applicable count is blank or zero. Check the six
populated rows per Q3 panel and four populated Q4 cause-by-FWI rows. If a
validation query lists an empty category with a zero count, use the cohort
count to identify the applicable rows. To confirm Q2 rank invariance, rerun
its query with the four-district `TREATAS` line removed. Check for 18 districts
per scenario and the same ranks for the four examples. Check Q4's separate
high-FWI count measure by cause, and use the recent all-month base measures
under `ano` 2016–2025 to verify the two cause coverage figures.

| Later visual | Native implementation and fixed context |
| --- | --- |
| Q1 | A two-period line visual uses Period Order 1 and 2 for the indexed slopegraph. A separate reference uses Period Order 3 for the 2017 sensitivity. Keep actual annual values visible. The 2001–2015 EDA comparator is a separate analysis |
| Q2 | A matrix with the three scenarios can show all exact rank values. Filter to the selected districts through `Q2 Districts[District]`. Use Period Order 2 for the volume comparison. Test a dot layout only if the labels remain clear |
| Q3 | Two aligned bar charts or matrices use FWI with one context variable per panel. Include a shared rate scale and case denominators. The comparisons are separate stratifications |
| Q4 | Compare the rate by group and FWI, then show high-FWI large-fire counts separately. Put coverage over the full seasonal cohort in view. Avoid cause interactions in the coverage display |
| Headline and ambition | Use recent national measures. Label the historical 2016–2025 pooled share and the fictional 2027–2031 planning constant visibly. The model contains observed events only |

Keep the period, subgroup and weather contexts fixed. Page-wide slicers or
cross-highlighting can change the cohorts. The executive page and its native
visual tests belong to Phase 4B and later review.

## Publication and remaining decisions

The ten-field extract omits record identifiers, coordinates, exact timestamps,
municipality and parish, fire stations, operational response, concurrent
fires, and unused environmental and linkage variables. Year, month, district,
exact area and weather, and cause can still be combined to link distinctive
events to public source records. At 11.71 MiB the file is below the regular
GitHub limit of 100 MiB (104,857,600 bytes). File size makes distribution
practical. The contents, disclosure risk and distribution route still require
approval, and remote Power Query compatibility remains untested.

Credit the Portuguese Rural Fire Database v3, released 8 November 2026 by
Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira, with core data
from ICNF/SGIF. Alongside the source link and CC BY 4.0 licence, record the
project's renaming, typing, blank normalisation, NUTS II spelling correction
and the analytical and ten-field report projections. No additional inputs
were joined. Keep the report Parquet ignored pending approval.
[PRFD v3 release](https://doi.org/10.5281/zenodo.24064308) ·
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ·
[GitHub file size limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

The remaining Phase 4A check is a Windows Desktop import with the saved PBIP,
followed by DAX reconciliation and a clean local refresh. Review paths and
cache exclusions before sharing any model sources. Public connectivity and
publication are separate user decisions.
