# TerraGuard 2030 — Beyond Early Detection

NOVA IMS · Analyzing and Visualizing Data · Fall 2026/2027 · Group 14

TerraGuard is a fictional Portuguese technology startup established in 2020. Its existing service provides autonomous thermal-drone early wildfire detection and monitoring through contracts with municipalities, forest owners’ associations and public-sector partners. The contracts define geographic coverage, monitoring periods and operating schedules.

Founder and CEO Mei Chen is preparing the next investment round. She is reviewing the first strategic cycle and deciding where to improve core detection and which services merit investigation next.

> Fewer fires are not enough. TerraGuard must evolve from detecting fires to prioritising, anticipating and monitoring the conditions and activities associated with the greatest wildfire impact.

## Strategic timeline and scorecard

The prepared 2000–2025 series provides extended historical context. The 2016–2020 period is the historical benchmark. The case places TerraGuard’s founding and initial investor strategy in 2020. It compares the 2021–2025 first cycle with the benchmark and informs the 2026–2030 plan.

The fictional 2020 plan expected a 30% reduction in recorded fire frequency and summed reported burned area in 2021–2025 relative to 2016–2020, with no increase (change ≤0%) in mean reported size among fires above 100 ha. The two 30% targets express a round, ambitious reduction in frequency and environmental impact. The severity guardrail requires that large fires do not become larger on average. These expectations were constructed retrospectively for the academic case. They carry no status as genuine historical commitments, externally validated forecasts or actual company performance targets.

FOGOS records national wildfire outcomes in mainland Portugal. Attributing changes to TerraGuard or assessing its commercial or operational performance would require separate evidence. Against the full historical benchmark, event count fell 41.85%, summed reported area fell 32.53%, and mean size among >100 ha fires rose 20.18%. Two illustrative reductions were met, while the severity guardrail was missed. The [explanatory notebook](_03_notebooks/_03_nb_explanation.ipynb) documents the gaps and the sensitivity of the area result to 2017.

## Story and analytical questions

| Strategic chapter | Strategic question | Objective analytical question | Decision supported |
| --- | --- | --- | --- |
| Context | Are we meeting the strategic plan? | **Q1.** How did recorded fire frequency, summed reported burned area and mean size among fires above 100 hectares change from the historical benchmark to the first strategic cycle relative to the illustrative investor expectations? | Retain severity as a central strategic performance indicator. |
| Tension | What problem remains unresolved? | **Q2.** How did different fire-size categories contribute to recorded event frequency and total reported area across the two strategic periods? | Prioritise events by environmental impact alongside alert volume. |
| Discovery | Where and under what conditions does the problem persist? | **Q3.** Which districts experienced declining fire frequency but increasing reported area, and which increases persisted after removing each district's peak cycle year? | Review geographical, temporal and environmental priorities for the existing monitoring service. |
| Strategic opportunity | How should TerraGuard extend its monitoring capabilities? | **Q4.** Which recorded fire causes account for disproportionately high shares of environmental impact across the two strategic periods? | Investigate environmental risk intelligence and preventive surveillance, with scoped evaluation of complementary services. |

## Capability framework and priorities

1. **Optimise the core.** Improve intelligent early detection by reviewing geographic, seasonal and environmental coverage.
2. **Investigate extensions.** Assess environmental risk intelligence and preventive surveillance for consequential conditions and recorded cause groups.
3. **Evaluate complementary services.** Scope post-fire thermal monitoring after reported extinction for feasibility or a pilot. Investigate emergency response intelligence during incidents through partner consultation and workflow discovery.

## Analytical status and roadmap

- The [dataset notebook](_03_notebooks/_01_nb_dataset.ipynb) documents source validation, dataset preparation and the eight core metrics.
- The [exploration notebook](_03_notebooks/_02_nb_exploration.ipynb) preserves the systematic and targeted EDA and derives the four final questions. Exploratory development is complete.
- The [explanatory notebook](_03_notebooks/_03_nb_explanation.ipynb) records the approved business case, evidence, reproducible Phase 4A export and reconciliation. `_02_data/_03_bi/fact_fires.parquet` is the single 2000–2025 event-level input to Power BI and the only published data export planned for this repository. It is built from `fogos_analysis.parquet`, with the complete Parquet used only for parent linkage. The [BI field dictionary](_09_documentation/BI_FIELD_DICTIONARY.md) documents the projection and measure handoff.

Phase 4B will verify the Power BI import, create reusable measures and build the four baselines. The planned report pages are Baseline, Refined, Alternatives, The Page, Wildfire Explorer and optional Strategic Service Opportunities. The first four are the principal academic deliverables.

Project development takes place on `terraguard_dev_integration`. See [AGENTS.md](AGENTS.md) for phase approval, Git, methodological and data protection rules.

## Dataset

The source is the **Portuguese Rural Fire Database (PRFD), 1980–2025**, version 3, by Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira. It draws on mainland Portugal's official rural fire records from the Institute for Nature Conservation and Forests (ICNF). [Zenodo release](https://zenodo.org/records/24064308) · [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)

Keep the original `FOGOS.csv` and `FOGOS-metadata.csv` in `_02_data/_01_raw/`.

## Power BI data connection

Publish only `_02_data/_03_bi/fact_fires.parquet` as a regular Git file in [IMSJohn88/avd26_g14](https://github.com/IMSJohn88/avd26_g14). The file is prepared for manual publication. After it is available on GitHub, set the Power Query text parameter `pRepositoryURL` to the raw repository URL ending with the published branch, tag or commit and a slash. For publication from the integration branch, use:

```text
https://raw.githubusercontent.com/IMSJohn88/avd26_g14/terraguard_dev_integration/
```

Use the repository-relative path `_02_data/_03_bi/fact_fires.parquet` with `Web.Contents` and anonymous access. The [BI field dictionary](_09_documentation/BI_FIELD_DICTIONARY.md#github-connection) contains the Power Query example, refresh checks, full attribution and linkage considerations. The raw source and intermediate Parquet files stay ignored.

## Development environment

With Docker running, open the repository in VS Code with the Dev Containers extension. Run **Dev Containers: Reopen in Container** to open the existing `py_service` setup. The container opens the project at `/workspace` and uses the dependencies pinned in `requirements.txt`.

## Directory structure

```text
.devcontainer/           VS Code Dev Container configuration
docker/                  Docker and Compose configuration
_01_references/          Assignment, persona and teaching materials
PBI_CLASS/               Session 6 Power BI teaching project
_02_data/
  _01_raw/               Original FOGOS files
  _02_processed/         Prepared data
  _03_bi/                BI data
_03_notebooks/           Analysis notebooks
_05_analysis/            Generated analysis outputs
_06_reports/             Reports and presentations
_08_src/                 Reusable source code, if needed
_09_documentation/       Project notes and decisions
```
