# TerraGuard 2030 · Project instructions

This is NOVA IMS AVD Group 14’s **TerraGuard 2030 — Beyond Early Detection**. Use English. The [README](README.md) is the entry point and the authority for current status. Read the [academic requirements](_09_documentation/ACADEMIC_DELIVERY.md), project handout, Mei Chen’s persona and relevant teaching materials before changing the academic deliverables.

## Workflow and branch

- Work only on `terraguard_dev_integration`. Check the branch and inspect the working tree read-only before editing. If the branch differs, stop and report it. The user controls all Git operations that change repository state, including staging, commits and pushes.
- Preserve user edits. Work in small, authorised phases and obtain review before starting a new phase. Report assumptions, validation and limitations. Save and close Power BI Desktop before external PBIR or TMDL edits. Record static checks and Desktop runtime checks separately.
- Use relative paths, the existing Docker and Dev Container setup and pinned dependencies. Prefer readable DuckDB SQL for ingestion, filtering and aggregation and Python for statistical or visual work where it simplifies the task.

## Architecture and reproducibility

- `_03_notebooks/_01_nb_dataset.ipynb` documents the source, prepares and validates the data and defines M01–M08. `_08_src/_02_metrics.py` is their shared computational implementation.
- `_03_notebooks/_02_nb_exploration.ipynb` retains systematic and targeted EDA and the evidence leading to each approved question.
- `_03_notebooks/_03_nb_explanation.ipynb` records the approved case, Power BI export and reconciliation, the visual refinement method and the narrative and recommendations. Keep academically useful code, outputs and before-and-after evidence.
- Keep notebooks independently runnable from the repository root or notebook folder. Use `_08_src/` for supporting logic. Prefix shared modules with `_0x_`, dataset modules with `_1x_`, exploration modules with `_2x_` and explanation modules with `_3x_`. Shared modules must be independent of notebook-specific modules. Reuse existing definitions and keep inputs explicit.
- Preserve the original FOGOS CSV and dictionary in `_02_data/_01_raw/`. Keep the lossless complete Parquet and analytical projection in `_02_data/_02_processed/`. The sole data publication exception is `_02_data/_03_bi/fact_fires.parquet`. It comes from the analytical Parquet, with the complete release used for validated parent linkage. Preserve the `pRepositoryURL` connection, data attribution and filter semantics. [BI field dictionary](_09_documentation/BI_FIELD_DICTIONARY.md)

## Analytical definitions

- Use the 2000–2025 analytical series for historical context and diagnostics. Keep 2016–2020 as the reference and 2021–2025 as the cycle. Document any narrower population and its denominator. Assign parent-link periods by the child alert and use the complete source for the lookup.
- Count distinct SGIF events, including reignitions. M02 counts distinct cause-code 711 records. Report usable cause coverage and leave M02 unavailable when there are no usable cause codes. Count new fires only when non-reignition is established. Keep unknown status, missing classification and indeterminate classification distinct.
- Use nonnegative reported burned area as primary and estimated area for sensitivity. Preserve valid zeroes, missing values and original size classes. Use strictly above 100 reported ha for large-fire metrics and document any alternative threshold. Retain reported and estimated duration, relevant timestamps and response intervals. Distinguish recorded alerts from ignition.
- Keep the approved Big Idea, questions and capability priorities. Label investor expectations as fictional. Use national records for observed outcomes. Claims about TerraGuard’s impact, operational or commercial performance, causation and preventive effectiveness require separate evidence.

## Power BI and visual standards

- Every report page uses 1920 × 1080 Full HD landscape, Fit to page and standard built-in visuals. The report excludes Python/R visuals, embedded analytical chart images, SVG chart workarounds and third-party visuals. Python remains available for notebook analysis and figures.
- Maintain identical Baseline and Refined grids, chapter positions, heading hierarchy and outer styling. Use the exact four strategic questions in the [README](README.md#strategic-questions), with smaller green chapter labels and principal charcoal questions. Keep Baseline conventional and Refined explanatory. Preserve the distinction between those pages, alternative charts and executive storytelling.
- Use charcoal `#2B2B2B`, green `#2E8B57` and restrained neutrals. Mei prefers short text, trustworthy benchmarks, slopegraphs and clear headline numbers. Choose chart types for the question. Finished charts use action titles, numerical reasons, descriptive titles, units and sources. Include an explicit decision-oriented annotation and tie executive recommendations to evidence visible on the page.
- Keep the report’s approved scopes, reusable measures and validation benchmarks. Preserve the analytical visuals and decisions through the eight-step course method. Test any alternative with the same question and numbers and record its advantages and limitations. [Power BI guide](_09_documentation/POWER_BI_GUIDE.md)

## Sharing and data protection

Keep raw and intermediate data, credentials, local caches, academic references and the separate `PBI_CLASS/` practice project outside the shared Git contents. Treat notebook outputs and report artefacts as potentially public. Preserve source permissions and attribution, avoid exposing record identifiers in shared displays, and obtain explicit approval before publishing or transmitting project data. Retain reference examples in their teaching role.
