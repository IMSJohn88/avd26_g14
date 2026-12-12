# Beyond Fire Counts — Executive report guide

## Decision and reading order

The [TerraGuard Power BI project](../_06_reports/TerraGuard_Analytics/TerraGuard_Analytics.pbip)
uses one **2240 × 1260** page. The narrative pyramid starts with why
TerraGuard should track impact as well as frequency. Geography, weather and
terrain, and recorded causes guide the next decisions. Four short actions
close the page.

The final polish keeps the approved 16:9 panel layout and uses Mei
Chen's charcoal `#2B2B2B` and green `#2E8B57`. Fixed Segoe UI text boxes
give the periods and key values a consistent size at the two review
scales. The Q3 category labels use 29 pt, the four rates 35 pt and the
two ratios 27 pt. The Q4 rates use 28 pt and the four actions use 21 pt
bold.

## Visual scope and bindings

The page contains **two slopegraphs, three horizontal bar charts and
three model-bound KPI cards**. Native shapes and text boxes form the
panels, annotations and action strip.

| Section | Display and model bindings |
| --- | --- |
| **Why change · Q1** | A slopegraph uses `Comparison Period[Period]`, `Q1 Fires Index` and `Q1 Reported Area Index`. Large horizontal captions identify the two complete decades and the shared **2006–2015 = 100** baseline. Callouts at the recent edge show **+76.3% reported burned area** and **−52.3% recorded fires**. The sensitivity note gives **+22.6% area excluding 2017** |
| **Impact and ambition** | Cards bind `Recent Very Large Area Share`, `Recent Large Fire Share` and `Fictional Large Fire Ambition`. **72.6%** of reported area came from **182 fires** of at least 1,000 ha. **0.893%** is the observed 2016–2025 large-fire share. **≤0.70%** is the fictional 2027–2031 planning ceiling, with a **21.6%** implied relative reduction |
| **Where · Q2** | The two-period slopegraph uses `Comparison Period[Period]`, `Q2 Districts[District]` and `Q2 Area Rank`. Rank 1 is at the top and the ranks cover all 18 ignition districts. Guarda is green. The other series use neutral grey. Horizontal period captions sit below the plot. Historical names use native series labels with leader lines enabled. The right-hand label area states each historical-to-recent rank change in spaced rows so ranks **1**, **2** and **3** remain legible. `C. Branco` is Castelo Branco. The separate 2017 sensitivity note and Porto's **24,501 fires**, **first by count** and **11th by reported area** remain visible |
| **Conditions · Q3** | Two single-series bars use `Slope Band` or `Humidity Band` and the matching `Q3 … Large Fire Share` measure. Both use a fixed **0–6%** scale in the **FWI ≥30** cohort and show the less adverse band first. Terrain shows **1.26%** at slopes ≤10% and **4.79%** above 20%, or about **3.8×**. Humidity shows **0.60%** at ≥60% and **3.42%** below 40%, or about **5.7×**. The seasonal high-FWI cohort has **26,258 fires**. The executive page keeps these four rates. The complete **12-value** analysis stays in the notebook and standalone figures |
| **Prevention · Q4** | **Different causes, different priorities** uses a grouped bar chart bound to `Prevention Cause`, `FWI Band` and `Q4 Cause Large Fire Share`. Larger labels give pasture management **1.94% / 8.82%** and arson-related **0.93% / 3.67%** at FWI <30 and FWI ≥30 respectively. The paired counts show **54 pasture** and **225 arson-related** large fires at FWI ≥30. The coverage note gives **50.7%** at FWI <30 and **61.6%** at FWI ≥30 for the full applicable seasonal cohort |

Weather and cause comparisons use recorded fires from June–September
2016–2025. A large fire reached at least 100 ha. Case and denominator
measures remain available in chart tooltips. The large rank and percentage
labels are fixed text for this validated snapshot. The plots and tooltips
continue to query the model. Reconcile the text against the model if the
source data or scopes change. All **56 directed interactions** between data
visuals are `NoFilter`.

The four strategic actions are displayed in one strip.

- Monitor impact, not just fire counts.
- Prioritise Guarda for preparedness reviews.
- Build weather and terrain intelligence.
- Target prevention by recorded cause.

[Explanatory figures](./_04_explanatory_visualisations.md) ·
[Semantic model and DAX checks](./_05_powerbi_semantic_model.md#desktop-validation)

## Validation and projection review

Local checks cover the published PBIR schemas, native visual capabilities,
locked filters, axes, measure bindings, numeric formats, typography and
panel containment. DuckDB reproduced the displayed figures from the
approved report Parquet.

Open **Beyond Fire Counts** in Power BI Desktop and maximise the report
with the canvas set to **Fit to page**. Inspect it again at a **1280 × 720
equivalent** viewing size. At both sizes:

1. Verify that the three KPI numbers, the four actions and the attribution
   are legible. Check the Q1 period captions, baseline and the alignment
   of both endpoint callouts.
2. Confirm Q2 places rank 1 highest. Check the historical district labels
   and native leader lines. Power BI determines their final positions and
   may omit lines or shorten names in the available plot width. Confirm
   the rank changes read Coimbra **14→1**, Guarda **1→2**, Castelo Branco
   **11→3** and Porto **7→11**. Check the separate 2017-exclusion ranks
   **1st**, **6th**, **5th** and **11th** respectively for Guarda, Coimbra,
   Castelo Branco and Porto.
3. Check that the four Q3 categories and values line up with their bars,
   with the less adverse band above the more adverse band. Check that
   the four Q4 rates line up with the pasture and arson groups and the
   grey and green FWI bands. Verify the count pair and coverage note.
4. Look for clipping, overlapping text, and scrollbars. Select a mark
   and confirm the other charts stay fixed.

The checks cover the report definitions and estimated text fit. Desktop
rendering and classroom projection approval are pending.
