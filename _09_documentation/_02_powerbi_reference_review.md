# Power BI teaching reference review

**NOVA IMS · AVD · Phase 2.1**

## Scope and method

This is a static review of the local Disaster Intelligence PBIX and its PBIP
export. The PBIX package contains a model payload and the enhanced Power BI
report definitions. All 259 corresponding JSON definitions compared with
the PBIP report matched after parsing. The PBIP exposes report pages,
visual configurations, bookmarks, theme resources and a TMDL semantic model.
The review inspected those definitions and the course handout. The report
was not opened in Power BI Desktop or refreshed. Page appearance and
behaviour described below are inferred from the configuration.

The landing page introduces the fictional Nova Response Group (NRG) and
frames reactive disaster logistics as unsustainable. The teaching case
identifies a humanitarian logistics organisation and decisions about
pre-positioning and deployment. The report addresses that decision context
through disaster growth, human impact, gaps in aid, seasonal logistics and
high-impact events. The teaching case identifies the board and donors as stakeholders. The report
metadata leaves the exact executive role open. The final Call to Action page
explicitly addresses students applying the method to their own project.
The report credits EM-DAT and the World Bank.

## Page order and analytical inventory

There are **10 defined pages**. The first is the landing and default visible
page. The other nine are marked hidden in view mode. Definitions include
navigation buttons, two dedicated tooltip pages and a country drillthrough,
so this flag describes the default tab visibility. The main canvases are
1280 × 720, and the tooltip definitions are 320 × 240.

Counts below enumerate configured analytical charts and metric displays
across related bookmarked states. They exclude dynamic heading cards,
slicers, annotations, text, shapes, images, navigation and visual groups.
The full definition contains 217 visual containers, of which 36 are
analytical by this count.

| Order and page | Analytical visuals | Apparent question or purpose | Verified configuration |
| --- | ---: | --- | --- |
| 1. NRG Disaster Intelligence | 3 | Why should disaster logistics shift towards preparedness? | Two cards for events and deaths, a country-level Azure Map sized by events, a year filter, context text and five navigation buttons. Tooltips bind aid and impact measures. The cover labels its period as 2000–2024. |
| 2. 1. Executive Summary | 6 | Which hazards and places set the priority? | Three cards, a growth KPI, a regional event-count bar with a geographic hierarchy and a climate-type trend. Year page filter and slicer, disaster-type selection on the trend. Large claim-led text sits above charts. KPI binds a zero-growth target. The response target appears in card text, while the card query binds the actual response measure. |
| 3. 2. Humanitarian Cost | 5 | Where is harm disproportionate relative to recorded event volume? | Two gauges for lethality and vulnerability, average impact card, regional impact bar and an income comparison. Year filter, disaster-type slicer with Top N configuration and a metric parameter slicer. Two extra cards supply dynamic headings. |
| 4. 3. The Aid Gap | 4 | Where do high frequency and low aid coincide, and which places changed relative to the vulnerability benchmark? | Frequency–aid scatter grouped by income, impact-by-response bar, and two period comparison lines bound to country or subregion. Measure filters and Top N selections, benchmark text, direct labels, commentary and two bookmarks. Thirteen visual interaction overrides are defined. |
| 5. 4. Strategic Logistics | 3 | In which months and places might deployment need priority? | Conditional-fill matrix of month × geography, country deployment bar and a yearly damage waterfall. Year and type selections, measure filters and four interaction overrides. Text explains the roles of the month, country and damage displays. |
| 6. 5. Extreme Events | 6 | Where do extreme-event frequency and humanitarian magnitude point to different priorities? | Earthquake scatter and map, storm map, severity matrix and two bars comparing storm volume and impact per event. Type and severity filters and Top N bars. Earthquake and storm bookmarks toggle grouped material. Annotations attach operational implications to the hazard comparisons. |
| 7. Call to Action | 0 | How should students use the example to develop their own project? | Teaching prompts connect exploration, questions, analysis, reader and chart choice. Navigation buttons and methodological commentary. |
| 8. Tooltip: Region Response | 1 | Add regional detail on hover. | Multi-metric card binds events, international response and vulnerability. |
| 9. Tooltip: Subregion Detail | 1 | Add subregional detail on hover. | Multi-metric card binds average affected and deaths, lethality and vulnerability. |
| 10. Country Deep Dive | 7 | What is the event and impact profile of the selected country? | Country drillthrough binding and year filter. Five metric cards, annual frequency line and a Top N type bar. A separate card identifies the selected country, and a back button is configured. |

## Storytelling and visual craft

- The landing page frames the decision and leads to a summary. The middle
  chapters break the problem into distinct analytical stories. The logistics
  and extreme-event pages carry case-specific implications. The final page
  hands the method over to students. The Executive Summary integrates
  headline measures and supporting charts. The programme's recommendations
  are distributed across the thematic pages.
- Titles and nearby text often give an interpretation, sometimes with a
  number, followed by a measure description or a reading instruction. The
  storm comparisons explicitly call attention to the difference between
  event frequency and harm per event. The logistics matrix combines
  location and time in one view. The aid scatter combines volume, aid
  share and income. Two period lines reuse a benchmark at country and
  subregion levels.
- The definitions show upper KPI rows, paired analytic panels, dark
  headings, red emphasis, neutral supporting marks and green cues on
  selected measures. The base theme is a shared Power BI theme with
  per-visual colour overrides. The exact extent of label overlap, contrast
  and emphasis depends on rendering and the selected state.
- Some captions need measure checks. The Executive Summary climate trend
  title refers to year-on-year growth. Its Y binding is the five-year
  rolling event average, with growth in the tooltip. The response
  benchmark in card text also needs verification as a live comparison.
  These are useful reminders to reconcile chart titles, units and the
  actual data roles before delivery.

A paired volume-and-magnitude comparison, compact seasonal matrix and
two-period slopegraph are useful patterns. The country and subregion
bookmark views change the unit of analysis. They illustrate alternative
views of a theme. An academic alternative must preserve the same question
and numbers as its main chart.

## Semantic model and interactivity

| Component | What the definitions show |
| --- | --- |
| Model shape | Ten TMDL tables. The event fact table relates through five keys to date, geography, taxonomy, event profile and response dimensions. These dimensions contain Power BI hierarchies. Four disconnected calculated tables hold or support the metric parameter, paired-period comparison and reporting measures. |
| Data ingestion | Six import-mode Power Query partitions decode embedded compressed CSV payloads, read headers and apply types. The model uses teaching inputs packaged with the report. The inspected import expressions contain no external file or web connector calls. Embedded payloads and cached data were left in the reference. |
| Calculations | 33 DAX measures. The fact measures include event counts, human and economic impact, means and ratios. Dynamic context calculations cover international aid share, a vulnerability index relative to a global average, prior-year growth and a five-year rolling event average. Other tables support percentile selection, period changes, metric switching and dynamic titles. Fixed targets feed selected KPIs or gauges. The inspected TMDL exposes calculated tables and source columns, with no row-by-row DAX calculated column found. |
| Visual implementation | All configured visual types are native Power BI types, including Azure Maps, cards, KPI, gauges, bars, charts, matrices and scatter. The slopegraphs are native line charts with two period categories. The logistics heatmap uses conditional formatting on a matrix. No custom visual package was found in the report resources or visual type inventory. |
| Filters and controls | No report-level filter configuration was present. Page-level year filters and a country drillthrough filter appear in several definitions. Visual filters include categorical predicates, measure thresholds and Top N. Four bookmark definitions cover country/subregion and earthquake/storm states. Navigation, drillthrough, tooltip pages, slicers and recorded interaction overrides support multiple routes through the case. |

The analytical depth comes from defining comparisons and combining
dimensions. Examples include change versus a relative benchmark, high
frequency with low response share, and season by geography. Many core
measures are ordinary counts, sums and means. The extra DAX keeps selected
comparisons responsive to period, geography or metric choices.

For FOGOS, the verified analytical Parquet and existing DuckDB queries
already establish event counts, area, cohort filters and denominators.
A future Power BI version could use a small measure set over that table
and validate results against the notebook. Add a date dimension or richer
filter logic only if a chosen comparison requires it. The teaching model's
embedded input packaging, disconnected parameter tables, bookmark states
and drillthrough are implementation options with extra maintenance cost.

## Handout alignment and applicability

| Handout expectation | Lesson from the reference | Application to FOGOS |
| --- | --- | --- |
| Exploration leads to at least four objective, answerable questions | The case pairs analytical dimensions with decisions. The report configuration alone cannot establish the sequence of EDA or the reasons each question was selected. | Keep the notebook's exploration, evidence and question provenance in the academic report. |
| At least one explanatory chart per question, minimum four | Claim-led headings, descriptive chart text, comparative axes, counts and annotations demonstrate how to support a finding. | Give each finished chart an action title, numerical reason, short chart title and source. Include a clear implication on at least one chart, with honest units and scales. |
| One Big Idea and one integrated executive page ending in recommendations | The reference uses several thematic screens, an Executive Summary and a separate student-facing methodology page. | The handout asks for one coherent decision page, which may be static. Use the clear entry point and progression towards a decision, then let four key findings support the page's recommendations. |
| Up to two optional visual alternatives in the handout | Bookmarks show different views, and some thematic pages present alternative chart families. | The planned two alternatives should use the same questions and numbers and explain gains, losses and when the plain chart works better. |
| Reader-specific style and support for academic delivery | The reference demonstrates visual emphasis and narrative hierarchy. Rendering, persona fit, the report PDF, the reproducible exploration and the presentation require other evidence. | Use Mei Chen's charcoal and green, concise text and comparators supported by FOGOS. Choose chart types for the metric and question. |

A future one-page report could start from a single historical comparison,
move through the key differences by event size, place or conditions, and
end with a decision tied to the same metrics. Use the teaching example's
clarity of reading order and its combination of time, magnitude and
geography. Omit the full navigation suite, overloaded annotation layers,
case-specific metrics and target values from the teaching project. The
FOGOS analysis and the actual reader should determine those choices.

## Checks for manual Power BI inspection

- **Executive Summary.** Check the displayed trend axis, title, year range
  and the source of the response target in the intended filter state.
- **Humanitarian Cost and The Aid Gap.** Test the dynamic metric label and
  country/subregion bookmark switching. Check slopegraph endpoint labels,
  thresholds, active filters, tooltip content and any overlapping text.
- **Strategic Logistics and Extreme Events.** Inspect the season matrix
  and its colour scale, compare the counts under slicer changes, and
  verify the claimed common sort order and layout after changing hazard
  bookmarks. Check which views actually support the stated implications.
- **Landing, hidden pages and Country Deep Dive.** Verify navigation and
  the drillthrough from an expected country chart, including the back
  action and the timeline filter. Screenshots of these states would
  resolve appearance and reading-order questions that static inspection
  leaves open.
