# Stage E · Executive page handover

[Open the PBIP](../../_03_report/_05_page/_01_powerbi/TerraGuard2030/TerraGuard2030.pbip) · [Chapter 5](../../_03_report/_05_page/_02_report/README.md) · [Provisional preview](../../_03_report/_05_page/_02_report/TerraGuard2030-provisional.png) · [Acceptance values](../SEMANTIC_MODEL_MEASURE_CATALOGUE.md)

## Reading order and decision

Mei Chen can read the entire 1920 × 1080 **Investment priorities** page without selections. National changes and the fictional investor markers share one scale. The mean-size miss leads to a two-series native line chart with two labelled periods. Its slopes compare contributions per national event. The 90.82% headline explains why the investment discussion focuses on large fires.

The three lower columns propose surveillance, a summer afternoon staffing test and a comparison of follow-up windows. The local shift offers a specific scheduling decision. Chapter 4 carries district and hazard detail. The closing action applies across all three pilots. This follows the handout’s one-page decision criterion and the presentation clarification about ending with an integrated recommendation. The workspace contains the group transcription. Separate presentation-specific grading comments were unavailable.

## Project and model

- Replaced five presentation pages with one Fit to page canvas. Removed bookmarks, page navigation, Sankey registration and prior visual groups. Actual report content uses three native marker bars, a native two-period slopegraph, eleven bound values or short numeric statements and text. Interactions between data visuals are disabled.
- The Import partition reads `Parquet.Document(File.Contents(pFiresPath))`. The shipped example points to `C:\TerraGuard\_01_data\_02_processed\fires.parquet`. All 68 historical source names exist in the approved release. Two additional hidden columns expose validated seven-day eligibility and earliest linked alert. The shared event key, local time, strategic years and cause definitions remain intact.
- The 18 direct measure bindings reach 40 measures through DAX references. The 24 new measures include both period contributions, denominator checks, cause and shift summaries, parent rates and window counts. The saved DAX file has three acceptance result sets. Automatic review blocked the proposed wholesale model rewrite because removing tables before Desktop validation could break dependent calculations. The narrower migration retains 86 hidden legacy measures, three hidden historical helpers and existing calculated columns. A native dependency audit is outstanding before physical pruning.
- Removed Stage D handover files. The permanent page, refresh guide and analytical deliverables are independent of this folder. Read-only Git checks found no differences in approved inputs, analysis code or Chapters 1–4. The integration branch was untouched.

## Checks completed

All 52 schema-bearing project and report definitions passed JSON schema checks with Microsoft’s published schemas and their references. Verified the relative semantic model path, active and landing page, supported native types, locked target categories, measure and column bindings, source fields, unique lineage tags and saved query names. All 45 containers are within the page with no pairwise overlap. The provisional reconstruction uses the PBIR positions, independently computed values and substitute fonts. The visual check at full size and 1280 × 720 found no text collisions. Desktop can place labels differently.

Independent DuckDB checks on the approved local file found 110,444 distinct events, including 352 cycle fires strictly over 100 reported ha. Comparisons reconciled to Chapter 4.

| Test | Expected |
| --- | --- |
| Q1 | −41.85%, −32.53%, +16.03% versus −30%, −30%, 0%. |
| Q2 | >100 ha 10.9570 → 12.7528, ≤100 ha 1.3802 → 1.5617. Combined mean 12.3373 → 14.3145 ha, 90.82% of growth from large fires. |
| Q3 | Deliberate classification 134/352, 38.07%, median 395.60 ha. |
| Q4 | Local July–September, 13:00 to before 19:00, 176/352. Local timestamps agree with the stored month and hour fields. |
| Q5 | 37/330 vs 714/37,297, 11.21% vs 1.91%. Of 37 affected large parents, 24 by 48 h and 30 by 72 h. Every populated first link lies in (0,168] on an eligible parent. |

## Windows acceptance still required

1. Use a clean project copy with both sibling folders. Exclude local caches and developer settings. Open the PBIP in current Windows Power BI Desktop with PBIR and TMDL support. Confirm the model loads and the only page is **Investment priorities**. Investigate any repair prompt before saving.
2. In **Transform data → Edit parameters**, set `pFiresPath` to the full local approved Parquet filename. Apply and refresh all tables. Confirm the source is File, Import mode is active, 110,444 rows load and the two cohort fields are Boolean and Decimal respectively. Inspect calculated-table processing for errors.
3. In **DAX Query View**, run each [Query 1 block](<../../_03_report/_05_page/_01_powerbi/TerraGuard2030/TerraGuard2030.SemanticModel/DAXQueries/Query 1.dax>) separately. Compare the period totals, three target rows and full decision row with the benchmarks above and the linked catalogue. Check unrounded size contributions sum to each period mean.
4. Choose **Fit to page** at both 1920 × 1080 and 1366 × 768. Check all three ticks, including the zero limit, and the plus sign on mean size. Confirm two ascending periods, four readable slope endpoints, matching green large-fire series, local-hour wording, parent denominators, timing labels and footer. Check for unexpected wrapping, clipping, axis abbreviation, card blanks or warnings. Click each series and confirm the other figures stay fixed.
5. Export the accepted single page at full resolution and replace the provisional illustration and caption. Save an imported PBIX locally, close it and reopen a copy on another Windows profile with the original path unavailable. Verify all numbers display offline. Repoint the parameter only for subsequent refresh. Record build, refresh outcome, DAX results and rendering observations before approval.

Desktop, a DAX engine and a PBIX exporter were unavailable in this Linux workspace. Native refresh, TMDL loading, DAX results, typography and offline portability remain open. No service publication or final PDF was performed.
