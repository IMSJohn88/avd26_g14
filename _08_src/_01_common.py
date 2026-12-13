"""Repository paths and the notebooks' DuckDB connection settings."""

from pathlib import Path

import duckdb

COMPLETE_PARQUET = Path("_02_data/_02_processed/fogos.parquet")
ANALYTICAL_PARQUET = Path("_02_data/_02_processed/fogos_analysis.parquet")


def open_connection(*, temp_directory=None):
    config = {"threads": 4, "memory_limit": "4GB", "TimeZone": "UTC"}
    if temp_directory is not None:
        config["temp_directory"] = temp_directory
    return duckdb.connect(config=config)


def quoted(field):
    return '"' + field.replace('"', '""') + '"'


def quoted_value(value):
    return "'" + str(value).replace("'", "''") + "'"
