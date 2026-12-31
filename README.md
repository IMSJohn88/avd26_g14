# TerraGuard 2030 — Beyond Early Detection

NOVA IMS · Analyzing and Visualizing Data · Fall 2026/2027 · Group 14

TerraGuard is a fictional Portuguese startup founded in 2020. It provides early wildfire detection and monitoring with thermal drones. Founder and CEO Mei Chen is preparing the next investment round. She is assessing the first strategic cycle and deciding where to improve the core service and which capabilities to investigate in 2026–2030.

## Strategic questions

> Fewer fires are not enough. TerraGuard must focus on high-impact fires and extend its monitoring capabilities across the wildfire lifecycle.

| Question | Principal analytical scope |
| --- | --- |
| Q1. How do national outcomes compare with the assumed plan? | Compare recorded events, reported area and the overall mean with the three fictional investor targets. |
| Q2. What problem remains unresolved? | Compare how fires ≤100 ha and >100 ha contributed to the increase in overall mean fire size. |
| Q3. Which recorded causes combine high large-fire frequency and severity? | Compare counts with median reported hectares for events above 100 ha in 2021–2025. |
| Q4. Where, when and under which conditions do large fires concentrate? | Compare review districts, local alert windows and the joint weather and hazard distribution in 2021–2025. |
| Q5. What happens after large fires? | Track first observed linked reignitions following eligible large non-reignition parents in 2021–2025 with seven days of observation coverage. |

Use 2016–2020 as the reference, 2021–2025 as the cycle and 2026–2030 for proposed decisions. Large fires exceed 100 reported hectares. The fictional targets are −30% for recorded events and reported area, and 0% for overall mean fire size. Observed national changes were −41.85%, −32.53% and +16.03%. The >100 ha category supplied 90.82% of the increase in overall mean. Historical comparisons and sensitivity checks support Q3–Q5. The records describe national outcomes and cannot establish TerraGuard’s contribution, service effectiveness or financial return.

## Strategic opportunities

1. **Risk Intelligence & Prevention (Q3).** Investigate environmental risk intelligence and targeted preventive surveillance before fires. Recorded causes and severity guide feasibility assessment.
2. **Optimise Core (Q4).** Review existing detection coverage at fire onset using place, local alert timing and conditions.
3. **Post-Fire Monitoring (Q5).** Compare the feasibility of 48- and 72-hour thermal monitoring after reported incident end. The fixed cohort has 24 and 30 affected parents by these times among 330 eligible large parents.

The three opportunities connect evidence before, at and after fires. Each calls for feasibility assessment. [Five answers and their evidence](AVD_Group14/AVD_Group14_Work/Chapters/_04_explanatory.ipynb)

## Local reproduction

The final project uses `terraguard_dev_report`. Chapters 1–6 are approved. Power BI Desktop refresh, DAX execution and visual acceptance are pending. Keep the existing PDF in Work as a reference until final assembly is authorised.

Use the existing Dev Container or install the [pinned packages](requirements.txt) with `python -m pip install -r requirements.txt`. Preparation alone needs Python 3.11+ and DuckDB. Start each notebook with a fresh kernel from its folder or the project root.

1. Run `python AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Data.py` from the repository root. The [script](AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Data.py) resolves the data folder relative to its own location. It reuses both CSVs, downloads only missing files from Zenodo v3 and checks their published MD5s. It resolves parents before filtering, then checks the event count, unique keys and UTC alert years before replacing the Parquet.

   All three files live in `AVD_Group14/AVD_Group14_Data/`.

   | Local file | Zenodo original or purpose |
   | --- | --- |
   | `AVD_Group14_Data_Fires_Raw.csv` | `FOGOS.csv` |
   | `AVD_Group14_Data_Fires_Raw_Metadata.csv` | `FOGOS-metadata.csv` |
   | `AVD_Group14_Data_Fires.parquet` | Processed events for both notebooks and Power BI |

   To reuse a local release, keep the CSV contents unchanged and use the local names above. If a checksum fails, the script stops before replacing the approved dataset.
2. Run [Exploration](AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Notebook.ipynb) to reproduce the discovery evidence. [Explanation](AVD_Group14/AVD_Group14_Work/Chapters/_04_explanatory.ipynb) also runs independently once the dataset exists. The exploratory notebook also runs with just the artefacts and data folders side by side. The explanatory notebook uses Work/Support.
3. Review the [field register](AVD_Group14/AVD_Group14_Work/Reference/PROCESSED_FIELDS.tsv) and the notebook checks before using figures in the manuscript.

The full release has 824,488 events from 1980 to 2025. The shared table has 69,834 reference and 40,610 cycle records. Only 2016–2025 enters analysis. UTC alert year sets the period. Lisbon local alert time supports staffing analysis. The 2026–2030 period is prospective.

## Power BI data connection

Open the [Power BI project](AVD_Group14/AVD_Group14_Work/PowerBI/TerraGuard2030/TerraGuard2030.pbip) with the adjacent Report and SemanticModel directories intact. In Windows Power BI Desktop, choose **Transform data → Edit parameters**. Set `pFiresPath` to the absolute local filename ending in `AVD_Group14\AVD_Group14_Data\AVD_Group14_Data_Fires.parquet`. The shipped example assumes a checkout at `C:\TerraGuard`. Apply changes, refresh the Import model and run the [acceptance query](<AVD_Group14/AVD_Group14_Work/PowerBI/TerraGuard2030/TerraGuard2030.SemanticModel/DAXQueries/Query 1.dax>) in DAX Query View. Compare the results with [the executive definitions](AVD_Group14/AVD_Group14_Work/Reference/SEMANTIC_MODEL_MEASURE_CATALOGUE.md).

Use **Fit to page** and check the national changes, slopegraph labels and follow-up windows. After acceptance, save a local PBIX with the imported data. Open a copy offline on a second Windows profile and inspect the page before refreshing. Only a refresh requires the local source file. Keep caches, local paths and the imported data private.

## Reading order and delivery

The [business](AVD_Group14/AVD_Group14_Work/Chapters/_01_business.md) and [data](AVD_Group14/AVD_Group14_Work/Chapters/_02_data.md) outlines precede exploration and explanation. Read [The Page](AVD_Group14/AVD_Group14_Work/Chapters/_05_page.md) for the executive decision. [Conclusions](AVD_Group14/AVD_Group14_Work/Chapters/_06_conclusion.md) and [appendices](AVD_Group14/AVD_Group14_Work/Chapters/_07_appendices.md) close the report.

The final delivery area is `AVD_Group14/`. Use `AVD_Group14_Artefacts/` for the Python script, notebook and eventual Desktop PBIX, and `AVD_Group14_Data/` for the Parquet. Reserve `AVD_Group14_Report.docx` and `AVD_Group14_Report.pdf` for approved assembly. Keep `AVD_Group14_Work/` and `_01_documentation/` outside Moodle. The working folder holds chapter sources, figures, Power BI source and earlier implementations in `Previous/`. The current build runs independently of that historical folder.

The shared table contains linkable event keys and exact times. Keep all generated data local. Exclude course assets, practice projects, other groups’ presentations, historical binaries and working caches from the package.

## Attribution

Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira (2026), *Portuguese Rural Fire Database (PRFD), 1980–2025*, version 3. The records originate from ICNF/SGIF. Group 14 selected the study years and analysis fields, renamed columns, derived analytical bands and validated parent links. [Zenodo source release](https://doi.org/10.5281/zenodo.24064308) · [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
