# TerraGuard 2030 — Beyond Early Detection

NOVA IMS · Analyzing and Visualizing Data · Fall 2026/2027 · Group 14

TerraGuard is a fictional Portuguese startup founded in 2020. It provides autonomous thermal-drone wildfire detection and monitoring under contracts with municipalities, forest owners’ associations and public-sector partners. The contracts define geographic coverage, monitoring periods and operating schedules. Founder and CEO Mei Chen is preparing the next investment round and deciding where to improve core detection and which services merit feasibility work in 2026–2030.

## Strategic questions

> Fewer fires are not enough. TerraGuard must evolve from detecting fires to prioritising, anticipating and monitoring the conditions and activities associated with the greatest wildfire impact.

| Chapter | Strategic question |
| --- | --- |
| Context | Are we meeting the strategic plan? |
| Tension | What problem remains unresolved? |
| Discovery | Where and under what conditions does the problem persist? |
| Strategic opportunity | How should TerraGuard extend its monitoring capabilities? |

The academic scenario assumes that from 2016–2020 to 2021–2025 recorded events and summed reported area would each fall by 30%, and that mean reported size among fires above 100 ha would stay flat or fall. The observed national changes were −41.85%, −32.53% and +20.18%, respectively. The fictional targets are illustrative. Assessing TerraGuard’s contribution, service effectiveness or financial return would require operational evidence. The [explanatory notebook](_03_notebooks/_03_nb_explanation.ipynb) gives the objective analytical questions, sensitivity checks and capability priorities.

## Get started

Work on `terraguard_dev_integration` in [IMSJohn88/avd26_g14](https://github.com/IMSJohn88/avd26_g14). To obtain the shared version:

```bash
git clone --branch terraguard_dev_integration https://github.com/IMSJohn88/avd26_g14.git
```

For the notebooks, start Docker and open the repository in VS Code with the Dev Containers extension. Run **Dev Containers: Reopen in Container**. The configuration starts the Compose `py_service` from Python 3.13, installs the pinned [requirements](requirements.txt) and mounts the checkout at `/workspace`. Open the notebooks with the container’s Python kernel. Power BI Desktop runs separately on Windows.

## Data and reproduction

FOGOS records rural fires in mainland Portugal. The full release spans **1980–2025**, with **824,488 events and 136 fields**. The analytical layer retains **528,809 events from 2000–2025**. The primary comparison uses **2016–2020** as the historical reference and **2021–2025** as the first strategic cycle. Use 2000–2015 for historical context and the complete release for parent-fire lookup.

| Order | Notebook | What to run or read |
| --- | --- | --- |
| 1 | [Dataset](_03_notebooks/_01_nb_dataset.ipynb) | Download the exact v3 `FOGOS.csv` and `FOGOS-metadata.csv` from the linked source release below. Put them in `_02_data/_01_raw/`. Run the notebook from the repository root or notebook folder. It checks the source files and creates or validates `fogos.parquet` and `fogos_analysis.parquet` in `_02_data/_02_processed/`. Section 06 defines the core metrics. |
| 2 | [Exploration](_03_notebooks/_02_nb_exploration.ipynb) | Use the two prepared Parquets. The saved figures and tables show how the exploratory findings led to four data-answerable questions. |
| 3 | [Explanation](_03_notebooks/_03_nb_explanation.ipynb) | Read the saved BI reconciliation, conventional and refined chart rationale, and recommendations. Run the export cells only when intentionally rebuilding `fact_fires.parquet` from the prepared files. These cells replace the local export after validation. |

The full data layers need roughly **1.2 GB** locally before staging and Docker space. The raw and intermediate files stay local. The **53.7 MB** BI export is the sole versioned dataset. The [BI field dictionary](_09_documentation/BI_FIELD_DICTIONARY.md) documents its grain, fields, missingness and linkage caveats.

## Power BI data connection

Open [TerraGuard2030.pbip](_06_reports/TerraGuard2030/TerraGuard2030.pbip) from the full project folder in a current Windows Power BI Desktop that can open enhanced PBIR and TMDL. If the local cache is absent, refresh the model. The import uses anonymous access to the published Parquet at `_02_data/_03_bi/fact_fires.parquet` through the `pRepositoryURL` parameter:

```text
https://raw.githubusercontent.com/IMSJohn88/avd26_g14/terraguard_dev_integration/
```

Select **01 - Baseline** for the conventional comparisons and **02 - Refined** for the explanatory versions. Use the [Power BI guide and validation queries](_09_documentation/POWER_BI_GUIDE.md) to check the import, grouped cause shares and visual rendering.

## Current status and remaining work

The data preparation, exploration, business scenario, questions, BI export and semantic model are implemented. The Baseline and Refined pages are implemented in a shared 1920 × 1080 native layout. The current report definitions and published data have passed static and numerical checks. **The current visual revision still needs group approval in Power BI Desktop.**

- **Required** · Review and polish the analytical pages as needed, build the main executive story page, prepare the preliminary presentation and submit the academic PDF with reproducible artefacts. [Academic requirements and deadlines](_09_documentation/ACADEMIC_DELIVERY.md)
- **Planned enhancements** · Evaluate a native matrix-based Q2 waffle with exact small-share labels, select a second same-evidence alternative and build the Alternatives page for optional extra credit. The planned second executive page will tell the same story with a different composition. The waffle is preferred for the main executive version and grouped bars are a candidate for the second. Both compositions remain open.
- **Stretch goals** · Wildfire Explorer and Strategic Opportunities.

## Repository structure

```text
.devcontainer/ and docker/   Reproducible development environment
_01_references/ and PBI_CLASS/  Local academic references and separate practice project
_02_data/                   Local raw and processed data, plus the published BI fact table
_03_notebooks/              Dataset, exploration and explanation
_05_analysis/               Reserved for generated analysis outputs
_06_reports/TerraGuard2030/  PBIP report, semantic model and saved DAX query
_08_src/                    Shared metrics and notebook support modules
_09_documentation/          BI dictionary, Power BI guide and academic requirements
```

## Attribution

Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira (2026), *Portuguese Rural Fire Database (PRFD), 1980–2025*, version 3. The records originate from ICNF/SGIF. Group 14 selected the study years and BI fields, renamed columns, derived analytical bands and validated parent links. [Zenodo source release](https://doi.org/10.5281/zenodo.24064308) · [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
