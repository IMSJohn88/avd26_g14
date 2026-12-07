# AVD wildfire data project

NOVA IMS · Analyzing and Visualizing Data · 2026/2027

This project uses the Portuguese Rural Fire Database (PRFD v3) for mainland
Portugal. Place the release's FOGOS event CSV and its field dictionary at
`_02_data/_01_raw/FOGOS.csv` and `_02_data/_01_raw/FOGOS-metadata.csv`.
The preparation notebook verifies the release checksums.
[PRFD v3 release](https://doi.org/10.5281/zenodo.24064308)

## Reproduce the data preparation

Open the project's VS Code dev container, which uses the Docker Compose service
`py_service`. Run the notebook from the repository root in that container.

```bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=900 _03_notebooks/_00_nb_data_preparation.ipynb
```

From the host, use the existing Compose service.

```bash
docker compose -f docker/docker-compose.yml exec py_service jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=900 _03_notebooks/_00_nb_data_preparation.ipynb
```

For a local Python 3.13 environment, first install the pinned packages with
`python -m pip install -r requirements.txt`.

The notebook reads the CSV as text, applies explicit types and writes two
Zstandard Parquet files. It validates both files before replacing the local
outputs.

| Local file | Purpose |
| --- | --- |
| `_02_data/_02_processed/fogos_processed.parquet` | Complete prepared source, 824,488 events and 136 fields |
| `_02_data/_03_bi/fogos.parquet` | Shared local input for analytical notebooks and the future Power BI report, 824,488 events and 53 fields |
| `_05_analysis/_00_data_profiling.html` | Existing local sample report. Set `generate_profile = True` in the notebook to regenerate it. |

The raw files, generated Parquets and profile are Git-ignored. The BI file
requires explicit approval before publication. See the dataset assessment for
the field selection, validation checks and publication review.
[Dataset assessment](_09_documentation/_00_data_assessment.md)
