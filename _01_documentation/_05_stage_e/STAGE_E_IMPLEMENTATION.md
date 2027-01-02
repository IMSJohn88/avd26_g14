# Stage E · Executive dashboard and recommendations

**Group review pending.** Open [TerraGuard2030.pbip](../../AVD_Group14/AVD_Group14_Work/PowerBI/TerraGuard2030/TerraGuard2030.pbip). The first, active and landing page is TerraGuard 2030. Its white 1920 × 1080 canvas uses Fit to page. Q1–Q5 remain hidden in report view and available to authors.

## Reading order

Chen first compares national change with the fictional pitch. Fewer fires and less reported area beat the targets, yet mean fire size increased. The next comparison isolates how much of that increase came from large fires. Three aligned columns then distinguish two possible new capabilities from an improvement to the current service. Each ends with a proposed test. The scope, local shift, analytical thresholds and follow-up denominators are visible without hovering.

| Decision | Editable visual and design choice | Acceptance benchmark |
| --- | --- | --- |
| Investor commitments | Three aligned native bars form one common-scale target chart. Dark ticks show fictional targets. Green identifies the missed commitment. | −41.85%, −32.53% and +16.03% against −30%, −30% and 0%. |
| Unresolved severity | The Chapter 4 slopegraph retains the national mean and both contributions on the same axis. Series names and endpoint labels replace a legend. | 12.34 → 14.31 ha. Fires >100 ha supplied 90.82% of the rise. The denominator includes all recorded fires in each period. |
| Before | The cause scatter keeps all groups, including 45 indeterminate and two missing classifications. The log axis allows the sparse high median to remain visible. Exact group details remain in tooltips. | 134/352 (38.07%). Median 395.60 ha versus 276.02 nationally. |
| During | The zero-based comparison retains overlapping shares. Green marks the intersection. Apply the printed district, local shift and environmental definitions. | 120, 176, 188 and 36 of 352 (34.09%, 50.00%, 53.41%, 10.23%). The individual shares cannot be summed. |
| After | Native step interpolation carries the cumulative share forward at observed first links. The 48-hour highlight and 72-hour rule support a follow-up trial. | 24/37, 30/37 and 37/37 at 48, 72 and 168 hours. The seven-day comparison uses all eligible parents, 37/330 versus 714/37,297 (5.86×). |

## Project changes

Only the executive page definition and its native visual definitions changed in the PBIP. The existing marker rows and headline cards were adapted. The supporting Q2, Q3, Q4 and Q5 charts were copied with their model bindings. The 65% card applies an hours ≤48 visual filter to the existing cumulative share. Timing uses the parent cohort. The scatter retains the strategic period filter, recorded-cause accent and national reference. Coverage labels round to whole percentages with the component shares available on hover. The graphic labels and factual annotations describe this approved extract and need reconciliation if the release changes.

The page has five analytical comparisons using seven chart containers, four bound headline cards and editable text and separators. All 110 ordered interactions between the 11 data visuals are disabled so a selection cannot change a denominator beside a fixed annotation. The model, Import parameter and query are intact. The approved Q2 spacer and the supporting canvas both use white. No supporting-page edits were needed.

## Chapter 5

[Editable chapter](../../AVD_Group14/AVD_Group14_Work/_05_Dashboard.docx) · [PDF for review](../../AVD_Group14/AVD_Group14_Work/_05_Dashboard.pdf)

The landscape opening page presents the Big Idea and Figure 5.1. The portrait second page sets out the three trial decisions and explains the five chart choices. Chapter 4 supplies the detailed checks and alternative designs. The chapter retains the approved heading, running header, source and body styles. **Figure 5.1 is a provisional reconstruction** from the page layout and approved evidence. It is embedded in the chapter only. The accepted Desktop export is still required. After group acceptance, replace the provisional figure, update its caption, regenerate the PDF and inspect both pages before assembly.

## Validation and Desktop acceptance

The handout (FR 2, GC 4, GC 5, GC 7 and §8), Mei Chen’s persona, Chapter 4 and the Lab 3 dashboard material informed the selection. The group’s transcription supplied the professor’s clarification. The original email was unavailable.

DuckDB reproduced the five comparisons against the approved Parquet. The coverage intersection and time windows were checked directly. The first-link series has 37 distinct event times and endpoints at 0 and 168 hours. The 48- and 72-hour shares are 64.86% and 81.08%. The project record includes all five question pages. SHA-256 comparison confirmed the protected model, supporting pages, report metadata, chapter pairs and Parquet retained their starting contents.

Static checks passed for page and visual-container schemas, JSON parsing, field references, unique visual IDs, sort bindings, canvas bounds, rectangle intersections, interaction references and page visibility. Microsoft’s embedded schemas use different file-name punctuation in some references. Validation mapped each embedded reference to the corresponding downloaded schema by schema name and version. These checks cover saved definitions. They cannot establish live DAX evaluation or native label placement. The Word package opened and the PDF rendered as two pages. Both pages were inspected, including the provisional caption.

Before group sign-off in Power BI Desktop:

1. Set the approved local Parquet parameter, refresh and check for binding errors. Confirm the executive page opens first, with only one page visible in normal navigation and five authoring pages accessible.
2. At Fit to page, check the three bars share a zero and scale. Confirm dark targets, signs, green mean bar, three distinct slopes, both periods and two-decimal endpoints. Check 90.82% and the mean change.
3. Check all nine cause groups, including missing and indeterminate, the national line, log axis, green deliberate point and median. Inspect neutral groups through tooltips. Confirm the four coverage labels fit, the final bar is green and the criteria are readable.
4. Verify 38%, 50% and 65% after refresh. Confirm the 48-hour filter affects only the card. Check horizontal plateaus and vertical jumps, the three checkpoints, final plateau and rate comparison. Inspect export, spacing, clipping, chart headers, scrolling, tooltip precision and selection behaviour.
5. Review the strategic wording with the group. Record acceptance before substituting the native figure. Stage F awaits separate approval.

## Final corrections · Group review

Three executive visual definitions changed under `PowerBI/TerraGuard2030/TerraGuard2030.Report/definition/pages/e73b055143ae5d4d62c5/visuals/`. Each folder contains one `visual.json`.

- **Q2** (`2ee6bcb36f8ae1818aa9`). Per-series formatting places the mean and smaller-fire labels above their markers and the green contribution below. Both periods use two decimals and a single 0–19 axis, with extra room above 14.31. Full-precision measures, colours, visual bounds and the 90.82% card are unchanged.
- **Before** (`148dfddacdc1552263e0`). The vertical title reads “Median area (ha, log scale)”. The green “Deliberate fires” annotation uses the existing deliberate median as the height of a transparent reference line, just above the 134-fire point. General category labels stay off.
- **Shared scope** (`02d0af9740b4bc664223`). The source footer identifies 2021–2025 once for Before, During and After. The header retains both comparison periods.

**Desktop acceptance.** Refresh and inspect at Fit to page. Check 12.34 → 14.31, 10.96 → 12.75 and 1.38 → 1.56, with clear labels at both ends. Confirm the full log title, a single deliberate label above the green point, the 276.02 ha national line, all nine tooltip groups and the shared period. Static checks cannot confirm native label placement.

**Figure 5.1 pending.** Desktop and the accepted export are unavailable here. Both Chapter 5 files retain the approved provisional figure and caption. Place the accepted, full-page Desktop PDF at `AVD_Group14/AVD_Group14_Work/Figures/_05_Dashboard_Desktop.pdf`. After acceptance, insert the export at the largest fitting 16:9 size, remove the provisional caption wording, export the chapter directly from Word and visually inspect the landscape and portrait pages. No new reconstruction was generated. Await group approval.
