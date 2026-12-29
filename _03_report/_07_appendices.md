# Appendices

## A. Source access and reproducibility

Download `FOGOS.csv` and `FOGOS-metadata.csv` from the [original version 3 release](https://doi.org/10.5281/zenodo.24064308). Place both unchanged in `_01_data/_01_raw/`. Open the project in its [pinned environment](../requirements.txt) and run the [preparation notebook](../_02_notebooks/_01_nb_dataset.ipynb) from a fresh kernel. It verifies the release hashes and rebuilds the single local Parquet file from the CSVs.

| Supporting evidence | Location |
| --- | --- |
| Source coverage, missingness and quality treatment | Dataset notebook, Section 03 |
| Field purposes, types and null counts | [Processed field register](../_05_documentation/PROCESSED_FIELDS.tsv) |
| Parent matching, time windows and metric definitions | Dataset notebook, Sections 05–08 |
| Release checksums, lineage and analytical validation | [Stage A implementation record](../_05_documentation/STAGE_A_IMPLEMENTATION.md) |

## B. Chapter 3 supporting evidence

The [exploratory notebook](_03_exploratory.ipynb#supplement--reproduction-and-sensitivity-checks) ends with the period checks, recorded and estimated area comparison, original cause groups, local alert distributions, environmental denominators and follow-up checks. The [evidence register](../_05_documentation/STAGE_C_EVIDENCE.md) links each question to its proposed figure and lists the historical visual alternatives.
