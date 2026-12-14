# Power BI guide and validation

The [TerraGuard Power BI project](../_06_reports/TerraGuard2030/TerraGuard2030.pbip) contains **01 - Baseline** and **02 - Refined**. Both use a shared 1920 × 1080 Fit to page grid and built-in Power BI visuals. The project uses enhanced PBIR and a TMDL semantic model at compatibility level 1606. Open the full project folder in Power BI Desktop and refresh with anonymous access if the local import cache is absent. See the [README connection instructions](../README.md#power-bi-data-connection).

The model has one imported event table, 70 measures and disconnected tables for the scorecard indicators, local summer shifts and grouped cause display. It keeps the explicit Geography and UTC Alert Calendar hierarchies. Follow the [BI field dictionary](BI_FIELD_DICTIONARY.md) for field meanings and the [TMDL measure definitions](../_06_reports/TerraGuard2030/TerraGuard2030.SemanticModel/definition/tables/_Measures.tmdl) for the calculation source.

## Report inventory

| Question | Baseline | Refined | Binding and scope |
| --- | --- | --- | --- |
| Q1 | Clustered bars | Three one-bar bullet rows with native target lines | `_StrategicIndicators[Indicator]`, `_19_StrategicActualChange`, `_20_StrategicTargetChange` and `_21_FavourableVariancePP`. Refined locks one indicator per row and shows the shared −50% to +30% axis once. The constant markers use the approved fictional ratios. Update those markers and labelled values together if the scenario changes. |
| Q2 | Grouped columns for both periods | Cycle-only horizontal bars and exact-share table | `size_band`, `_26_SizeBandEventShare` and `_27_SizeBandAreaShare`. Both refined visuals use the same locked 2021–2025 filter. |
| Q3 | District scatterplot, plain timing matrix and hazard columns | District scatterplot with Vila Real guide, timing heatmap and focused hazard columns | `district` with `_12_EventChange` and `_15_AreaChange`. The timing matrix uses `season_utc`, `utc_hour_band` and `_06_LargeEvents`. The hazard chart uses `hazard_band` and `_07_LargeEventShare`. Timing and hazard use the cycle, with daily FWI 30–<50 for the hazard chart. |
| Q4 | Cause-share bars for both periods, 27 groups each | Seven grouped cycle bars on a symmetric −30 to +30 pp scale | Baseline uses `cause_group` and `_38` / `_39`. Refined uses `_RefinedCauseGroups[Cause group]` and `_70_RefinedCauseGapPP`, with share tooltips `_68` and `_69`. |

The grouped cause display partitions the cycle into the five top populated source groups by unrounded reported area, the other populated groups, and missing classification. Indeterminate is one of the five named groups. Its native display measures reuse the original national share calculations, preserving the period and clearing the underlying cause group for the denominator. Review the grouping if the cycle dataset changes. Cross-chart selections are isolated on both analytical pages.

## Validation scope

The group executed the six core and analytical validation blocks in Power BI Desktop. They reconciled the imported rows, eligible core measures, 100 ha tolerance, strategic scorecard and 2017 sensitivity, both size distributions, district change and peak-year checks, all 54 cause cells, coverage, supporting measures and summer schedule cases. The exact equality check at 100 ha selected no rows in Desktop's floating-point representation. The tolerance selected 49 eligible events and zero large events. Small differences in rounded displays do not change the stored definitions.

The current report definition and grouped evidence have also been checked statically and against the local Parquet. The current native chart rendering awaits group approval in Desktop. The checks below apply to the queries and filter contexts shown.

## Filter and denominator rules

- The Q1 and Q3 change measures replace filters on calendar, timestamps, season and period. They preserve district, municipality and other non-temporal filters, including recorded intervention-minute bands. Q3 peak measures require a directly selected district or municipality within one effective district. National and ambiguous peaks are blank. Within the cycle, order observed year totals by reported hectares descending and year ascending. Omit the selected peak and divide by four calendar years.
- Q2 and Q4 are reusable measures. Use explicit 2016–2025 visual populations on the story pages. Q2 denominators clear only the three-band label and sort column. Q4 clears only `cause_group`, so missing groups and the published `Indeterminadas` group remain in the population. Other size, cause, geography or time filters carry through. Core M07 is a share of eligible events, while categories in Q2 share all recorded events. M08 uses eligible reported area.
- The model retains independent value-filter behaviour. Same-table grouping can still suppress combinations without rows. Report interactions and synchronised slicers should keep Explorer filters out of the story pages unless intentional. For a fixed national result, use the unfiltered national population and disable unrelated visual interactions. [Power BI value-filter behaviour](https://learn.microsoft.com/en-us/power-bi/transform-model/value-filter-behavior)
- Percentage measures return ratios. Favourable target variance is **100 × (target − observed)** in percentage points. Q4's gap is **100 × (area share − event share)** in percentage points.
- `_StrategicIndicators` is a disconnected three-row scorecard axis and stores the approved fictional target ratios. `_SummerSchedules` is a disconnected three-row schedule axis, with numeric start and end hours. Both are calculated tables with hidden configuration fields. No relationships or additional imported analytical tables are needed.
- Schedules use mainland local June–August dates and inclusive start, exclusive end hours. They replace conflicting alert-date, month, season and hour filters while retaining year, period and non-alert filters. The denominator includes the full local summer within that same population. Each option represents 1,104 scheduled hours per summer. This measures recorded alert-window alignment.

## Reusable model validation queries

In DAX Query View, run the relevant block against the imported model. The saved project tab contains the supporting-evidence and summer-schedule query from block 6.

### 1. Core metrics and the floating-point boundary

```dax
EVALUATE
ROW(
    "Imported rows", COUNTROWS(fact_fires),
    "Distinct SGIF IDs", DISTINCTCOUNTNOBLANK(fact_fires[sgif_event_id])
)

EVALUATE
UNION(
    ROW(
        "Scope", "2000–2025",
        "M01", [_01_RecordedEvents], "M02", [_02_RecordedReignitions],
        "M03", [_03_ReportedArea], "M04", [_04_MeanFireSize],
        "M05", [_05_MedianFireSize], "M06", [_06_LargeEvents],
        "M07", [_07_LargeEventShare], "M08", [_08_LargeEventAreaShare]
    ),
    SUMMARIZECOLUMNS(
        fact_fires[strategic_period],
        "M01", [_01_RecordedEvents], "M02", [_02_RecordedReignitions],
        "M03", [_03_ReportedArea], "M04", [_04_MeanFireSize],
        "M05", [_05_MedianFireSize], "M06", [_06_LargeEvents],
        "M07", [_07_LargeEventShare], "M08", [_08_LargeEventAreaShare]
    )
)
ORDER BY [Scope]

EVALUATE
VAR Boundary =
    FILTER(
        ALL(fact_fires[reported_area_ha]),
        NOT ISBLANK(fact_fires[reported_area_ha])
            && ABS(fact_fires[reported_area_ha] - 100) < 0.000001
    )
RETURN
    CALCULATETABLE(
        ROW(
            "Events", [_01_RecordedEvents],
            "Min ha", MIN(fact_fires[reported_area_ha]),
            "Max ha", MAX(fact_fires[reported_area_ha]),
            "Total ha", [_03_ReportedArea], "Mean ha", [_04_MeanFireSize],
            "Large events", [_06_LargeEvents], "Large event share", [_07_LargeEventShare],
            "Large area share", [_08_LargeEventAreaShare]
        ),
        Boundary
    )

EVALUATE
VAR ZeroArea = FILTER(ALL(fact_fires[reported_area_ha]), fact_fires[reported_area_ha] == 0)
RETURN
    ROW(
        "No usable cause yields blank M02",
            CALCULATE(
                [_01_RecordedEvents] = 276214 && ISBLANK([_02_RecordedReignitions]),
                TREATAS({ FALSE() }, fact_fires[has_usable_cause_code])
            ),
        "Zero area remains eligible",
            CALCULATE(
                [_01_RecordedEvents] = 16041 && [_04_MeanFireSize] == 0
                    && [_07_LargeEventShare] == 0 && ISBLANK([_08_LargeEventAreaShare]),
                ZeroArea
            ),
        "Empty selection has undefined denominators",
            CALCULATE(
                [_01_RecordedEvents] == 0 && ISBLANK([_02_RecordedReignitions])
                    && ISBLANK([_06_LargeEvents]) && ISBLANK([_07_LargeEventShare])
                    && ISBLANK([_08_LargeEventAreaShare]),
                TREATAS({ 1900 }, fact_fires[alert_year])
            )
    )
```

| Scope | M01 | M02 | M03 | M04 | M05 | M06 | M07 | M08 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2000–2025 | 528,809 | 33,034 | 3,637,031.97 | 6.877780 | 0.0500 | 3,648 | 0.689852% | 81.433707% |
| 2000–2015 | 418,365 | 26,072 | 2,194,159.41 | 5.244606 | 0.0500 | 2,671 | 0.638438% | 76.507870% |
| 2016–2020 | 69,834 | 4,985 | 861,559.73 | 12.337253 | 0.0542 | 625 | 0.894980% | 88.812533% |
| 2021–2025 | 40,610 | 1,977 | 581,312.82 | 14.314524 | 0.0600 | 352 | 0.866782% | 89.090119% |

Check exact counts and round double-precision results to the shown decimal places. M07 and M08 are stored as ratios. The boundary row matches the validated boundary results and the final booleans should all be true.

### 2. Q1 · Strategic performance

The first evaluation deliberately applies conflicting year and month filters. All three indicators should still use the full approved reference and cycle.

```dax
EVALUATE
SUMMARIZECOLUMNS(
    _StrategicIndicators[Indicator], _StrategicIndicators[IndicatorOrder],
    TREATAS({ 2025 }, fact_fires[alert_year]),
    TREATAS({ "Jan" }, fact_fires[alert_month_name_utc]),
    "Reference", SWITCH(
        SELECTEDVALUE(_StrategicIndicators[IndicatorOrder]),
        1, [_10_ReferenceEvents], 2, [_13_ReferenceArea], 3, [_16_ReferenceMeanLargeFireSize]
    ),
    "Cycle", SWITCH(
        SELECTEDVALUE(_StrategicIndicators[IndicatorOrder]),
        1, [_11_CycleEvents], 2, [_14_CycleArea], 3, [_17_CycleMeanLargeFireSize]
    ),
    "Actual change", [_19_StrategicActualChange],
    "Target change", [_20_StrategicTargetChange],
    "Favourable variance pp", [_21_FavourableVariancePP]
)
ORDER BY _StrategicIndicators[IndicatorOrder]

EVALUATE
ROW(
    "Reference annual ha", [_22_ReferenceAnnualArea],
    "Cycle annual ha", [_23_CycleAnnualArea],
    "Reference annual ha without 2017", [_24_ReferenceAnnualAreaExcluding2017],
    "Change vs shortened reference", [_25_AreaChangeVsReferenceExcluding2017]
)
```

| Indicator | Reference | Cycle | Actual | Fictional target | Favourable variance |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recorded events | 69,834 | 40,610 | −41.85% | −30% | +11.85 pp |
| Reported area, ha | 861,559.73 | 581,312.82 | −32.53% | −30% | +2.53 pp |
| Mean large-fire size, ha | 1,224.28 | 1,471.28 | +20.18% | 0% | −20.18 pp |

Reference annual area was **172,311.95 ha**. The cycle averaged **116,262.56 ha/year**, or **44.59%** more than the **80,409.68 ha/year** reference without 2017. Targets are retrospective academic assumptions. Observed outcomes are national.

### 3. Q2 · Impact concentration

```dax
EVALUATE
SUMMARIZECOLUMNS(
    fact_fires[strategic_period], fact_fires[size_band], fact_fires[size_band_sort],
    TREATAS({ "2016–2020", "2021–2025" }, fact_fires[strategic_period]),
    "Events", [_01_RecordedEvents], "Area ha", [_03_ReportedArea],
    "Event share", [_26_SizeBandEventShare], "Area share", [_27_SizeBandAreaShare]
)
ORDER BY fact_fires[strategic_period], fact_fires[size_band_sort]

EVALUATE
SUMMARIZECOLUMNS(
    fact_fires[strategic_period],
    TREATAS({ "2016–2020", "2021–2025" }, fact_fires[strategic_period]),
    "Large events", [_06_LargeEvents], "Large ha", [_28_LargeEventArea],
    "Large event share", [_07_LargeEventShare], "Large area share", [_08_LargeEventAreaShare],
    "Extreme events", [_29_ExtremeEvents], "Extreme ha", [_30_ExtremeArea],
    "Extreme area share", [_31_ExtremeAreaShare]
)
ORDER BY fact_fires[strategic_period]

EVALUATE
CALCULATETABLE(
    ROW(
        "Cycle extreme events", [_01_RecordedEvents],
        "Cycle extreme event share", [_26_SizeBandEventShare],
        "Cycle extreme area share", [_27_SizeBandAreaShare]
    ),
    TREATAS({ "2021–2025" }, fact_fires[strategic_period]),
    TREATAS({ ">1,000 ha" }, fact_fires[size_band]),
    TREATAS({ 3 }, fact_fires[size_band_sort])
)
```

| Period | Size band | Events | Area, ha | Event share | Area share |
| --- | --- | ---: | ---: | ---: | ---: |
| 2016–2020 | ≤100 ha | 69,209 | 96,386.71 | 99.1050% | 11.1875% |
| 2016–2020 | >100–1,000 ha | 523 | 156,805.67 | 0.7489% | 18.2002% |
| 2016–2020 | >1,000 ha | 102 | 608,367.35 | 0.1461% | 70.6123% |
| 2021–2025 | ≤100 ha | 40,258 | 63,420.54 | 99.1332% | 10.9099% |
| 2021–2025 | >100–1,000 ha | 272 | 78,840.31 | 0.6698% | 13.5625% |
| 2021–2025 | >1,000 ha | 80 | 439,051.98 | 0.1970% | 75.5277% |

In each period, both share columns sum to 100% before rounding. Large totals are 625 and 352, with area shares 88.8125% and 89.0901%. The last test should repeat the cycle extreme row rather than returning 100% for the isolated category.

### 4. Q3 · District monitoring priorities

The first part deliberately filters the alert year. The last part checks that a municipality remains selected when a conflicting month and year are replaced.

```dax
EVALUATE
SUMMARIZECOLUMNS(
    fact_fires[district],
    TREATAS({ 2024 }, fact_fires[alert_year]),
    "Reference events", [_10_ReferenceEvents], "Cycle events", [_11_CycleEvents],
    "Reference area", [_13_ReferenceArea], "Cycle area", [_14_CycleArea],
    "Event change", [_12_EventChange], "Area change", [_15_AreaChange],
    "Peak year", [_32_PeakCycleYear], "Peak ha", [_33_PeakCycleArea],
    "Reference annual ha", [_22_ReferenceAnnualArea],
    "Cycle annual ha without peak", [_34_CycleAnnualAreaExcludingPeak],
    "Change without peak", [_35_AreaChangeExcludingPeak],
    "Divergent", [_36_DivergentDistrict], "Persistent", [_37_PersistentAreaIncrease]
)
ORDER BY fact_fires[district]

EVALUATE
ROW(
    "National peak is blank", ISBLANK([_32_PeakCycleYear]),
    "National peak-adjusted area is blank", ISBLANK([_34_CycleAnnualAreaExcludingPeak])
)

EVALUATE
CALCULATETABLE(
    ROW(
        "Vila Real municipality reference events", [_10_ReferenceEvents],
        "Cycle events", [_11_CycleEvents], "Peak year", [_32_PeakCycleYear],
        "Annual area without peak", [_34_CycleAnnualAreaExcludingPeak]
    ),
    TREATAS({ "Vila Real" }, fact_fires[municipality]),
    TREATAS({ 2024 }, fact_fires[alert_year]),
    TREATAS({ "Jan" }, fact_fires[alert_month_name_utc])
)
```

There should be 18 districts, all with fewer events. The full district comparison matches [exploration §03.2](../_03_notebooks/_02_nb_exploration.ipynb). These are the six divergent districts:

| District | Peak cycle year | Cycle ha/year without peak | Change vs full reference annual area |
| --- | ---: | ---: | ---: |
| Beja | 2023 | 1,470.45 | −23.72% |
| Guarda | 2025 | 2,422.77 | −87.25% |
| Porto | 2024 | 3,032.43 | −44.20% |
| Vila Real | 2022 | 9,318.74 | +12.55% |
| Viseu | 2024 | 7,043.02 | −40.88% |
| Évora | 2025 | 529.95 | −35.49% |

Vila Real district is the only persistent case. It had 4,342 and 2,900 events, 41,398.18 and 63,113.13 ha, and 8,279.64 reference ha/year. Both national tests should be true. Vila Real municipality is a separate context with 483 and 287 events, a 2025 peak and 1,487.56 ha/year without the peak. These results identify historical monitoring priorities. Deployment requires separate operational data.

### 5. Q4 · Recorded cause and area shares

```dax
EVALUATE
SUMMARIZECOLUMNS(
    fact_fires[strategic_period], fact_fires[cause_group],
    TREATAS({ "2016–2020", "2021–2025" }, fact_fires[strategic_period]),
    "Events", [_01_RecordedEvents], "Area ha", [_03_ReportedArea],
    "Event share", [_38_CauseEventShare], "Area share", [_39_CauseAreaShare],
    "Area minus event share pp", [_40_CauseAreaEventGapPP],
    "Large events", [_06_LargeEvents], "Large event contribution", [_43_CauseLargeEventShare]
)
ORDER BY fact_fires[strategic_period], fact_fires[cause_group]

EVALUATE
SUMMARIZECOLUMNS(
    fact_fires[strategic_period],
    TREATAS({ "2016–2020", "2021–2025" }, fact_fires[strategic_period]),
    "Usable cause code coverage", [_41_CauseCodeCoverage],
    "Populated cause group coverage", [_42_CauseGroupCoverage]
)
ORDER BY fact_fires[strategic_period]

EVALUATE
CALCULATETABLE(
    ROW(
        "Imputable deliberate events", [_01_RecordedEvents],
        "Event share", [_38_CauseEventShare],
        "Area share", [_39_CauseAreaShare],
        "Large-event contribution", [_43_CauseLargeEventShare]
    ),
    TREATAS({ "2021–2025" }, fact_fires[strategic_period]),
    TREATAS({ "Incendiarismo - Imputáveis" }, fact_fires[cause_group])
)
```

Compare all 54 period-by-group rows with [exploration §03.3](../_03_notebooks/_02_nb_exploration.ipynb). Each period’s event, area and large-event contributions should sum to 100% before rounding. Both coverage measures are **84.44%** in the reference and **97.64%** in the cycle. Missing groups number 10,866 and 957. `Indeterminadas` is a separate, populated group.

In the cycle the source group `Incendiarismo - Imputáveis` accounts for **7,547 events**, **233,663.14 ha**, **18.58% of events**, **40.20% of hectares**, a **+21.61 pp** gap, and **134 of 352 large events (38.07%)**. Its isolated row should keep the same shares. Recorded causes are retrospectively classified. Preventability needs separate evidence.

### 6. Supporting evidence and summer schedules

```dax
EVALUATE
SUMMARIZECOLUMNS(
    fact_fires[strategic_period],
    TREATAS({ "2016–2020", "2021–2025" }, fact_fires[strategic_period]),
    "FWI coverage", [_44_FWIObservationCoverage], "FWI and NDVI coverage", [_45_FWINdviCoverage],
    "FWI 30 or higher area share",
        CALCULATE([_46_AreaShareByFWIBand], TREATAS({ "30–<50", "≥50" }, fact_fires[fwi_band])),
    "Eligible intervention events", [_47_EligibleInterventionEvents],
    "Intervention coverage", [_48_InterventionCoverage],
    "Median intervention minutes", [_49_MedianInterventionMinutes],
    "Reignitions", [_02_RecordedReignitions], "Share of all events", [_50_ReignitionShareOfEvents],
    "Exact parent matches", [_51_ExactParentMatches], "Valid links", [_52_ValidParentLinks],
    "Eligible timed alerts", [_53_TimedReignitionAlerts], "Median post-end hours", [_54_MedianPostEndHours],
    "Within 24h", [_55_TimedAlertsWithin24h], "Within 48h", [_56_TimedAlertsWithin48h],
    "Within 72h", [_57_TimedAlertsWithin72h], "Share within 24h", [_58_TimedAlertShareWithin24h],
    "Share within 48h", [_59_TimedAlertShareWithin48h], "Share within 72h", [_60_TimedAlertShareWithin72h],
    "Fixed earliest alerts", [_61_EarliestTimedAlerts], "Earliest within 48h", [_62_EarliestTimedAlertsWithin48h],
    "Earliest share within 48h", [_63_EarliestTimedAlertShareWithin48h]
)
ORDER BY fact_fires[strategic_period]

EVALUATE
SUMMARIZECOLUMNS(
    fact_fires[strategic_period], _SummerSchedules[Schedule], _SummerSchedules[StartHour],
    TREATAS({ "2016–2020", "2021–2025" }, fact_fires[strategic_period]),
    TREATAS({ 0 }, fact_fires[alert_hour_local]),
    "Alerts in shift", [_64_SummerAlertsInSchedule],
    "Large alerts in shift", [_65_LargeSummerAlertsInSchedule],
    "Large alert alignment share", [_66_LargeSummerAlertShareInSchedule],
    "Area alignment share", [_67_SummerAreaShareInSchedule]
)
ORDER BY fact_fires[strategic_period], _SummerSchedules[StartHour]

EVALUATE
ROW(
    "No schedule leaves alert count blank", ISBLANK([_64_SummerAlertsInSchedule]),
    "No schedule leaves large-alert share blank", ISBLANK([_66_LargeSummerAlertShareInSchedule]),
    "No schedule leaves area share blank", ISBLANK([_67_SummerAreaShareInSchedule])
)
```

| Supporting benchmark | Reference | Cycle |
| --- | ---: | ---: |
| Daily FWI observations / all events | 69,834 / 69,834 | 40,609 / 40,610 |
| FWI and NDVI observations / all events | 69,653 / 69,834 | 36,981 / 40,610 |
| Area share at FWI ≥30 | 87.19% | 81.04% |
| Positive uncapped intervention events | 69,498 | 40,244 |
| Median positive uncapped intervention minutes | 12 | 14 |
| Code-711 recorded events | 4,985 | 1,977 |
| Exact matches / valid links / eligible timed alerts | 4,446 / 4,236 / 4,170 | 1,498 / 1,441 / 1,424 |
| Median hours from reported parent end | 50.90 | 47.79 |
| Timed alerts within 24 / 48 / 72 h | 1,401 / 2,034 / 2,438 | 476 / 715 / 861 |
| Fixed earliest alerts within 48 h | 1,629 / 2,421 | 583 / 870 |

Intervention summaries use recorded minutes 1–119. Zero, the exact 120-minute ceiling, missing and out-of-range values are retained in the original field and bands. The interval observations establish no causal effect of response time. Reignition shares use all recorded events. Timing shares use eligible linked alerts, or the upstream earliest flag in the fixed child-period cohort. The cohort does not support a parent recurrence probability.

The alert-hour filter deliberately conflicts with all three local shifts and should be replaced. All three no-selection booleans should be true.

| Period | Schedule | All alerts in shift | Large alerts in shift / summer large alerts | Area share |
| --- | --- | ---: | ---: | ---: |
| 2016–2020 | 08:00–20:00 | 20,379 | 268 / 362 | 77.36% |
| 2016–2020 | 10:00–22:00 | 22,403 | 280 / 362 | 84.60% |
| 2016–2020 | 12:00–24:00 | 23,702 | 291 / 362 | 85.32% |
| 2021–2025 | 08:00–20:00 | 13,991 | 172 / 204 | 64.67% |
| 2021–2025 | 10:00–22:00 | 15,342 | 175 / 204 | 63.91% |
| 2021–2025 | 12:00–24:00 | 16,292 | 172 / 204 | 62.04% |

The schedule counts reconcile against the BI Parquet. The reference-selected 12:00–24:00 option tied 08:00–20:00 in the cycle for large-alert alignment. These results describe recorded alerts associated with a schedule. Detection effectiveness requires operational evidence.

### 7. Grouped cause display

The seven displayed rows should sum to 1.0 for each share measure before rounding. Use this query when reviewing the grouped cycle chart.

```dax
EVALUATE
SUMMARIZECOLUMNS(
    _RefinedCauseGroups[Cause group],
    TREATAS({ "2021–2025" }, fact_fires[strategic_period]),
    "Event share", [_68_RefinedCauseEventShare],
    "Area share", [_69_RefinedCauseAreaShare],
    "Gap pp", [_70_RefinedCauseGapPP]
)
ORDER BY [Gap pp] DESC

EVALUATE
CALCULATETABLE(
    ROW(
        "All events", [_01_RecordedEvents],
        "All area ha", [_03_ReportedArea],
        "Event shares sum", SUMX(VALUES(_RefinedCauseGroups[Cause group]), [_68_RefinedCauseEventShare]),
        "Area shares sum", SUMX(VALUES(_RefinedCauseGroups[Cause group]), [_69_RefinedCauseAreaShare])
    ),
    TREATAS({ "2021–2025" }, fact_fires[strategic_period])
)
```

## Report benchmarks for Desktop review

**Large-fire alert matrix.** Large-fire alert counts from the published fact table sum to 352.

| Season | 00–05 UTC | 06–11 UTC | 12–17 UTC | 18–23 UTC |
| --- | ---: | ---: | ---: | ---: |
| Winter | 3 | 7 | 10 | 8 |
| Spring | 1 | 4 | 14 | 5 |
| Summer | 13 | 20 | 144 | 27 |
| Autumn | 14 | 15 | 45 | 22 |

Summer at 12–17 UTC accounted for 144/352 (40.9%). The hour is the recorded alert hour. Ignition time is unavailable.

**Structural hazard bands.** All display bands are inside daily FWI 30–<50, in 2021–2025. The denominator is eligible recorded events in the band.

| Structural hazard | Recorded events | Above 100 ha | Large-fire share |
| --- | ---: | ---: | ---: |
| 0–<1 | 1,167 | 2 | 0.17% |
| 1–<2 | 3,233 | 18 | 0.56% |
| 2–<3 | 2,375 | 30 | 1.26% |
| 3–<4 | 1,624 | 37 | 2.28% |
| 4–5 | 890 | 56 | 6.29% |

Daily FWI ≥30 was associated with 81.04% of cycle reported area. These comparisons describe severity among recorded events. Exposure data and an appropriate design would be necessary to estimate ignition probabilities or causal effects.

**Grouped cycle causes.** Rank the five individual populated categories by unrounded reported hectares. Event share, area share and their gap use the complete national denominators. Display labels map to the original source categories below.

| Display label | Source cause group | Events | Reported ha | Event share | Area share | Gap (pp) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Imputable deliberate fires | Incendiarismo - Imputáveis | 7,547 | 233,663.14 | 18.5841% | 40.1958% | +21.6117 |
| Natural causes | Naturais | 438 | 86,349.16 | 1.0786% | 14.8542% | +13.7756 |
| Indeterminate | Indeterminadas | 13,145 | 52,236.63 | 32.3689% | 8.9860% | −23.3829 |
| Smoking | Uso do fogo - Fumar | 1,165 | 48,466.18 | 2.8688% | 8.3374% | +5.4686 |
| Pasture-management burning | Queimadas para gestão de pasto para gado | 2,812 | 37,489.56 | 6.9244% | 6.4491% | −0.4753 |
| Other populated causes | Remaining 21 populated groups | 14,546 | 107,044.17 | 35.8188% | 18.4142% | −17.4046 |
| Missing classification | NULL | 957 | 16,064.00 | 2.3566% | 2.7634% | +0.4068 |

Before rounding, the seven rows reconcile to exactly 40,610 events and 581,312.823515709767420917800 ha. Displayed hectares and percentages round independently. Recorded causes and area burden support a preventive-surveillance feasibility study. Separate evidence is required for preventability, service effectiveness and commercial ranking.

## Visual review in Power BI Desktop

1. Confirm both pages use 1920 × 1080 Fit to page with matching quadrant boundaries, heading hierarchy and readable source and notes.
2. In Refined Q1, check the three bars and target markers at −30%, −30% and 0%, the shared scale, the green severity bar and the 2017 note. In Q2, check both Baseline period panels and the three Refined bars and exact-share rows.
3. In Q3, check all 18 points and the Vila Real guide. Confirm 16 timing cells are visible, with 144 the darkest heatmap cell, and all five hazard bands fit with their labels and daily FWI context.
4. In Q4, check both complete scrollable Baseline cause panels and the seven Refined signed gaps, symmetric scale and native share tooltips.
5. Check that selecting a chart mark leaves the other charts' populations intact. Save and close Desktop before any external report-definition edits.
