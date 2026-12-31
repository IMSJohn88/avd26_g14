"""Repository paths and the notebooks' DuckDB connection settings."""

from pathlib import Path

import duckdb

PROJECT = Path(__file__).resolve().parents[2]
FIRES = PROJECT / "AVD_Group14_Data" / "AVD_Group14_Data_Fires.parquet"


def open_connection(*, temp_directory=None):
    config = {"threads": 4, "memory_limit": "4GB", "TimeZone": "UTC"}
    if temp_directory is not None:
        config["temp_directory"] = temp_directory
    return duckdb.connect(config=config)


def quoted(field):
    return '"' + field.replace('"', '""') + '"'


def quoted_value(value):
    return "'" + str(value).replace("'", "''") + "'"
