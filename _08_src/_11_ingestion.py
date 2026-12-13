"""Verify the PRFD release and read or create its lossless Parquet snapshot."""

import csv
import hashlib
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from _01_common import quoted

VALIDATED_COMPLETE_SHA256 = (
    "a09838c9f507e24189b5b7734365c96f17da0e5fd3922edbedb9d3aa7c71b449"
)

PUBLISHED_MD5 = {
    "FOGOS.csv": "cc7a8dec7aa6c661b61e4737fc3d3031",
    "FOGOS-metadata.csv": "c9ae2f3beec2135c61af65eb5e11f67b",
}


def file_digest(path, algorithm="sha256"):
    with path.open("rb") as source:
        return hashlib.file_digest(source, algorithm).hexdigest()


def verify_release(source_path, metadata_path):
    source_checks = []
    for path in (source_path, metadata_path):
        checksum = file_digest(path, "md5")
        if checksum != PUBLISHED_MD5[path.name]:
            raise ValueError(f"{path.name} differs from the published v3 release.")
        source_checks.append(
            {"file": path.name, "bytes": path.stat().st_size, "matches release": True}
        )
    return pd.DataFrame(source_checks)


def load_source(con, source_path, metadata_path):
    with source_path.open(encoding="utf-8", newline="") as source:
        reader = csv.reader(
            source, delimiter=",", quotechar='"', doublequote=True, strict=True
        )
        columns = next(reader)
        source_rows = 0
        for row in reader:
            if len(row) != len(columns):
                raise ValueError(
                    f"Incorrect number of fields near physical line {reader.line_num}."
                )
            source_rows += 1

    assert source_rows == 824_488
    assert len(columns) == len(set(columns)) == 136

    metadata = pd.read_csv(
        metadata_path, sep=";", encoding="utf-8", dtype=str, keep_default_na=False
    ).set_index("VARIABLE", verify_integrity=True)
    assert metadata.index.difference(columns).tolist() == ["geom"]
    assert not pd.Index(columns).difference(metadata.index).size

    con.sql(
        """
        SELECT *
        FROM read_csv(?, columns = ?, header = true, auto_detect = false,
                      delim = ',', quote = '"', escape = '"', encoding = 'utf-8',
                      strict_mode = true, ignore_errors = false, null_padding = false,
                      nullstr = '', allow_quoted_nulls = false)
        """,
        params=[str(source_path), dict.fromkeys(columns, "VARCHAR")],
    ).create_view("raw_fires")
    return columns, source_rows, metadata


def type_source(con, columns):
    con.execute("SET TimeZone = 'UTC'")
    con.execute("SET preserve_insertion_order = true")

    integer_columns = """
    Ano Dia Mes Hora Tempo1Intervencao TempoResolucao TempoRescaldo
    OriginouReacendimento Reacendimentos RCM Dist_CBS_m
    NIncSimulDistrito NIncSimulConcelho NIncSimulDistrito90 NIncSimulConcelho90
    NIncSimul500090 NIncSimul5000 NIncSimul5000_Estimado NIncSimulConcelho_Estimado
    NIncSimulDistrito_Estimado NIncSimul500090_Estimado NIncSimulConcelho90_Estimado
    NIncSimulDistrito90_Estimado VentoDirecao_vetor FRE Num_Pontos_FRP
    """.split()
    timestamp_columns = (
        "DHInicio DH1Intervencao DHResolucao DHConclusao DHFim DHFimEstimado".split()
    )
    decimal_columns_by_scale = {
        2: """
            CosN5Variedade FRE_GJ Effis_Muito_Baixa_perc Effis_Baixa_perc
            Effis_Média_perc Effis_Alta_perc Effis_Muito_Alta_perc
            PBSA_Muito_Baixa_perc PBSA_Baixa_perc PBSA_Média_perc
            PBSA_Alta_perc PBSA_Muito_Alta_perc
        """,
        5: "HorasExposicaoMedia AreaManchaModFarsite gpp_8d fapar lai ndvi evi ndii7",
        9: "x_20790 y_20790 AltitudeMedia DecliveMedio Rugosidade DendidadeRV DensidadeResidentes DensidadeEdificios",
        17: """
            x_3763 y_3763 Lat_4326 Lon_4326 DuracaoHoras DuracaoHorasEstimado
            Perigosidade DistIncSimul500090 DistIncSimul5000 Temperatura HumidadeRelativa
            VentoIntensidade VentoIntensidade_vetor VentoDirecao dc ffmc hFFMC
            MaxFFMCh_48h_PosExtincao MaxDC_48h_DiaPosExtincao
            MaxDMC_48h_PosExtincao MaxBUI_48h_PosExtincao gpp_acum_ms
        """,
        21: "AreaPov AreaMato AreaAgric AreaTotal AreaTotalEstimada AreaTotalIncSimul5000 AreaTotalIncSimul500090 dmc bui isi BAScore",
        24: "HaHora HaHoraEstimado fwi hFWI hISI MaxFWIh_48h_PosExtincao MaxISIh_48h_PosExtincao",
        30: "Precepitacao dsr",
    }
    decimal_scales = {
        field: scale
        for scale, names in decimal_columns_by_scale.items()
        for field in names.split()
    }
    conversions = {
        **dict.fromkeys(integer_columns, "INTEGER"),
        **dict.fromkeys(timestamp_columns, "TIMESTAMP WITH TIME ZONE"),
        **{
            field: f"DECIMAL({scale + 8},{scale})"
            for field, scale in decimal_scales.items()
        },
    }
    assert set(conversions) <= set(columns)
    assert len(conversions) == len(integer_columns) + len(timestamp_columns) + len(
        decimal_scales
    )
    types = {field: conversions.get(field, "VARCHAR") for field in columns}

    projection = ",\n".join(
        f"CAST({quoted(field)} AS {types[field]}) AS {quoted(field)}"
        for field in columns
    )
    con.sql(f"SELECT {projection} FROM raw_fires").create_view("typed_fires")
    return types, decimal_scales, timestamp_columns


def reconcile_complete_parquet(
    con, parquet_path, columns, source_rows, types, decimal_scales, timestamp_columns
):
    # A decimal key represents sign × significant digits × 10^power.
    con.execute("""
        CREATE OR REPLACE TEMP MACRO decimal_key_parts(mantissa, digits, exponent) AS
            CASE
                WHEN trim(digits, '0') = '' THEN '0'
                ELSE concat(
                    CASE WHEN starts_with(mantissa, '-') THEN '-' ELSE '' END,
                    trim(digits, '0'), 'e',
                    exponent - length(split_part(mantissa, '.', 2))
                        + length(digits) - length(rtrim(digits, '0'))
                )
            END
    """)
    con.execute("""
        CREATE OR REPLACE TEMP MACRO decimal_key(token) AS
            CASE WHEN token IS NULL THEN NULL ELSE
                decimal_key_parts(
                    split_part(lower(token), 'e', 1),
                    replace(ltrim(split_part(lower(token), 'e', 1), '+-'), '.', ''),
                    coalesce(CAST(nullif(split_part(lower(token), 'e', 2), '') AS INTEGER), 0)
                )
            END
    """)

    decimal_pattern = r"[+-]?[0-9]+([.][0-9]+)?([eE][+-]?[0-9]+)?"
    timestamp_pattern = (
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]{1,6})?Z"
    )
    checks = []
    for field in columns:
        source = f"s.{quoted(field)}"
        stored = f"p.{quoted(field)}"
        if field in decimal_scales:
            different = (
                f"NOT regexp_full_match({source}, '{decimal_pattern}') OR "
                f"decimal_key({source}) IS DISTINCT FROM decimal_key({stored}::VARCHAR)"
            )
        elif field in timestamp_columns:
            source_utc = (
                f"substr({source}, 1, 19) || '.' || "
                f"rpad(rtrim(split_part({source}, '.', 2), 'Z'), 6, '0') || 'Z'"
            )
            different = (
                f"NOT regexp_full_match({source}, '{timestamp_pattern}') OR "
                f"({source_utc}) IS DISTINCT FROM strftime({stored}, '%Y-%m-%dT%H:%M:%S.%fZ')"
            )
        else:
            different = f"{source} IS DISTINCT FROM {stored}::VARCHAR"
        checks.append(f"count(*) FILTER (WHERE {different})")

    complete_workspace = (
        nullcontext()
        if parquet_path.is_file()
        else TemporaryDirectory(dir=parquet_path.parent, prefix="tmp-")
    )
    with complete_workspace as work:
        staged = parquet_path
        if not parquet_path.is_file():
            staged = Path(work) / parquet_path.name
            con.table("typed_fires").write_parquet(str(staged), compression="zstd")
        complete_sha256 = file_digest(staged)
        reuses_validated_complete = (
            staged == parquet_path and complete_sha256 == VALIDATED_COMPLETE_SHA256
        )
        con.read_parquet(str(staged)).create_view("staged_fires", replace=True)
        staged_table = con.table("staged_fires")
        assert staged_table.columns == columns
        assert [str(dtype) for dtype in staged_table.types] == list(types.values())

        stored_rows = staged_table.count("*").fetchall()[0][0]
        assert stored_rows == source_rows
        mismatch_count = 0
        if not reuses_validated_complete:
            mismatches = con.sql(f"""
                SELECT {', '.join(checks)}
                FROM raw_fires AS s
                POSITIONAL JOIN staged_fires AS p
            """).fetchall()[0]
            differences = {field: n for field, n in zip(columns, mismatches) if n}
            if differences:
                raise ValueError(
                    f"CSV to Parquet reconciliation failed by column: {differences}"
                )
            mismatch_count = sum(mismatches)

        stored_years = con.sql(
            "SELECT DISTINCT Ano FROM staged_fires ORDER BY Ano"
        ).fetchall()
        assert [year for (year,) in stored_years] == list(range(1980, 2026))
        con.execute("DROP VIEW staged_fires")
        if staged != parquet_path:
            staged.replace(parquet_path)

    con.read_parquet(str(parquet_path)).create_view("fires", replace=True)
    parquet_bytes = parquet_path.stat().st_size
    conversion = pd.DataFrame(
        [
            {
                "CSV records": source_rows,
                "Parquet records": stored_rows,
                "columns in original order": len(columns),
                "years retained": len(stored_years),
                "value or NULL mismatches": mismatch_count,
                "value reconciliation": (
                    "Validated snapshot SHA-256 match"
                    if reuses_validated_complete
                    else "Full CSV comparison"
                ),
                "Parquet bytes": parquet_bytes,
                "Parquet MiB": round(parquet_bytes / 2**20, 2),
            }
        ]
    )
    return conversion, stored_rows, complete_sha256
