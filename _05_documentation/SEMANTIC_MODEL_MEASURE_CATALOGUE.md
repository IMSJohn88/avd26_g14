# TerraGuard 2030 · Semantic model measure catalogue

## Investment priorities

Open the [saved DAX checks](<../_03_report/_05_page/_01_powerbi/TerraGuard2030/TerraGuard2030.SemanticModel/DAXQueries/Query 1.dax>) after [local refresh](../README.md#power-bi-data-connection). Run each EVALUATE block separately. The table below lists expected results for the approved release. The executive page uses five display folders and the existing strategic indicator axis. Only the two-period slopegraph groups by period. The current cycle starts with UTC alerts in 2021.

| Question | Measures and population | Expected values |
| --- | --- | --- |
| Q1 | Strategic Indicator Observed Change % against Fictional Investor Target % by indicator. Comparison uses the entire earlier period as denominator. | 69,834 → 40,610 events, 861,559.73 → 581,312.82 ha and 12.3373 → 14.3145 ha per fire. Changes −41.85%, −32.53% and +16.03% against −30%, −30% and 0%. |
| Q2 | Large contribution and Smaller contribution divide category hectares by every recorded event in each five-year window. Large share of increase uses unrounded changes. Mean comparison labels the overall mean. | >100 ha contributes 10.9570 → 12.7528 ha per fire. ≤100 ha contributes 1.3802 → 1.5617. Large fires supply 90.82% of the increase. |
| Q3 | Deliberate events and Deliberate median use the exact named cause group in Chapter 4. Deliberate share and Classification count retain missing and indeterminate causes in Large events. | 134 of 352, 38.07% and 395.60 ha. |
| Q4 | Summer afternoon events, Summer afternoon share and Shift count use local alert months 7–9 and local hours 13–18 inclusive. | 176 of 352, 50%. |
| Q5 | Large and Smaller eligible, affected and rate measures use the fixed seven-day parent fields. Rate comparison and Parent comparison describe incidence. Affected count and Window comparison use By 48 hours and By 72 hours on first links. | 37/330 and 714/37,297, or 11.21% and 1.91%. Of 37 affected large parents, 24 by 48 h and 30 by 72 h. |

The following sections preserve the presentation-era dependency record. Page names, navigation and usage decisions there refer to that version. The current report has one page. Previous helper tables remain hidden for compatibility with the earlier calculations.

## Presentation model history

## Display folders

| Display folder | Measures |
| --- | ---: |
| 00 - Base Measures | 14 |
| 01 - Strategic Performance › Changes and Targets | 5 |
| 01 - Strategic Performance › Reference and Cycle | 10 |
| 02 - Large-Fire Contribution › Mean Size Decomposition | 5 |
| 02 - Large-Fire Contribution › Size Categories | 6 |
| 03 - Recorded Causes › Coverage | 1 |
| 03 - Recorded Causes › Shares and Severity | 5 |
| 04 - Operational Optimisation › Environmental Conditions | 6 |
| 04 - Operational Optimisation › Geography | 6 |
| 04 - Operational Optimisation › Intervention Coverage | 3 |
| 04 - Operational Optimisation › Temporal Patterns | 5 |
| 05 - Post-Fire Monitoring › Affected Parent Timing | 3 |
| 05 - Post-Fire Monitoring › Child Link Timing | 11 |
| 05 - Post-Fire Monitoring › Parent Cohorts and Rates | 6 |
| 05 - Post-Fire Monitoring › Recorded Reignition Alerts | 4 |
| 90 - Visual Formatting › Colours | 3 |
| 90 - Visual Formatting › Labels | 4 |
| 90 - Visual Formatting › Series | 2 |
| 99 - Technical Helpers | 3 |

## Measures

Key dependencies list the direct measures where present, or representative underlying fields for independent measures. TMDL holds the complete expressions and the detailed inventory records direct and transitive dependencies.

| Measure | Display folder | Purpose | Key dependencies |
| --- | --- | --- | --- |
| Large Fire Count | 00 - Base Measures | Distinct events strictly above 100 reported hectares. Blank if no reported area is eligible. | `Recorded Fire Count`, `Recorded Fires with Eligible Reported Area` |
| Large Fire Count in Area-Eligible Cells | 00 - Base Measures | Q4 count for populated cells. No eligible recorded fires leaves a blank. | `Large Fire Count`, `Recorded Fires with Eligible Reported Area` |
| Large Fire Rate Among Area-Eligible Records % | 00 - Base Measures | Large events divided by events with eligible reported area. Blank if the denominator is empty. | `Large Fire Count`, `Recorded Fires with Eligible Reported Area` |
| Large Fire Share of Reported Burned Area % | 00 - Base Measures | Reported area from large events divided by total eligible reported area. Blank if the denominator is zero or blank. | `Reported Burned Area` |
| Mean Fire Size | 00 - Base Measures | Mean reported hectares per eligible event. Includes reported zeros. | `fact_fires[reported_area_ha]` |
| Mean Large Fire Size | 00 - Base Measures | Mean reported hectares for events marked large upstream, strictly above 100 ha. | `Mean Fire Size` |
| Median Fire Size | 00 - Base Measures | Median reported hectares per eligible event. Includes reported zeros. | `fact_fires[reported_area_ha]` |
| Median Large Fire Size | 00 - Base Measures | Median reported hectares for events marked large upstream, strictly above 100 ha. | `Median Fire Size` |
| Recorded Fire Count | 00 - Base Measures | Distinct nonblank SGIF event count, including recorded reignitions. | `fact_fires[sgif_event_id]` |
| Recorded Fires with Eligible Reported Area | 00 - Base Measures | Distinct recorded events with nonblank, nonnegative reported area. | `Recorded Fire Count` |
| Reported Burned Area | 00 - Base Measures | Sum of nonblank, nonnegative reported event area in hectares. Includes reported zeros. | `fact_fires[reported_area_ha]` |
| Reported Burned Area of Large Fires | 00 - Base Measures | Summed reported hectares for events classified strictly above 100 ha upstream. | `Reported Burned Area` |
| Share of National Large Fire Burned Area % | 00 - Base Measures | Share of national large-fire hectares in the current strategic period(s). | `Reported Burned Area of Large Fires` |
| Share of National Large Fires % | 00 - Base Measures | Share of national large fires in the current strategic period(s). | `Large Fire Count` |
| Favourable Target Variance pp | 01 - Strategic Performance › Changes and Targets | Fictional target minus observed change in percentage points. Positive is favourable. | `Strategic Indicator Observed Change %`, `Fictional Investor Target %` |
| Fictional Investor Target % | 01 - Strategic Performance › Changes and Targets | Retrospective fictional investor target for the selected indicator. Observed outcomes are national. | `_StrategicIndicators[TargetRatio]` |
| Recorded Fire Count Change % | 01 - Strategic Performance › Changes and Targets | Cycle minus reference recorded events, divided by reference recorded events. | `Recorded Fire Count - Reference Period`, `Recorded Fire Count - Strategic Cycle` |
| Reported Burned Area Change % | 01 - Strategic Performance › Changes and Targets | Cycle minus reference reported hectares, divided by reference reported hectares. | `Reported Burned Area - Reference Period`, `Reported Burned Area - Strategic Cycle` |
| Strategic Indicator Observed Change % | 01 - Strategic Performance › Changes and Targets | Observed relative change for the selected indicator. Blank for multiple or no indicators. | `Recorded Fire Count Change %`, `Reported Burned Area Change %`, `Mean Fire Size - Reference Period`, `Mean Fire Size - Strategic Cycle` |
| Annual Reported Burned Area - Reference Period | 01 - Strategic Performance › Reference and Cycle | Full 2016–2020 reported area divided by five calendar years, in ha/year. | `Reported Burned Area - Reference Period` |
| Mean Fire Size - Reference Period | 01 - Strategic Performance › Reference and Cycle | Mean eligible reported fire size in the full reference. | `Mean Fire Size` |
| Mean Fire Size - Strategic Cycle | 01 - Strategic Performance › Reference and Cycle | Mean eligible reported fire size in the full cycle. | `Mean Fire Size` |
| Mean Large Fire Size - Reference Period | 01 - Strategic Performance › Reference and Cycle | Mean reported hectares among upstream large events in 2016–2020. | `Mean Large Fire Size` |
| Recorded Fire Count - Reference Period | 01 - Strategic Performance › Reference and Cycle | Recorded events in the full 2016–2020 reference. Retains the selected non-temporal population. | `Recorded Fire Count` |
| Recorded Fire Count - Strategic Cycle | 01 - Strategic Performance › Reference and Cycle | Recorded events in the 2021–2025 cycle. Retains the selected non-temporal population. | `Recorded Fire Count` |
| Reported Burned Area - Reference Period | 01 - Strategic Performance › Reference and Cycle | Summed reported hectares in the full 2016–2020 reference. | `Reported Burned Area` |
| Reported Burned Area - Strategic Cycle | 01 - Strategic Performance › Reference and Cycle | Summed reported hectares in the 2021–2025 cycle. | `Reported Burned Area` |
| Strategic Indicator Value - Reference Period | 01 - Strategic Performance › Reference and Cycle | Reference value for the selected scorecard indicator. | `Recorded Fire Count - Reference Period`, `Reported Burned Area - Reference Period`, `Mean Fire Size - Reference Period` |
| Strategic Indicator Value - Strategic Cycle | 01 - Strategic Performance › Reference and Cycle | Cycle value for the selected scorecard indicator. | `Recorded Fire Count - Strategic Cycle`, `Reported Burned Area - Strategic Cycle`, `Mean Fire Size - Strategic Cycle` |
| Change in Size Category Mean Contribution | 02 - Large-Fire Contribution › Mean Size Decomposition | Cycle contribution minus reference contribution, before rounding. | `Size Contribution - Reference Period`, `Size Contribution - Strategic Cycle` |
| Size Category Contribution to National Mean Size | 02 - Large-Fire Contribution › Mean Size Decomposition | Category area per recorded event, clearing the principal size label and sort only. | `Recorded Fire Count`, `Reported Burned Area` |
| Size Contribution - Reference Period | 02 - Large-Fire Contribution › Mean Size Decomposition | 2016–2020 size contribution in reported hectares per nationally recorded fire. | `Size Category Contribution to National Mean Size` |
| Size Contribution - Strategic Cycle | 02 - Large-Fire Contribution › Mean Size Decomposition | 2021–2025 size contribution in reported hectares per nationally recorded fire. | `Size Category Contribution to National Mean Size` |
| Size Contribution Share of Mean Size Increase % | 02 - Large-Fire Contribution › Mean Size Decomposition | Share of the national increase in contribution, with size and waterfall-step filters cleared. | `Change in Size Category Mean Contribution` |
| Extreme Fire Count | 02 - Large-Fire Contribution › Size Categories | Distinct events classified strictly above 1,000 ha upstream. | `Recorded Fire Count` |
| Principal Size Category Share of Burned Area % | 02 - Large-Fire Contribution › Size Categories | Reported area of the principal size category divided by total reported area in the context. | `Reported Burned Area` |
| Principal Size Category Share of Fires % | 02 - Large-Fire Contribution › Size Categories | Recorded events of the principal size category divided by all recorded events in the context. | `Recorded Fire Count` |
| Reported Burned Area of Extreme Fires | 02 - Large-Fire Contribution › Size Categories | Summed reported hectares for events classified strictly above 1,000 ha upstream. | `Reported Burned Area` |
| Size Band Share of Recorded Fires % | 02 - Large-Fire Contribution › Size Categories | Share of all recorded events. Clears only the size-band label and sort key for the denominator. | `Recorded Fire Count` |
| Size Band Share of Reported Burned Area % | 02 - Large-Fire Contribution › Size Categories | Share of reported hectares. Clears only the size-band label and sort key for the denominator. | `Reported Burned Area` |
| Usable Cause Code Coverage % | 03 - Recorded Causes › Coverage | Share of selected recorded events with a usable cause code under the shared definition. | `Recorded Fire Count` |
| Cause Area Minus Fire Count Share pp | 03 - Recorded Causes › Shares and Severity | Cause-group area share minus event share in percentage points. | `Recorded Cause Share of Fires %`, `Recorded Cause Share of Burned Area %` |
| National Median Large Fire Size Across Causes | 03 - Recorded Causes › Shares and Severity | National median of individually eligible large fires, including missing cause classifications. | `Median Large Fire Size` |
| Recorded Cause Share of Burned Area % | 03 - Recorded Causes › Shares and Severity | Cause-group share of reported hectares, including missing and indeterminate groups in the denominator. | `Reported Burned Area` |
| Recorded Cause Share of Fires % | 03 - Recorded Causes › Shares and Severity | Cause-group share of all recorded events, including missing and indeterminate groups in the denominator. | `Recorded Fire Count` |
| Recorded Cause Share of Large Fires % | 03 - Recorded Causes › Shares and Severity | Cause-group share of all large events, including missing and indeterminate groups in the denominator. | `Large Fire Count` |
| Daily FWI and NDVI Coverage % | 04 - Operational Optimisation › Environmental Conditions | Share of selected events with both daily FWI and NDVI observations. | `Recorded Fire Count` |
| Daily FWI Band Share of Burned Area % | 04 - Operational Optimisation › Environmental Conditions | Reported-area share by daily FWI band. Clears the band and its sort key for the denominator. | `Reported Burned Area` |
| Daily FWI Observation Coverage % | 04 - Operational Optimisation › Environmental Conditions | Share of selected events with a daily FWI observation. | `Recorded Fire Count` |
| Environmental Large Fire Rate % | 04 - Operational Optimisation › Environmental Conditions | Q4 within-cell observed rate. Populated cells with no large fires are zero; an empty denominator is blank. | `Large Fire Rate Among Area-Eligible Records %`, `Recorded Fires with Eligible Reported Area` |
| Environmental Large Fire Share % | 04 - Operational Optimisation › Environmental Conditions | Large-fire concentration across eligible environmental combinations in the current analytical scope. | `Environmentally Eligible Large Fire Count` |
| Environmentally Eligible Large Fire Count | 04 - Operational Optimisation › Environmental Conditions | Eligible large fires in the current FWI and structural hazard scope. | `Large Fire Count in Area-Eligible Cells` |
| Annual Burned Area - Cycle Excluding Peak Year | 04 - Operational Optimisation › Geography | Selected geography's cycle area excluding its peak year, divided by four calendar years. | `Reported Burned Area - Strategic Cycle`, `Burned Area in Peak Strategic Cycle Year` |
| Annual Burned Area Change Excluding Cycle Peak % | 04 - Operational Optimisation › Geography | Four-year cycle annual area after removing the peak, relative to the complete reference annual area. | `Annual Reported Burned Area - Reference Period`, `Annual Burned Area - Cycle Excluding Peak Year` |
| Burned Area in Peak Strategic Cycle Year | 04 - Operational Optimisation › Geography | Reported area in the selected geography's peak cycle year. Blank at national totals or for ambiguous geographies. | `Reported Burned Area`, `Peak Burned Area Year - Strategic Cycle` |
| Fewer Fires and More Burned Area Flag | 04 - Operational Optimisation › Geography | One when a single geography recorded fewer events and more area. Blank without an eligible geography or comparison. | `Recorded Fire Count Change %`, `Reported Burned Area Change %` |
| Peak Burned Area Year - Strategic Cycle | 04 - Operational Optimisation › Geography | Peak eligible 2021–2025 area year for one district or municipality within one district. An exact tie selects the earliest year. | `Reported Burned Area` |
| Persistent Burned Area Increase Flag | 04 - Operational Optimisation › Geography | One when a divergent geography still exceeds reference annual area after removing its peak cycle year. | `Annual Burned Area Change Excluding Cycle Peak %`, `Fewer Fires and More Burned Area Flag` |
| Eligible Intervention Time Coverage % | 04 - Operational Optimisation › Intervention Coverage | Positive uncapped first-intervention observations divided by all selected events. Zero and 120-minute records are separate bands. | `Recorded Fire Count`, `Recorded Fires with Eligible Intervention Time` |
| Median Eligible Intervention Time | 04 - Operational Optimisation › Intervention Coverage | Median recorded first-intervention time in minutes among positive uncapped observations. | `fact_fires[intervention_minutes]` |
| Recorded Fires with Eligible Intervention Time | 04 - Operational Optimisation › Intervention Coverage | Distinct events with positive uncapped recorded intervention time, from 1 through 119 minutes. | `Recorded Fire Count` |
| Large Summer Alert Count Within Selected Shift | 04 - Operational Optimisation › Temporal Patterns | June–August local alerts classified large upstream and aligned with one selected shift. | `Large Fire Count` |
| Large Summer Alert Share Within Selected Shift % | 04 - Operational Optimisation › Temporal Patterns | In-shift large summer alerts divided by all local-summer large alerts in the selected year or period. | `Large Fire Count`, `Large Summer Alert Count Within Selected Shift` |
| National Large Fire Share in Top Three Alert Categories % | 04 - Operational Optimisation › Temporal Patterns | Share of national large fires in the three categories selected by the visual. | `Large Fire Count` |
| Summer Alert Count Within Selected Shift | 04 - Operational Optimisation › Temporal Patterns | June–August local alerts within one selected illustrative shift, including its start and excluding its end. | `Recorded Fire Count` |
| Summer Burned Area Share Within Selected Shift % | 04 - Operational Optimisation › Temporal Patterns | Reported area associated with in-shift summer alerts divided by all local-summer reported area. | `Reported Burned Area` |
| Cumulative Reignition Timing Share % | 05 - Post-Fire Monitoring › Affected Parent Timing | Cumulative affected parents divided by parents affected within seven days. | `Large Parents Affected by Checkpoint` |
| Large Parents Affected by Checkpoint | 05 - Post-Fire Monitoring › Affected Parent Timing | Eligible large parents with a first linked alert by the displayed checkpoint. | `_LargeParentReignitionCurve[Affected parents]` |
| Large Parents Affected Within Seven Days | 05 - Post-Fire Monitoring › Affected Parent Timing | Affected large parents in the selected parent period, independent of the displayed checkpoint. | `_LargeParentReignitionCurve[Affected within seven days]`, `_LargeParentReignitionCurve[Elapsed hours]`, `_LargeParentReignitionCurve[Monitoring window]` |
| First Timing-Eligible Alert Count by Child Period | 05 - Post-Fire Monitoring › Child Link Timing | Selected alerts carrying the upstream first-timed-alert flag for each parent and child period. Filtering does not rerank alerts. | `Timing-Eligible Reignition Alert Count` |
| First Timing-Eligible Alert Share Within 48 Hours by Child Period % | 05 - Post-Fire Monitoring › Child Link Timing | Share of eligible earliest timed alerts within 48 hours. Uses the fixed child-period flag. | `First Timing-Eligible Alert Count by Child Period`, `First Timing-Eligible Alerts Within 48 Hours by Child Period` |
| First Timing-Eligible Alerts Within 48 Hours by Child Period | 05 - Post-Fire Monitoring › Child Link Timing | Fixed child-period earliest timed alerts within 48 hours after reported parent end. | `First Timing-Eligible Alert Count by Child Period` |
| Median Hours from Parent End to Linked Alert | 05 - Post-Fire Monitoring › Child Link Timing | Median hours from reported parent end to child alert among timing-eligible links. | `fact_fires[post_end_gap_hours]`, `fact_fires[parent_end_timing_valid]` |
| Timing-Eligible Alert Share Within 24 Hours % | 05 - Post-Fire Monitoring › Child Link Timing | Share of timing-eligible child alerts within 24 hours after reported parent end. | `Timing-Eligible Reignition Alert Count`, `Timing-Eligible Alerts Within 24 Hours` |
| Timing-Eligible Alert Share Within 48 Hours % | 05 - Post-Fire Monitoring › Child Link Timing | Share of timing-eligible child alerts within 48 hours after reported parent end. | `Timing-Eligible Reignition Alert Count`, `Timing-Eligible Alerts Within 48 Hours` |
| Timing-Eligible Alert Share Within 72 Hours % | 05 - Post-Fire Monitoring › Child Link Timing | Share of timing-eligible child alerts within 72 hours after reported parent end. | `Timing-Eligible Reignition Alert Count`, `Timing-Eligible Alerts Within 72 Hours` |
| Timing-Eligible Alerts Within 24 Hours | 05 - Post-Fire Monitoring › Child Link Timing | Timing-eligible child alerts within 24 hours after reported parent end, including the upper boundary. | `Timing-Eligible Reignition Alert Count` |
| Timing-Eligible Alerts Within 48 Hours | 05 - Post-Fire Monitoring › Child Link Timing | Timing-eligible child alerts within 48 hours after reported parent end, including the upper boundary. | `Timing-Eligible Reignition Alert Count` |
| Timing-Eligible Alerts Within 72 Hours | 05 - Post-Fire Monitoring › Child Link Timing | Timing-eligible child alerts within 72 hours after reported parent end, including the upper boundary. | `Timing-Eligible Reignition Alert Count` |
| Timing-Eligible Reignition Alert Count | 05 - Post-Fire Monitoring › Child Link Timing | Recorded child alerts with eligible elapsed time from the reported parent end. | `Recorded Fire Count` |
| Cumulative Linked Reignition Rate % | 05 - Post-Fire Monitoring › Parent Cohorts and Rates | Cumulative affected parents divided by the fixed eligible-parent cohort. | `Large Parents Affected by Checkpoint`, `Seven-Day Eligible Large Parent Count` |
| Distinct Parents of Timing-Eligible Alerts | 05 - Post-Fire Monitoring › Parent Cohorts and Rates | Distinct matched parents of timing-eligible recorded child alerts. | `fact_fires[parent_sgif_id]`, `fact_fires[parent_end_timing_valid]` |
| Seven-Day Eligible Large Parent Count | 05 - Post-Fire Monitoring › Parent Cohorts and Rates | Fixed seven-day-eligible large parent cohort for the displayed parent period. | `_LargeParentReignitionCurve[Eligible parents]` |
| Seven-Day Linked Reignition Rate - Large Parents % | 05 - Post-Fire Monitoring › Parent Cohorts and Rates | Observed seven-day linked reignition rate for all eligible large parents. | `Cumulative Linked Reignition Rate %` |
| Seven-Day Linked Reignition Rate - Smaller Parents % | 05 - Post-Fire Monitoring › Parent Cohorts and Rates | Observed seven-day linked reignition rate for eligible parents up to 100 reported hectares. | `Distinct Parents of Timing-Eligible Alerts` |
| Seven-Day Reignition Rate Ratio | 05 - Post-Fire Monitoring › Parent Cohorts and Rates | Ratio of the two unrounded seven-day observed rates. | `Seven-Day Linked Reignition Rate - Large Parents %`, `Seven-Day Linked Reignition Rate - Smaller Parents %` |
| Child Alerts with Exact Parent Match | 05 - Post-Fire Monitoring › Recorded Reignition Alerts | Recorded child alerts linked to an exact parent identifier. | `Recorded Fire Count` |
| Child Alerts with Valid Parent Link | 05 - Post-Fire Monitoring › Recorded Reignition Alerts | Recorded child alerts with an exact parent match that passes chronology and locality checks. | `Recorded Fire Count` |
| Recorded Reignition Count | 05 - Post-Fire Monitoring › Recorded Reignition Alerts | Distinct exact code-711 events. Blank if the selected population has no usable cause codes. | `Recorded Fire Count` |
| Recorded Reignition Share of Fires % | 05 - Post-Fire Monitoring › Recorded Reignition Alerts | Recorded code-711 events divided by all recorded events. Blank if cause codes are unavailable. | `Recorded Fire Count`, `Recorded Reignition Count` |
| Environmental Distribution Colour | 90 - Visual Formatting › Colours | Sequential colour scale for concentration, with distinct zero and blank values. | `Environmental Large Fire Share %` |
| Recorded Cause Accent Colour | 90 - Visual Formatting › Colours | Q3 scatter point colour by displayed recorded cause. | `fact_fires[cause_display]` |
| Selected District Accent Colour | 90 - Visual Formatting › Colours | Q4 focus districts, selected for frequency and typical severity. | `fact_fires[district]` |
| Local Alert Category at Selected Rank | 90 - Visual Formatting › Labels | Label for the final rank in a chronological dimension's visual Top N filter. | `Large Fire Count` |
| Local Hour Column Heading | 90 - Visual Formatting › Labels | Fixed Hour heading displayed above the local-alert hour rankings on Overview. | Fixed display text |
| Month Column Heading | 90 - Visual Formatting › Labels | Fixed Month heading displayed above the local-alert month rankings on Overview. | Fixed display text |
| Weekday Column Heading | 90 - Visual Formatting › Labels | Fixed Weekday heading displayed above the local-alert weekday rankings on Overview. | Fixed display text |
| Reignition Timing Share - From 48 Hours % | 90 - Visual Formatting › Series | Q5 presentation series from the shared 48-hour checkpoint through seven days. | `Cumulative Reignition Timing Share %` |
| Reignition Timing Share - Through 48 Hours % | 90 - Visual Formatting › Series | Q5 presentation series for the pilot window, including the 48-hour checkpoint. | `Cumulative Reignition Timing Share %` |
| Daily FWI Band Position | 99 - Technical Helpers | Ordinal daily FWI position for the Q4 bubbles. | `Recorded Fires with Eligible Reported Area` |
| Mean Size Waterfall Step Value | 99 - Technical Helpers | Starting contribution and two additive steps. The visual calculates the final total. | `Size Contribution - Reference Period`, `Change in Size Category Mean Contribution` |
| Structural Hazard Band Position | 99 - Technical Helpers | Ordinal hazard position for the Q4 bubbles, excluding the existing below-zero category. | `Recorded Fires with Eligible Reported Area` |

## Cleanup summary

| Metric | Before | After |
| --- | ---: | ---: |
| Total measures | 114 | 102 |
| Analytical | 99 | 90 |
| Formatting | 12 | 9 |
| Technical helper | 3 | 3 |
| Hidden measures | 0 | 0 |
| Distinct nonempty folder paths | 9 | 19 |

All 102 retained measures were renamed and assigned to display folders. Their lineage tags, home table, visibility and formats were preserved. Descriptions were added to the three fixed alert-heading measures. The remaining descriptions were preserved. The cleanup removed 12 locally unreferenced measures.

**Removed dependency chains.** The former mean-large-fire-size change and its cycle mean helper were removed together. The annual-area sensitivity comparison excluding 2017 and its two dedicated inputs were removed together. The sensitivity evidence remains in the analytical notebooks.

**Consolidation review.** No consolidation was justified. The obsolete formatted environmental-rate wrapper shared the numerical result of the retained within-cell rate but used a distinct dynamic format. The wrapper was removed as unused. The underlying rate and the environmental distribution share remain separate.

**Retained for a documented purpose.** Large Fire Share of Reported Burned Area % represents academic metric M08. Usable Cause Code Coverage % supports cause and reignition interpretation. The original environmental conditional rate remains available separately from the concentration share. The following measures have saved linguistic bindings and no other local executable root. They were retained pending a separate review of Power BI search vocabulary.

- Annual Burned Area - Cycle Excluding Peak Year
- Annual Burned Area Change Excluding Cycle Peak %
- Annual Reported Burned Area - Reference Period
- Burned Area in Peak Strategic Cycle Year
- Cause Area Minus Fire Count Share pp
- Daily FWI Band Position
- Environmental Large Fire Rate %
- Fewer Fires and More Burned Area Flag
- Peak Burned Area Year - Strategic Cycle
- Persistent Burned Area Increase Flag
- Recorded Cause Share of Burned Area %
- Recorded Cause Share of Fires %
- Recorded Cause Share of Large Fires %
- Size Band Share of Recorded Fires %
- Size Band Share of Reported Burned Area %
- Structural Hazard Band Position

**Local and external scope.** The checked-in report binds by path to the sibling semantic model. The five local PBIX snapshots contain embedded models. Three dated snapshots also carry remote report and dataset IDs. These IDs indicate prior service associations. Current Fabric lineage, thin reports, XMLA consumers and users’ external queries were unavailable to this audit. Review the migration mapping before replacing any published model used by external consumers.

## Migration mapping

The mapping covers every original measure. The three old column-heading labels remain as native visual aliases on Overview, and their field bindings use the new names. Existing linguistic entity IDs and terms were preserved, while their model-property bindings now use the new measure names.

| Original measure | Final measure | Action | Reason |
| --- | --- | --- | --- |
| `_01_RecordedEvents` | `Recorded Fire Count` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_02_RecordedReignitions` | `Recorded Reignition Count` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_03_ReportedArea` | `Reported Burned Area` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_04_MeanFireSize` | `Mean Fire Size` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_05_MedianFireSize` | `Median Fire Size` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_06_LargeEvents` | `Large Fire Count` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_07_LargeEventShare` | `Large Fire Rate Among Area-Eligible Records %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_08_LargeEventAreaShare` | `Large Fire Share of Reported Burned Area %` | Renamed and reorganised | Retained as the report model implementation of academic metric M08. |
| `_09_MeanLargeFireSize` | `Mean Large Fire Size` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_10_ReferenceEvents` | `Recorded Fire Count - Reference Period` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_11_CycleEvents` | `Recorded Fire Count - Strategic Cycle` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_12_EventChange` | `Recorded Fire Count Change %` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_13_ReferenceArea` | `Reported Burned Area - Reference Period` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_14_CycleArea` | `Reported Burned Area - Strategic Cycle` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_15_AreaChange` | `Reported Burned Area Change %` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_16_ReferenceMeanLargeFireSize` | `Mean Large Fire Size - Reference Period` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_17_CycleMeanLargeFireSize` | — | Removed | Helper used only by the retired large-fire mean change calculation. |
| `_18_MeanLargeFireSizeChange` | — | Removed | Retired comparison of the mean among large fires. Q1 compares the overall mean. |
| `_19_StrategicActualChange` | `Strategic Indicator Observed Change %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_20_StrategicTargetChange` | `Fictional Investor Target %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_21_FavourableVariancePP` | `Favourable Target Variance pp` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_22_ReferenceAnnualArea` | `Annual Reported Burned Area - Reference Period` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_23_CycleAnnualArea` | — | Removed | Used only by the retired 2017-exclusion model comparison. |
| `_24_ReferenceAnnualAreaExcluding2017` | — | Removed | Used only by the retired 2017-exclusion model comparison. |
| `_25_AreaChangeVsReferenceExcluding2017` | — | Removed | The executable report and saved queries no longer use this comparison. The notebook retains the sensitivity analysis. |
| `_26_SizeBandEventShare` | `Size Band Share of Recorded Fires %` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_27_SizeBandAreaShare` | `Size Band Share of Reported Burned Area %` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_28_LargeEventArea` | `Reported Burned Area of Large Fires` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_29_ExtremeEvents` | `Extreme Fire Count` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_30_ExtremeArea` | `Reported Burned Area of Extreme Fires` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_31_ExtremeAreaShare` | — | Removed | Unbound extreme-fire area ratio. Retained extreme-fire count and area support the cause tooltips. |
| `_32_PeakCycleYear` | `Peak Burned Area Year - Strategic Cycle` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_33_PeakCycleArea` | `Burned Area in Peak Strategic Cycle Year` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_34_CycleAnnualAreaExcludingPeak` | `Annual Burned Area - Cycle Excluding Peak Year` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_35_AreaChangeExcludingPeak` | `Annual Burned Area Change Excluding Cycle Peak %` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_36_DivergentDistrict` | `Fewer Fires and More Burned Area Flag` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_37_PersistentAreaIncrease` | `Persistent Burned Area Increase Flag` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_38_CauseEventShare` | `Recorded Cause Share of Fires %` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_39_CauseAreaShare` | `Recorded Cause Share of Burned Area %` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_40_CauseAreaEventGapPP` | `Cause Area Minus Fire Count Share pp` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_41_CauseCodeCoverage` | `Usable Cause Code Coverage %` | Renamed and reorganised | Retained to report usable cause-code coverage alongside recorded reignition and cause findings. |
| `_42_CauseGroupCoverage` | — | Removed | Unbound grouping-coverage diagnostic. Cause-code coverage remains separately available. |
| `_43_CauseLargeEventShare` | `Recorded Cause Share of Large Fires %` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_44_FWIObservationCoverage` | `Daily FWI Observation Coverage %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_45_FWINdviCoverage` | `Daily FWI and NDVI Coverage %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_46_AreaShareByFWIBand` | `Daily FWI Band Share of Burned Area %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_47_EligibleInterventionEvents` | `Recorded Fires with Eligible Intervention Time` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_48_InterventionCoverage` | `Eligible Intervention Time Coverage %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_49_MedianInterventionMinutes` | `Median Eligible Intervention Time` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_50_ReignitionShareOfEvents` | `Recorded Reignition Share of Fires %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_51_ExactParentMatches` | `Child Alerts with Exact Parent Match` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_52_ValidParentLinks` | `Child Alerts with Valid Parent Link` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_53_TimedReignitionAlerts` | `Timing-Eligible Reignition Alert Count` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_54_MedianPostEndHours` | `Median Hours from Parent End to Linked Alert` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_55_TimedAlertsWithin24h` | `Timing-Eligible Alerts Within 24 Hours` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_56_TimedAlertsWithin48h` | `Timing-Eligible Alerts Within 48 Hours` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_57_TimedAlertsWithin72h` | `Timing-Eligible Alerts Within 72 Hours` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_58_TimedAlertShareWithin24h` | `Timing-Eligible Alert Share Within 24 Hours %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_59_TimedAlertShareWithin48h` | `Timing-Eligible Alert Share Within 48 Hours %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_60_TimedAlertShareWithin72h` | `Timing-Eligible Alert Share Within 72 Hours %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_61_EarliestTimedAlerts` | `First Timing-Eligible Alert Count by Child Period` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_62_EarliestTimedAlertsWithin48h` | `First Timing-Eligible Alerts Within 48 Hours by Child Period` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_63_EarliestTimedAlertShareWithin48h` | `First Timing-Eligible Alert Share Within 48 Hours by Child Period %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_64_SummerAlertsInSchedule` | `Summer Alert Count Within Selected Shift` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_65_LargeSummerAlertsInSchedule` | `Large Summer Alert Count Within Selected Shift` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_66_LargeSummerAlertShareInSchedule` | `Large Summer Alert Share Within Selected Shift %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_67_SummerAreaShareInSchedule` | `Summer Burned Area Share Within Selected Shift %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_71_NationalLargeEventShare` | `Share of National Large Fires %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_72_NationalLargeAreaShare` | `Share of National Large Fire Burned Area %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_73_LargeRateOfRecordedEvents` | — | Removed | Unused all-recorded-fires denominator variant. The retained area-eligible rate keeps its own definition. |
| `_74_DistinctTimedParents` | `Distinct Parents of Timing-Eligible Alerts` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_75_MedianLargeFireSize` | `Median Large Fire Size` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_76_SizeCategoryMeanContribution` | `Size Category Contribution to National Mean Size` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_77_ReferenceMeanFireSize` | `Mean Fire Size - Reference Period` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_78_CycleMeanFireSize` | `Mean Fire Size - Strategic Cycle` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_79_StrategicReferenceValue` | `Strategic Indicator Value - Reference Period` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_80_StrategicCycleValue` | `Strategic Indicator Value - Strategic Cycle` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_81_PrincipalSizeEventShare` | `Principal Size Category Share of Fires %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_82_PrincipalSizeAreaShare` | `Principal Size Category Share of Burned Area %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_83_ReignitionAffectedParents` | `Large Parents Affected by Checkpoint` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_84_ReignitionEligibleParents` | `Seven-Day Eligible Large Parent Count` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_85_CumulativeObservedReignitionRate` | `Cumulative Linked Reignition Rate %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_86_CumulativeAffectedParentShare` | `Cumulative Reignition Timing Share %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_87_AreaEligibleEvents` | `Recorded Fires with Eligible Reported Area` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_88_ReferenceSizeContribution` | `Size Contribution - Reference Period` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_89_CycleSizeContribution` | `Size Contribution - Strategic Cycle` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_90_SizeContributionChange` | `Change in Size Category Mean Contribution` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_91_SizeContributionShareOfIncrease` | `Size Contribution Share of Mean Size Increase %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_92_Q2WaterfallAmount` | `Mean Size Waterfall Step Value` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_93_NationalMedianLargeFireSize` | `National Median Large Fire Size Across Causes` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_94_Q3CauseAccentColour` | `Recorded Cause Accent Colour` | Renamed and reorganised | Required for the current report presentation. |
| `_95_Q4NationalMedianLargeFireSize` | — | Removed | Unbound former district scatterplot reference line. The cause reference median remains in use. |
| `_96_Q4DistrictColour` | `Selected District Accent Colour` | Renamed and reorganised | Required for the current report presentation. |
| `_97_Q4EligibleLargeFireCount` | `Large Fire Count in Area-Eligible Cells` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_98_Q4ObservedLargeFireRate` | `Environmental Large Fire Rate %` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_99_Q4EnvironmentalRateCell` | — | Removed | Retired legacy rate display wrapper. Its custom count/denominator formatting differs from the underlying rate. |
| `_100_Q4FwiBandPosition` | `Daily FWI Band Position` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_101_Q4HazardBandPosition` | `Structural Hazard Band Position` | Renamed and reorganised | Referenced by Power BI linguistic metadata. Retained to preserve model bindings and search vocabulary. |
| `_102_Q4EnvironmentalColour` | — | Removed | Unbound palette specific to the earlier within-cell rate matrix and bubbles. |
| `_103_Q5AffectedWithinSevenDays` | `Large Parents Affected Within Seven Days` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_104_Q5LargeSevenDayRate` | `Seven-Day Linked Reignition Rate - Large Parents %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_105_Q5SmallerSevenDayRate` | `Seven-Day Linked Reignition Rate - Smaller Parents %` | Renamed and reorganised | Referenced by checked-in DAX queries or notebook verification examples. |
| `_106_Q5SevenDayRateRatio` | `Seven-Day Reignition Rate Ratio` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_107_Q5SevenDayRateComparison` | — | Removed | Unbound formatted rate comparison. The numeric rates and ratio remain available and current report text is preserved. |
| `_108_Q5PilotWindowLine` | `Reignition Timing Share - Through 48 Hours %` | Renamed and reorganised | Required for the current report presentation. |
| `_109_Q5AfterPilotWindowLine` | `Reignition Timing Share - From 48 Hours %` | Renamed and reorganised | Required for the current report presentation. |
| `_110_Q4AlertRankLabel` | `Local Alert Category at Selected Rank` | Renamed and reorganised | Required for the current report presentation. |
| `_111_Q4AlertTopThreeShare` | `National Large Fire Share in Top Three Alert Categories %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_Text_Month` | `Month Column Heading` | Renamed and reorganised | Required for the current report presentation. |
| `_Text_Weekday` | `Weekday Column Heading` | Renamed and reorganised | Required for the current report presentation. |
| `_Text_Hour` | `Local Hour Column Heading` | Renamed and reorganised | Required for the current report presentation. |
| `_112_Q4EnvironmentalLargeFireCount` | `Environmentally Eligible Large Fire Count` | Renamed and reorganised | Required by a retained model expression or its dependency chain. |
| `_113_Q4EnvironmentalLargeFireShare` | `Environmental Large Fire Share %` | Renamed and reorganised | Referenced by retained report fields or visual configuration. |
| `_114_Q4EnvironmentalDistributionColour` | `Environmental Distribution Colour` | Renamed and reorganised | Required for the current report presentation. |
