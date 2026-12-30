# Stage D · Chapter 4 review

[Executed chapter](../../_03_report/_04_explanatory.ipynb) · [Eleven figures in reading order](STAGE_D_PREVIEW.png) · [Drawing functions](../../_04_src/_31_explanatory.py)

## Decision and visual evidence

The 2021–2025 national count fell faster than area. Large fires supplied 90.82% of the rise in mean area. The chapter moves from investor expectations to recorded classifications, operating conditions and follow-up feasibility. Each question retains Chapter 3’s wording and explains the presentation baseline, design change and decision limit.

| Question | Figures and checks |
| --- | --- |
| Q1 | Actual changes −41.85%, −32.53%, +16.03% share one zero with fictional target ticks −30%, −30%, 0%. |
| Q2 | Slopegraph and waterfall share the same full-precision decomposition. The two increments sum to 1.9772709761 ha per event within 1e−10 ha. Printed endpoints round independently. |
| Q3 | Nine categories keep all 352 large fires. Deliberate classification accounts for 134. The national median is 276.02 ha. Log spacing retains the two missing cases. |
| Q4 | Checked district counts and medians, 288 local month-hour positions, seven weekdays and 25 FWI × hazard cells. The environmental shares total 100% before rounding. District, shift and environmental selections contain 120, 176 and 188 cases, with 36 common to all. |
| Q5 | Observed incidence uses 37/330 and 714/37,297. Earliest direct alerts by 48, 72 and 168 hours give 24/30/37 and 525/591/714 cumulatively. The step curve and unit chart use the same 37 affected large parents. |

## Reproduction and assessment

Both notebooks completed independently in fresh kernels from the report directory after retirement of the temporary tables. Chapter 3 uses the permanent validation matrix. Chapter 4 calls the processed-file checks, including event uniqueness, time conversion, strict >100 ha, parent eligibility and first-link reconstruction. A separate pandas and NumPy pass reconciled district and cause profiles, local time cells, environmental bins and individual cohort timings against the stored event fields. The report runs without this review folder.

Inspected all eleven rendered outputs at the working report width of approximately 16 cm. Revised slopegraph spacing, cause leaders and seven-day curve endpoint. Green identifies the decision focus. Neutral shading encodes volume. The preview stacks the notebook outputs at native resolution. Recheck final typography after document assembly.

FR #2 and GC #3 connect five exploratory questions to quantified answers. GC #4 covers action headings, numerical evidence, chart titles, source, units and operating annotations. GC #5 follows one investment decision. GC #6 records denominator choices, classification uncertainty, overlapping selections and follow-up limits. GC #8 candidates are the Q2 slopegraph versus waterfall and the Q5 unit chart versus step curve. Both pairs discuss trade-offs and conventional use cases. Bonus eligibility rests with the assessor.

## Scope and open items

Seven superseded A/C documents were retired with recovery copies. The earlier local audit package and both duplicate sets matched byte for byte before removal from the workspace. Permanent field documentation and reproduction instructions remain available. All 255 protected hashes matched, including processed data, dataset preparation, Chapters 1–2 and Power BI artefacts. Chapter 3 changes concern benchmark access and review references only. The repository ignores AGENTS.md, so the authorised report branch rule is local to this checkout. Git operations were read-only.

Power BI Desktop rendering and DAX execution await their own stage. The dashboard and PDF remain pending approval. National associations support feasibility studies. Company impact requires operational and comparative evidence.
