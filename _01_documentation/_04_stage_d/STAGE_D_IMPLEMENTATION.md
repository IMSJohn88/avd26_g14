# Stage D · Explanatory analysis

## Group review

Chapter 4 spans six A4 pages. The fourth question occupies two pages so all 18 districts and both grids remain readable. The five questions come directly from the end of Chapter 3. The displayed figures are provisional Python print renderings. Power BI Desktop and live DAX evaluation remain outstanding.

## Files and reproduction

- AVD_Group14/AVD_Group14_Work/_04_Explanatory.docx and its PDF contain 11 figures. The PDF was exported directly from the editable chapter.
- AVD_Group14/AVD_Group14_Work/Chapters/_04_explanatory.ipynb runs against the approved Parquet and retains the original cause detail. AVD_Group14/AVD_Group14_Artefacts/_31_explanatory.py contains the plotting functions and an independent entry point. Run `python _31_explanatory.py OUTPUT_DIRECTORY` from its folder alongside the sibling data directory with DuckDB, Matplotlib, NumPy and pandas available. The 11 PNGs follow chapter order. The print layout trims repeated headings and footers in grouped panels. The former Work/Support helper forwards imports to the retained source.
- AVD_Group14/AVD_Group14_Work/PowerBI/TerraGuard2030: appended five hidden authoring pages to the page order and added supporting measures in _Measures.tmdl. The executive page remains the active landing page. Its definition and visuals are unchanged. No refresh, dashboard redesign or packaging took place.

## Reconciliation and chart choices

| Evidence | Decision and checks |
| --- | --- |
| Q1 · Figure 3.1 | Compare common-scale bars with fictional ticks. Counts −41.85% and reported area −32.53% beat −30%. Mean +16.03% missed 0%. The native grouped bars expose observed and target measures. |
| Q2 · Table 3.1 | The slopegraph preserves levels. The waterfall reconciles 12.3373 to 14.3145 ha per national event using +0.1815 and +1.7958. Large fires contributed 90.82% of the rise. The native table checks group contributions against the waterfall. |
| Q3 · Figure 3.2 | Scatter and companion native table compare frequency with median hectares. Imputable deliberate fires account for 134/352, median 395.60 versus 276.02 nationally. The print log axis keeps missing cases visible. The notebook disaggregates the residual. |
| Q4 · Figures 3.3–3.4 and Table 3.2 | Ranking, local alert grid, eligible environmental shares and overlap bars use 120, 176, 188 and 36 of 352 (34.09%, 50.00%, 53.41%, 10.23%). Native tables and matrices expose the counts, medians, joint shares and intersection. Screens overlap. |
| Q5 · Figure 3.5 | Eligible seven-day cohorts give 37/330 versus 714/37,297 (5.86×). The native curve samples checkpoints. The exact Python steps and dots use the same 37 affected large parents, with 24 by 48 h, 30 by 72 h and 37 by 168 h. |

FR 2 and GC 3–6: each section links exploratory evidence to a labelled comparison, a numerical answer and a decision for Chen. Green directs attention and charcoal provides context. National observations cannot attribute effects to drones. The integrated page remains for separate review. For GC 8, assess the slopegraph against the waterfall and the 37-dot chart against the steps. Each pair uses identical inputs and discusses gains, losses and when the conventional chart wins. Eligibility is for the professor to assess. The professor’s original email was unavailable. The handout, persona and group transcription informed this work.

## Acceptance

The notebook ran from a fresh kernel. The independent script exported 11 images. Direct Parquet checks reproduced period totals, the intersection and parent checkpoints. The data hash matches Stage A. Chapters 1–3, the exploratory notebook, preparation script and original executive page were preserved. All Word paragraphs matched normalised PDF text. All six pages were visually inspected with 1, 2, 1, 2, 2 and 3 figures respectively.

Static checks covered JSON parsing, page order, unique supporting visual IDs, canvas bounds and model field references. Desktop acceptance still requires opening the PBIP, checking the local Parquet parameter, refreshing the model, resolving any schema or visual-role warnings and comparing live measures with the figures above. Verify Q1 signs and targets, Q2 waterfall totals, Q3 scatter grouping and scale, Q4 matrix sorting and environmental denominator, and Q5 parent period and elapsed-hour order. Check interactions, colour, scroll bars, labels and export fidelity at full size. Confirm the executive page still opens first and renders as approved.

Group approval is requested for the six-page layout, provisional print figures and the two alternative comparisons. The native supporting pages use editable comparisons and omit some print-specific annotations. Decide which Desktop exports to substitute after runtime acceptance. Stop before Stage E.

## Final editorial review

Figures 4.1–4.11 have editable captions. Figures 4.2 (slopegraph) and 4.11 (unit chart) are the two proposed out-of-the-box designs. Figures 4.3 and 4.10 provide the conventional comparisons. Pages 4–6 each have one shared headline, numerical statement and source. Blank alert cells mean zero recorded large fires. Section 4.2 now refers to all three lines.

The figures remain provisional Python renderings pending Power BI Desktop review. The chapter retains academic source and scope notes. The shared headings, sources and captions are Word text, so the existing plots and notebook need no edits. Exported directly from Word and inspected all six A4 pages. Paragraphs matched the PDF after normalising whitespace. All 11 image files and the document header matched the approved Word original byte for byte. The five questions, analytical results and chart types are unchanged. The dataset hash matches Stage A. Desktop rendering and DAX checks above remain open for group review.

## Stage D.2 · Editable Chapter 4 visuals

The five hidden question pages cover Figures 4.1–4.11. The executive page is the saved active and landing page. Its visual files are unchanged. The earlier Baseline, Refined, Overview, Detail and Vision definitions supplied reusable formatting. Chapter 4 governs the scope and annotations.

- **Q1.** Three filtered executive bars share a scale. Charcoal marks the fictional targets. Green identifies the missed mean-size target.
- **Q2.** The executive slopegraph adds the overall mean to the two contributions. The earlier waterfall shows the same change. The closing caption identifies 2021–2025. Each group uses the national event count.
- **Q3.** The refined scatter includes missing and indeterminate classifications separately, a log median axis, the national benchmark and a cause key. The key provides exact coordinates for crowded points.
- **Q4.** Reused the district ranking with median tooltips and both matrices. Green identifies the review windows. The local grid has 285 populated combinations, including 167 with zero large fires, and three blank combinations without eligible records. All 25 environmental cells share the 352-fire denominator. Coverage bars compare 120, 176, 188 and 36 fires.
- **Q5.** Parent bars use the two eligible cohorts. The native stepped line and grouped scatter use the same 37 affected large parents. The hidden calculated table _FollowUpHours uses the observed first links and adds 0 and 168 hours for the line only. The 37 distinct times yield 24, 6 and 7 dots. The position calculation assumes distinct times in this approved extract. Recheck ties if the release changes.

The model adds the disconnected timing table and seven Chapter 4 measures for mean formatting, two matrix colours, cumulative share, dot coordinates and dot colour. Existing analytical measures and the Import query are unchanged. All visuals use built-in types. Numerical annotations describe the approved extract and need review if it changes.

DuckDB reproduced the five answers from the local Parquet. Static checks covered the visual-container schemas, bindings, unique IDs, sorting, bounds and rectangle intersections. Desktop refresh and rendering remain pending. Open the PBIP, refresh, confirm the executive landing page, then check target alignment, slope endpoints, waterfall colours and total, log labels, district sorting, matrix fit and coverage labels. Confirm horizontal plateaus with jumps at the observed first links, 37 separate dots and the 48/72/168-hour shares. Check interactions, scrolling and export at full size before approval. Stage E awaits group review.

## Stage D.2 · Final corrections

- **Q2.** Earlier native waterfalls shared one increase colour. Editable stacked columns now reproduce the waterfall in its original rectangle. Four hidden measures use the existing period means and contributions. A white offset floats the grey and green changes between charcoal totals. The step table adds 2021–2025. Desktop check: confirm the four labels (12.3373, +0.1815, +1.7958, 14.3145), particularly the thin grey step. Stacked columns omit automatic connectors and may suppress labels when space is tight.
- **Q4 and Q5.** The hidden disconnected table `_ComparisonLabels` supplies sorted axes. Two switching measures reuse the six existing proportions. Verify direct labels, zero baselines, hidden legends and outside percentages in order (34.09%, 50.00%, 53.41%, 10.23% and 11.21%, 1.91%). Only the intersection and large parents should appear green. Check that the smaller-parent bar has no extra blank category.
- **Q5 timing.** Changed the native line setting from `stepped` to `step` with `interpolationStep = after`. The timing table and dots are unchanged. After refresh, check zero through the first plateau, jumps at the 37 first links, 24/37 at 48 h (64.86%), 30/37 at 72 h (81.08%) and 100% from the last link through 168 h.

DuckDB reconciled these values. Static checks covered schemas, references, colours, axis bounds and positions. Desktop rendering and DAX evaluation require group acceptance. Stop before Stage E.
