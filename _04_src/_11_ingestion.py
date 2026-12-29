"""Verify the PRFD release and type the full CSV in memory."""

import csv
import hashlib

import pandas as pd

from _01_common import quoted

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


def materialise_release(con, source_rows):
    """Use a transient typed table for release-wide QA and linkage."""
    con.execute("CREATE TEMP TABLE fires AS SELECT * FROM typed_fires")
    counts = con.sql("""
        SELECT count(*), count(distinct Codigo), min(Ano), max(Ano), max(DHInicio)
        FROM fires
    """).fetchall()[0]
    assert counts[:4] == (source_rows, source_rows, 1980, 2025)
    assert counts[4].isoformat() == "2025-12-31T18:10:00+00:00"
    return counts[0]
