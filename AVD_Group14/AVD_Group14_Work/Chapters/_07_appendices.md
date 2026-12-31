# Appendices

## A. Source access and reproducibility

Run the [preparation script](../../AVD_Group14_Artefacts/AVD_Group14_Data.py) with DuckDB installed. It reuses the original files cached as `AVD_Group14_Data_Fires_Raw.csv` and `AVD_Group14_Data_Fires_Raw_Metadata.csv` in `AVD_Group14_Data/` or downloads them from the [version 3 release](https://doi.org/10.5281/zenodo.24064308). It checks both published hashes and builds `AVD_Group14_Data/AVD_Group14_Data_Fires.parquet`.

| Supporting evidence | Location |
| --- | --- |
| Source coverage, missingness and quality treatment | Chapter 2 and the field register |
| Field purposes, types and null counts | [Processed field register](../Reference/PROCESSED_FIELDS.tsv) |
| Parent matching, time windows and metric definitions | Preparation script and the exploratory supplement |
| Release checksums and population checks | Preparation script, `verify` and `main` |

## B. Exploratory checks

The [exploratory supplement](../../AVD_Group14_Artefacts/AVD_Group14_Notebook.ipynb) contains the annual sensitivity, coverage checks, cause detail, FWI bands, environmental matrix and parent follow-up audit.
