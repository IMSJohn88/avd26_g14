# TerraGuard 2030 — Beyond Early Detection

NOVA IMS · Analyzing and Visualizing Data · Fall 2026/2027 · Group 14

TerraGuard is a fictional Portuguese startup founded in 2020. It provides early wildfire detection and monitoring with thermal drones. Founder and CEO Mei Chen is preparing the next investment round. She is assessing the first strategic cycle and deciding where to improve the core service and which capabilities to investigate in 2026–2030.

## Strategic questions

> Fewer fires are not enough. TerraGuard must focus on high-impact fires and extend its monitoring capabilities across the wildfire lifecycle.

| Question | Principal analytical scope |
| --- | --- |
| Q1. Are we meeting the plan? | Compare national recorded events, reported area and overall mean fire size against fictional targets in both periods. |
| Q2. What problem remains unresolved? | Compare how fires ≤100 ha and >100 ha contributed to the increase in overall mean fire size. |
| Q3. Why do large fires occur? | Compare mean size by retrospective recorded cause for fires >100 ha in 2021–2025. |
| Q4. Where, when and under what conditions do large fires occur? | Compare district, local alert month, weekday and individual hour counts and conditional environmental rates in 2021–2025. |
| Q5. What happens after large fires? | Track first observed linked reignitions following eligible large non-reignition parents in 2021–2025 with seven days of observation coverage. |

Use 2016–2020 as the reference, 2021–2025 as the cycle and 2026–2030 for proposed decisions. Large fires exceed 100 reported hectares. The fictional targets are −30% for recorded events and reported area, and 0% for overall mean fire size. Observed national changes were −41.85%, −32.53% and +16.03%. The >100 ha category supplied 90.82% of the increase in overall mean. Historical comparisons and sensitivity checks support Q3–Q5. The records describe national outcomes and cannot establish TerraGuard’s contribution, service effectiveness or financial return.

## Strategic conclusion

1. **Risk Intelligence & Prevention (Q3).** Investigate environmental risk intelligence and targeted preventive surveillance before fires. Recorded causes and severity guide feasibility assessment.
2. **Optimise Core (Q4).** Review existing detection coverage at fire onset using place, local alert timing and conditions.
3. **Post-Fire Monitoring (Q5).** Compare the feasibility of 48- and 72-hour thermal monitoring after reported incident end. The fixed cohort has 24 and 30 affected parents by these times among 330 eligible large parents.

The three opportunities connect evidence before, at and after fires. Each calls for feasibility assessment. [Five answers and their evidence](_02_notebooks/_03_nb_explanation.ipynb)

## Get started

Work on `terraguard_dev_integration` in [IMSJohn88/avd26_g14](https://github.com/IMSJohn88/avd26_g14). To obtain the shared version:

```bash
git clone --branch terraguard_dev_integration https://github.com/IMSJohn88/avd26_g14.git
```

For the notebooks, start Docker and open the repository in VS Code with the Dev Containers extension. Run **Dev Containers: Reopen in Container**. The configuration starts the Compose `py_service` from Python 3.13, installs the pinned [requirements](requirements.txt) and mounts the checkout at `/workspace`. Open the notebooks with the container’s Python kernel. Power BI Desktop runs separately on Windows.

## Reading order and local reproduction

Start here, then read **Dataset → Exploration → Explanation → Power BI**. Run the notebooks in that order to reproduce the analysis. Run them from the repository root or notebook folder using the container kernel.

For local preparation, create `_01_data/_01_raw/` and `_01_data/_02_processed/` if needed. Download `FOGOS.csv` and `FOGOS-metadata.csv` from the exact v3 release and place both files in `_01_data/_01_raw/`. Allow roughly **1.2 GB** for the data layers, plus temporary and Docker space. [Zenodo v3 release](https://doi.org/10.5281/zenodo.24064308)

| Order | Component | Inputs and outputs |
| --- | --- | --- |
| 1 | [Dataset](_02_notebooks/_01_nb_dataset.ipynb) | Verifies the two CSV files and creates or validates the complete `fogos.parquet` and the analytical `fogos_analysis.parquet` in `_01_data/_02_processed/`. The complete release covers 824,488 events and 136 fields in 1980–2025. The analytical layer retains 528,809 events from 2000–2025. |
| 2 | [Exploration](_02_notebooks/_02_nb_exploration.ipynb) | Uses the prepared Parquets and the published BI extract to trace systematic and targeted findings to the selected questions. The complete file supports parent lookup. |
| 3 | [Explanation](_02_notebooks/_03_nb_explanation.ipynb) | Reads the published BI extract and reconciles the five answers, Baseline designs, Q1/Q2 refinement and recommendations. |
| 4 | [Power BI](_03_reports/TerraGuard2030/TerraGuard2030.pbip) | Opens the editable report and semantic model. The import reads the published BI extract directly. |

Raw and processed data stay local. The **53.7 MB** `_01_data/_03_bi/fact_fires.parquet` is the sole versioned dataset. Use the existing copy for notebook reconciliation. An intentional export builds a separate local candidate. [BI field dictionary](_05_documentation/BI_FIELD_DICTIONARY.md) · [Intentional export procedure](#intentional-bi-export)

## Intentional BI export

Use the published Parquet for routine report refresh and notebook reconciliation. To build a local export candidate, prepare both Parquets with the dataset notebook and run the existing export entry point from the repository root in the pinned environment.

```bash
PYTHONPATH=_04_src python - <<'PYTHON'
from pathlib import Path

from _01_common import ANALYTICAL_PARQUET, COMPLETE_PARQUET
from _32_bi_export import export_fact_fires

destination = Path(".tmp/terraguard-export/fact_fires.parquet")
destination.parent.mkdir(parents=True, exist_ok=True)
audit = export_fact_fires(ANALYTICAL_PARQUET, COMPLETE_PARQUET, destination)
print(f"{audit['rows']:,} rows and {audit['columns']} columns in {destination}")
PYTHON
```

The exporter validates the staged file before replacing this local destination. The analytical Parquet supplies the events and the complete Parquet supplies the parent lookup. Expect 528,809 rows and 68 fields. Review the audit before any user-managed replacement of the published file.

## Power BI data connection

`TerraGuard2030.pbip` is the editable project. Keep the report and semantic model folders together. Dated PBIX snapshots may still use the original published data URL. If that path is retired, update the source in a separate copy before refreshing. Open the PBIP in a current Windows Power BI Desktop with enhanced PBIR and TMDL support. Refresh when the cache is absent or the published source needs to be reloaded, and choose **Anonymous** credentials when prompted. The model imports `_01_data/_03_bi/fact_fires.parquet` relative to `pRepositoryURL` and rebuilds the calculated Q5 table. Local data preparation is independent of report refresh. [Open TerraGuard2030.pbip](_03_reports/TerraGuard2030/TerraGuard2030.pbip) · [Desktop validation](_02_notebooks/_03_nb_explanation.ipynb#power-bi-desktop-verification)

```text
https://raw.githubusercontent.com/IMSJohn88/avd26_g14/terraguard_dev_integration/
```

## Current status and remaining work

The five-question notebooks, semantic model and ten-chart **Baseline** are implemented. **Refined** and **Refined Alternate** provide the explanatory charts and same-evidence alternatives.

| Executive page | Use |
| --- | --- |
| **The Page - Overview** | Default landing page and the integrated academic executive story. It presents both sides of the investment case and the three lifecycle actions in one static composition for the academic PDF. |
| **The Page - Detail** | Live evidence exploration. Before, During and After expand one stage at a time beside the shared investment case. During adds independent local-alert rankings and the full month–hour and weekday–hour matrices. |
| **The Page - Vision** | Closing presentation page. It sets out which services to improve or investigate in 2026–2030 and the evidence behind each decision. |

The PBIR files, visual bindings and TMDL passed static validation. The temporal rankings reconcile to the published extract. Desktop rendering, bookmark execution and PDF export still require acceptance on Windows. The presentation and final academic report remain outstanding. [Executive design and rankings](_02_notebooks/_03_nb_explanation.ipynb#final-executive-story) · [Desktop acceptance](_02_notebooks/_03_nb_explanation.ipynb#power-bi-desktop-verification) · [Academic requirements and deadlines](AGENTS.md#academic-evidence-and-delivery)

## Repository structure

```text
.devcontainer/ and docker/   Reproducible development environment
_00_references/ and PBI_CLASS/  Local academic references and separate practice project
_01_data/                   Local raw and processed data, plus the published BI fact table
_02_notebooks/              Dataset, exploration and explanation
_03_reports/TerraGuard2030/  PBIP report, semantic model and saved DAX query
_04_src/                    Shared metrics and notebook support modules
_05_documentation/          BI field dictionary and Story Overview briefing PDF
```

## Attribution

Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira (2026), *Portuguese Rural Fire Database (PRFD), 1980–2025*, version 3. The records originate from ICNF/SGIF. Group 14 selected the study years and BI fields, renamed columns, derived analytical bands and validated parent links. [Zenodo source release](https://doi.org/10.5281/zenodo.24064308) · [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
