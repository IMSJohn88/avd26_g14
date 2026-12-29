# Stage C · Chapter 3 evidence register

The [executed chapter](../_03_report/_03_exploratory.ipynb) moves from a national plan comparison to monitoring after a reported end. Read through Q5 for the main report. In the later Word layout, keep each question with its preceding observation and preserve the source lines. The three code cells under **Supplement** provide review tables and checks. Omit setup, SQL, repeated tables and technical output from the main chapter.

## Proposed figures and grading trace

The handout’s FR 1 and GC 2.1 require time, categories or places, a measured quantity and combinations. GC 2.2 asks how the evidence led to each question. GC 2.3 requires at least four relevant, objective, answerable questions. Section 8 places the exploratory visuals and their reasoning together in Chapter 3. The five questions below use national recorded outcomes and explicitly named populations. The design keeps the plan visible to Mei Chen and uses charcoal for context and green for the comparison or selected population.

| Question | Proposed figure and notebook cell, zero-based | Observation to retain in the PDF | Why Chen needs the comparison |
|---|---|---|---|
| Q1 | 3.1 · cell 3 · annual events, area and mean | The 2017 spike makes the area comparison sensitive to the reference. The national mean moves differently from events and total area. | Assess each assumed target separately. |
| Q2 | 3.2 · cell 6 · category shares | The small upper tail dominates hectares. Within-band mean and contribution use different denominators. | Determine how much each size group contributes before assessing severity. |
| Q3 | 3.3 · cell 9 · all versus large cause mix with median and sample size | Frequency and typical severity rank groups differently. Two large records lack a group and 45 are indeterminate. | Identify groups that justify further investigation while retaining classification uncertainty. |
| Q4 | 3.4 · cell 12 · district count and median | The count leader and high-median districts differ. | Compare workload and impact before choosing locations to study. |
| Q4 | 3.5 · cell 14 · month by local hour and weekday | Half the large alerts fall outside the selected summer shift. | Test how much a proposed operating window covers. |
| Q4 | 3.6 · cell 16 · daily FWI by structural hazard | A high within-cell percentage can represent few national cases. Keep both denominators. | Test the overlap of geographic, temporal and environmental criteria. |
| Q5 | 3.7 · cell 19 · first-link gap by parent size | First-day shares differ among affected parents. The eligible bases differ substantially. | Compare the merits of additional follow-up time on a common observation window. |

### Questions carried into Chapter 4

**Q1. How did national wildfire outcomes during 2021–2025 compare with the fictional investor targets, relative to 2016–2020?**

**Q2. To what extent did large fires contribute to the change in overall mean reported fire size between the two periods?**

**Q3. Which recorded cause categories are most prominent among large fires when considering both frequency and severity?**

**Q4. Where, when and under what environmental conditions are large fires concentrated during the operating cycle?**

**Q5. How do observed seven-day linked-reignition rates and timing differ by parent-fire size, and what monitoring windows merit further consideration?**

## Review of the earlier exploration

The [original-figure inventory](STAGE_C_INVENTORY.tsv) covers all 64 stored PNG outputs. Identifiers use original zero-based cell number followed by one-based PNG order within that cell. One multi-panel output counts as one figure. The pre-edit notebook with its original saved evidence is preserved in the ignored local recovery directory at `.tmp/stage_c/original.ipynb`. Its SHA-256 is `25b1ba8c8e9c7771e5907b400b7a7756ea299428973a3627a0be9181e8d1673a`. The Stage A presentation archive preserves the earlier, wider exploration separately.

- **Main evidence, 20 originals.** Their analytical comparisons informed the seven current figures. Annual and size measures share aligned axes within each unit. Cause count and median use one ordered list. District, time and conditions remain separate so each population is legible.
- **Supplement, 15 originals.** Retain useful sensitivity and weather evidence outside the main story. The current notebook reproduces all eight metrics, the annual check, size and cause details, calendar margins, the weather matrix, daily and hourly FWI, cohort totals and observation checkpoints. The pre-edit copy retains deeper response, vegetation, child-alert and parent-subgroup diagnostics. The existing plotting helpers remain available.
- **Review scope, 7 originals.** Review geographic sparsity, child-period attribution and pooled category selection before any reuse. Historical coverage before 2016 belongs in the approved preparation diagnostics. Climate and operational clocks require separate labels.
- **Retired, 22 originals.** Additional field profiles or repeated indicator panels offered little evidence for the five investment questions. Their original outputs remain recoverable.

### Definitions and corrections

The historical presentation used broader pooled totals. The immediate Stage A predecessor already restricted the processed population to the two observed windows. Stage C recomputes from the approved table and drops earlier pooled claims from the chapter. UTC year fixes each event’s comparison window. The shift matrix uses the Lisbon alert clock. The local calendar changes 90 months and zero years. A recorded alert can follow ignition by an unknown interval.

The regional drill-down uses counts and medians among large events. Daily FWI and structural hazard enter the joint matrix only when daily FWI is nonnegative and hazard lies in [0,5]. The broad bands reproduce the approved joint comparison. Daily five-unit bands with a pooled ≥70 tail and the separate hourly coverage comparison remain available in the supplement. National concentration uses 352 eligible large fires. Conditional percentages use every eligible event in each cell. The 25 source cells match the [Stage A register](STAGE_A_ENVIRONMENT.tsv). The weather, time and geography screens overlap and cannot be summed.

Child linkage diagnostics use child alert periods. The cohort query preserves the parent period and accepts direct children across periods. All records coded 711 enter the child audit. Only direct matches passing the chronology, locality and reported-end checks qualify for timed follow-up. For the timing distribution, the interval (0,24] includes a child at exactly hour 24. A conventional left-closed bin would place one smaller-parent observation in the next day. The notebook aligns the histogram with the existing inclusive checkpoints and verifies the first bin against the cohort.

## Execution and validation

The final notebook ran from a fresh Python kernel at the repository root. The preceding clean run also passed from the chapter folder. All 11 code cells completed and seven figures were saved. All event queries read the single approved Parquet. The environmental TSV supplies expected cell counts for comparison. No earlier physical data layer enters the calculation.

| Check | Result |
|---|---|
| Population | 110,444 distinct keys, 69,834 reference and 40,610 cycle. All reported areas usable. |
| Q1 | M01–M08 and annual totals agree with Stage A. Extreme-year exclusion is an annualised sensitivity only. |
| Q2 | 625 and 352 large fires. Both category endpoints match the full-precision contributions within 10⁻¹¹ ha. Cycle estimated area would add two large records. |
| Q3 | 134 deliberate large records. National and deliberate medians round to 276.02 and 395.60 ha. Missing and indeterminate groups stay separate. |
| Q4 | 120 selected-district, 176 peak-window and 188 joint-condition large events. The joint cell population is 5,480. Three-way overlap is 36. |
| Q5 | The 1,977 recorded cycle children yield 1,502 keys, 1,498 matches, 1,441 valid links and 1,424 timed alerts. Fixed eligible bases are 330 and 37,297, with 37 and 714 affected. Large first-link totals at 48 and 72 h are 24 and 30. Recomputed eligibility and timing match the stored flags across both periods. |

The approved benchmarks reconciled. The clock, denominator and binning adjustments concern interpretation and presentation. No approved data definition changed. [Stage A calculations](STAGE_A_RECONCILIATION.tsv) and the [implementation record](STAGE_A_IMPLEMENTATION.md) provide the comparison values.

The pre-edit integrity manifest covered **256 files**, including the raw inputs, analytical Parquet, preparation and explanatory notebooks, approved Chapters 1 and 2, and the complete Power BI project. Content hashes were checked after execution. No Python module edits were needed. The design work for Chapter 4, executive page and PDF assembly remains deferred.
