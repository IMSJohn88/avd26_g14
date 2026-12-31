# Stage C · Exploratory analysis

## Scope and files

Revised `AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Notebook.ipynb` in place. The executed notebook begins with the investor comparison, examines annual variation and the size distribution, then investigates recorded causes, potential monitoring conditions and first linked alerts. It ends with five measurable questions. Chapter 3 is available in `AVD_Group14/AVD_Group14_Work/_03_Exploratory.docx` and its direct PDF export (three A4 pages). This is the only Stage C implementation note.

## Evidence and question development

| Question | Notebook evidence | Chapter selection and decision |
| --- | --- | --- |
| Q1, from Chapter 1 | E1 annual counts, reported area and mean size, period totals and 2017 sensitivity (notebook only) | Figure 3.1. Counts and hectares fell while the mean rose. Compare each change with its own investor benchmark. |
| Q2 | E2 event and area distributions by size | Table 3.1 compresses the distribution into two groups. A nearly stable median and rising group means motivate measuring each group’s contribution to the change in hectares per event. |
| Q3 | E3 large-fire counts and medians plus the full classification table | Figure 3.2. Indeterminate causes led overall and imputable deliberate fires led among large fires. Pasture burning was more frequent but typically smaller than natural fires. Compare named groups for prevention research, retaining missing and indeterminate groups separately. |
| Q4 | E4 district counts and medians, E5 months, weekdays and hours, E6 month by hour, E7 daily and hourly FWI, E8 daily FWI by structural hazard | Figures 3.3–3.4 and Table 3.2 show district counts and medians for the six busiest districts, the shift overlap and joint counts. Compare individual and combined coverage for the proposed districts, shift and environmental bands. All 352 large fires had eligible readings. |
| Q5 | E9 first linked alerts by day and parent size, eligibility table and linkage audit | Figure 3.5. Six affected large parents first had a linked alert on day three. Compare 48 and 72 hours using the same seven-day cohort. |

The chapter keeps five figures and two editable tables. The notebook retains finer bins, alternative time and weather views, missingness checks and denominator details for group review.

## Academic alignment and checks

FR 1 and GC 2.1–2.3 are addressed through exploration across time, place, categories and quantities, joint distributions, interpretation beside the evidence and four questions derived after the original investor question. Chapter 3 follows handout §8 by explaining gaps and how observations led to questions. The handout’s closing guidance and group transcription were available. No separate original final-report clarification was located in the references.

- Fresh kernel completed 28 code cells and nine charts against `AVD_Group14_Data_Fires.parquet`. An independent Parquet aggregation verified 69,834 and 40,610 events, 625 and 352 large fires, and 861,560 and 581,313 reported ha. Direct link reconstruction reproduced the first linked times for all 37,627 eligible parents.
- Checked the size, cause, district, weather and follow-up figures against the executed tables. Rendered and inspected all three pages. All Word paragraphs and table cells matched extracted PDF text after whitespace normalisation. Figures were legible and no pages were blank or clipped.
- Chapters 1 and 2 retained their original hashes. The preparation script, dataset and Power BI project were untouched. The working PDF follows the existing repository ignore rules.

## Group review corrections

Removed the 2017 exclusion from Section 3.1. Both complete five-year periods remain the official comparison. Clarified the two populations in Section 3.3 and adapted E4 for Figure 3.3. Updated captions and Q4–Q5 references only in the question list. The notebook already contained the supporting analysis and remains unchanged. Regenerated the PDF from Word, checked paragraph text and visually inspected all three pages again.

## Review

Group approval is pending for the question wording, especially the proposed district and shift criteria and the two follow-up windows. Their selection reflects historical concentrations. The records cannot establish intervention effectiveness or reveal every reignition. Work stopped at question formulation.
