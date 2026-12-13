# AVD wildfire data project

NOVA IMS · Analyzing and Visualizing Data · Fall 2026/2027 · Group 14

The group is redefining the analytical approach.

## Dataset

The source is the **Portuguese Rural Fire Database (PRFD), 1980–2025**, version 3, by Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco Pereira. It draws on mainland Portugal's official rural fire records from the Institute for Nature Conservation and Forests (ICNF). [Zenodo release](https://zenodo.org/records/24064308) · [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)

Keep the original `FOGOS.csv` and `FOGOS-metadata.csv` in `_02_data/_01_raw/`.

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
