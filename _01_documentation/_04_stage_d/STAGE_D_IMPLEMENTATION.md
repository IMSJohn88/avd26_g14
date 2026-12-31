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
