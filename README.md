# AVD wildfire data project

NOVA IMS · Analyzing and Visualizing Data · 2026/2027

**Beyond Fire Counts** supports TerraGuard Analytics' 2027 wildfire prevention
and preparedness priorities. The analysis uses the Portuguese Rural Fire
Database (PRFD v3) for mainland Portugal.
[PRFD v3 release](https://doi.org/10.5281/zenodo.24064308)

## Reproduce the analysis

Open the VS Code Dev Container (Compose service `py_service`) or install the
pinned packages in a local Python 3.13 environment using
`python -m pip install -r requirements.txt`. Run from the repository root.
Place the release files at `_02_data/_01_raw/FOGOS.csv` and
`_02_data/_01_raw/FOGOS-metadata.csv`.

1. Run the preparation notebook to verify the source checksums and create the
   local Parquet files. If `_02_data/_03_bi/fogos.parquet` already exists, run
   only section H in a fresh kernel to export or refresh the report projection.
2. Run the EDA and explanatory notebooks in order. Both read the 53-field
   analytical Parquet and export figures under `_05_analysis/`.

```bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=900 _03_notebooks/_00_nb_data_preparation.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 _03_notebooks/_01_nb_EDA.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 _03_notebooks/_02_nb_explanatory.ipynb
```

From the host, prefix each notebook command with
`docker compose -f docker/docker-compose.yml exec py_service`.
The optional YData report is disabled by default. Set `generate_profile = True`
in the preparation notebook to regenerate it locally.

| Local file | Purpose |
| --- | --- |
| `_02_data/_02_processed/fogos_processed.parquet` | Complete prepared source, 824,488 events × 136 fields |
| `_02_data/_03_bi/fogos.parquet` | Analytical notebook input, 824,488 events × 53 fields |
| `_02_data/_03_bi/fogos_report.parquet` | Validated Power BI source approved for public distribution, 824,488 events × 10 fields |
| `_05_analysis/_00_data_profiling.html` | Optional local sample profile |

The raw files, complete processed and analytical Parquets, and profile are
Git-ignored. The report Parquet is the approved dataset for publication.

## Connect Power BI to GitHub

After publication, set the Power Query text parameter `ReportParquetURL` to
the [raw GitHub report Parquet](https://raw.githubusercontent.com/IMSJohn88/avd26_g14/main/_02_data/_03_bi/fogos_report.parquet). Use Anonymous authentication,
Public privacy and Import storage mode. In Power BI Desktop, validate the
remote refresh and verify that `fact_fires` loads **824,488 rows and 10
columns**. The report source uses the URL without relying on a local path.
[Power Query definition and Desktop setup](_09_documentation/_05_powerbi_semantic_model.md#initial-build-in-power-bi-desktop)

## Report dataset attribution

The report Parquet is derived from the **Portuguese Rural Fire Database
(PRFD v3)**, created by **Rui Lopes Almeida, Sofia Cerasoli and Abílio Pacheco
Pereira** and distributed under **CC BY 4.0**. TerraGuard standardised field
names and types, normalised blanks and corrected one NUTS II spelling
variant. The report file projects ten fields from the analytical Parquet
and retains every source record, including repeated projected rows.
[PRFD v3 release](https://doi.org/10.5281/zenodo.24064308) ·
[CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)

The report projection excludes event identifiers, exact coordinates and
timestamps, municipality and parish, and operational and linkage fields.
Combinations of the retained values can still link distinctive events
to public source records.
[Dataset assessment](_09_documentation/_00_data_assessment.md) ·
[Power BI semantic model](_09_documentation/_05_powerbi_semantic_model.md)
