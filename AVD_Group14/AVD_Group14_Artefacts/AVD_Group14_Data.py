"""Build the 2016–2025 TerraGuard event table. https://doi.org/10.5281/zenodo.24064308"""

import csv
import hashlib
from pathlib import Path
from shutil import copyfileobj
from urllib.request import urlopen

import duckdb

PROJECT = Path(__file__).resolve().parents[1]
DATA = PROJECT / "AVD_Group14_Data"
RAW = DATA / "AVD_Group14_Data_Fires_Raw.csv"
METADATA = DATA / "AVD_Group14_Data_Fires_Raw_Metadata.csv"
OUTPUT = DATA / "AVD_Group14_Data_Fires.parquet"
RELEASE = "https://zenodo.org/records/24064308/files/"
PUBLISHED_MD5 = {
    "FOGOS.csv": "cc7a8dec7aa6c661b61e4737fc3d3031",
    "FOGOS-metadata.csv": "c9ae2f3beec2135c61af65eb5e11f67b",
}


def source_file(name, path):
    """Reuse the original CSV or download a verified copy of the missing file."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".part")
        try:
            with urlopen(RELEASE + name + "?download=1", timeout=120) as remote, temporary.open(
                "wb"
            ) as target:
                copyfileobj(remote, target)
            verify(temporary, name)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    else:
        verify(path, name)
    return path


def verify(path, name):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "md5").hexdigest() != PUBLISHED_MD5[name]:
            raise ValueError(f"{name} does not match the Zenodo v3 release.")


# Keep the release's original precision. Source codes stay text to preserve leading zeroes.
REFERENCE = "2016–2020"
CYCLE = "2021–2025"
EXTREME_HECTARES = 1000
LOCAL_ZONE = "Europe/Lisbon"
SOURCE_FIELDS = {
    "Codigo": "sgif_event_id",
    "Ano": "alert_year",
    "Mes": "alert_month_utc",
    "Hora": "alert_hour_utc",
    "Tipo": "fire_type",
    "Distrito": "district",
    "Concelho": "municipality",
    "AreaTotal": "reported_area_ha",
    "AreaTotalEstimada": "estimated_area_ha",
    "ClasseArea": "source_size_class",
    "CodCausa": "cause_code",
    "TipoCausa": "cause_type",
    "GrupoCausa": "cause_group",
    "FonteAlerta": "alert_source",
    "Tempo1Intervencao": "intervention_minutes",
    "Dist_CBS_m": "station_distance_m",
    "NIncSimulDistrito": "simultaneous_fires_district",
    "NIncSimul500090": "nearby_fires_5km_90min",
    "DuracaoHoras": "reported_duration_hours",
    "DuracaoHorasEstimado": "estimated_duration_hours",
    "fwi": "daily_fwi",
    "hFWI": "hourly_fwi",
    "isi": "daily_isi",
    "Temperatura": "temperature_c",
    "HumidadeRelativa": "relative_humidity_pct",
    "VentoIntensidade": "wind_speed_kmh",
    "VentoDirecao": "wind_direction_deg",
    "Precepitacao": "precipitation_mm",
    "Perigosidade": "structural_hazard",
    "ndvi": "ndvi",
    "ndii7": "ndii7",
    "AltitudeMedia": "altitude_m",
    "DecliveMedio": "slope_pct",
    "Rugosidade": "ruggedness_m",
}
TIMESTAMPS = {
    "DHInicio": "alert_utc",
    "DH1Intervencao": "first_intervention_utc",
    "DHFim": "reported_end_utc",
}
SOURCE_SIZE_CODES = [
    "[Area-1]",
    "[Area1-10]",
    "[Area10-50]",
    "[Area-50-100]",
    "[Area100-500]",
    "[Area500-1000]",
    "[Area+1000]",
]
SOURCE_SIZE_LABELS = [
    "0–1",
    "1–10",
    ">10–50",
    ">50–100",
    ">100–500",
    ">500–1,000",
    ">1,000",
]
SIZE_LABELS = ["≤100 ha", ">100–1,000 ha", ">1,000 ha"]
SEASONS = ["Winter", "Spring", "Summer", "Autumn"]
# Keep the approved boundary labels and their display order.
BANDS = {
    "utc_hour_band": ("Hora", [6, 12, 18], ["00–05", "06–11", "12–17", "18–23"]),
    "fwi_band": ("fwi", [10, 20, 30, 50], ["<10", "10–<20", "20–<30", "30–<50", "≥50"]),
    "hazard_band": (
        "Perigosidade",
        [0, 1, 2, 3, 4],
        ["Below 0", "0–<1", "1–<2", "2–<3", "3–<4", "4–5"],
    ),
    "intervention_band": (
        "Tempo1Intervencao",
        [0, 1, 15, 30, 60, 120, 121],
        [
            "Negative",
            "0 min",
            "1–<15 min",
            "15–<30 min",
            "30–<60 min",
            "60–<120 min",
            "120 min",
            ">120 min",
        ],
    ),
}


def _position(column, labels):
    return f"list_position({list(labels)!r}, {column})::SMALLINT AS {column}_sort"


EXTRA_FIELDS = """
    Dia DHResolucao DHConclusao DHFimEstimado TempoResolucao
    TempoRescaldo AreaPov AreaMato AreaAgric Reacendimento
    OriginouReacendimento Reacendimentos HorasExposicaoMedia ModFarsite AreaManchaModFarsite
    RCM CosN5Variedade VentoIntensidade_vetor VentoDirecao_vetor dsr
    dc dmc ffmc bui hFFMC
    hISI NIncSimul5000 NIncSimul5000_Estimado NIncSimulDistrito_Estimado NIncSimul500090_Estimado
    gpp_8d gpp_acum_ms fapar lai evi
""".split()


def read_release(con, source, metadata):
    """Project the documented fields with the approved decimal and UTC types."""
    with metadata.open(encoding="utf-8-sig", newline="") as stream:
        register = {row["VARIABLE"] for row in csv.DictReader(stream, delimiter=";")}
    fields = [*SOURCE_FIELDS, *TIMESTAMPS, *EXTRA_FIELDS, "Reacendimento_IncendioPai"]
    if not register.issuperset(fields):
        raise ValueError("The release dictionary lacks a required field.")
    types = dict.fromkeys(fields, "VARCHAR")
    types.update(
        dict.fromkeys(
            "Ano Dia Mes Hora Tempo1Intervencao TempoResolucao TempoRescaldo OriginouReacendimento Reacendimentos RCM Dist_CBS_m NIncSimulDistrito NIncSimul500090 NIncSimul5000 NIncSimul5000_Estimado NIncSimulDistrito_Estimado NIncSimul500090_Estimado VentoDirecao_vetor".split(),
            "INTEGER",
        )
    )
    types.update(
        dict.fromkeys(
            "DHInicio DH1Intervencao DHResolucao DHConclusao DHFim DHFimEstimado".split(),
            "TIMESTAMP WITH TIME ZONE",
        )
    )
    types.update(dict.fromkeys("CosN5Variedade".split(), "DECIMAL(10,2)"))
    types.update(
        dict.fromkeys(
            "HorasExposicaoMedia AreaManchaModFarsite gpp_8d fapar lai ndvi evi ndii7".split(),
            "DECIMAL(13,5)",
        )
    )
    types.update(dict.fromkeys("AltitudeMedia DecliveMedio Rugosidade".split(), "DECIMAL(17,9)"))
    types.update(
        dict.fromkeys(
            "DuracaoHoras DuracaoHorasEstimado Perigosidade Temperatura HumidadeRelativa VentoIntensidade VentoIntensidade_vetor VentoDirecao dc ffmc hFFMC gpp_acum_ms".split(),
            "DECIMAL(25,17)",
        )
    )
    types.update(
        dict.fromkeys(
            "AreaPov AreaMato AreaAgric AreaTotal AreaTotalEstimada dmc bui isi".split(),
            "DECIMAL(29,21)",
        )
    )
    types.update(dict.fromkeys("fwi hFWI hISI".split(), "DECIMAL(32,24)"))
    types.update(dict.fromkeys("Precepitacao dsr".split(), "DECIMAL(38,30)"))
    # Explicit casts preserve missing values, timestamps and decimal scales.
    selection = ", ".join(
        f'CAST("{field}" AS {kind}) AS "{field}"' for field, kind in types.items()
    )
    con.execute(
        f"""
        CREATE TEMP TABLE fires AS
        SELECT {selection}
        FROM read_csv(?, header=true, all_varchar=true, delim=',', quote='"',
                      escape='"', nullstr='', allow_quoted_nulls=false, strict_mode=true)
    """,
        [str(source)],
    )


def quoted(field):
    return '"' + field.replace('"', '""') + '"'


def quoted_value(value):
    return "'" + str(value).replace("'", "''") + "'"


REIGNITION_CODE = "711"
LARGE_FIRE_HECTARES = 100
REIGNITION_PREDICATE = f"CodCausa = '{REIGNITION_CODE}'"
USABLE_CAUSE_CODE = "NULLIF(NULLIF(trim(CodCausa), ''), '0')"
REPORTED_HECTARES = "CASE WHEN AreaTotal >= 0 THEN AreaTotal END"


def large_fire_condition(cutoff=LARGE_FIRE_HECTARES, area="reported_ha"):
    return f"{area} > {cutoff}"


def create_events(con):
    """Expose the period and eligible area and cause expressions for aggregation."""
    con.sql(f"""
        SELECT *,
               CASE WHEN Ano BETWEEN 2016 AND 2020 THEN '{REFERENCE}'
                    WHEN Ano BETWEEN 2021 AND 2025 THEN '{CYCLE}' END AS period,
               {REPORTED_HECTARES} AS reported_ha,
               {USABLE_CAUSE_CODE} AS usable_cause_code
        FROM fires
    """).create_view("events", replace=True)


MISSING = "Missing (NULL)"


def intervals(field, bounds, labels):
    assert len(labels) == len(bounds) + 1 and bounds == sorted(set(bounds))
    cases = " ".join(
        f"WHEN {field} < {bound} THEN {quoted_value(label)}" for bound, label in zip(bounds, labels)
    )
    return f"CASE WHEN {field} IS NULL THEN '{MISSING}' {cases} ELSE {quoted_value(labels[-1])} END"


def source_size_classes(codes, labels):
    return (
        "CASE ClasseArea "
        + " ".join(
            f"WHEN {quoted_value(code)} THEN {quoted_value(label)}"
            for code, label in zip(codes, labels, strict=True)
        )
        + f" ELSE {quoted_value(MISSING)} END"
    )


FOLLOWUP_HOURS = 168


def create_parent_pairs(con):
    """Require a distinct earlier parent in the same district and municipality."""
    con.sql(f"""
        SELECT c.Codigo AS child_code, c.period, c.DHInicio AS child_alert,
               c.Distrito AS child_district, c.Concelho AS child_municipality,
               nullif(trim(c.Reacendimento_IncendioPai), '') AS parent_key,
               p.Codigo AS parent_code, p.DHInicio AS parent_alert,
               p.DHFim AS parent_end, p.DHFimEstimado AS estimated_parent_end,
               p.Distrito AS parent_district, p.Concelho AS parent_municipality,
               p.AreaTotal AS parent_area, p.DuracaoHoras AS parent_duration, p.fwi AS parent_fwi,
               p.ClasseArea AS parent_source_size
        FROM events c LEFT JOIN fires p
            ON nullif(trim(c.Reacendimento_IncendioPai), '') = p.Codigo
        WHERE c.{REIGNITION_PREDICATE}
    """).create_view("reignition_links", replace=True)

    con.sql("""
        SELECT *,
               CASE WHEN parent_end >= parent_alert AND parent_end < child_alert
                    THEN epoch(child_alert - parent_end)/3600 END AS reported_end_gap_h,
               CASE WHEN estimated_parent_end >= parent_alert AND estimated_parent_end < child_alert
                    THEN epoch(child_alert - estimated_parent_end)/3600 END AS estimated_end_gap_h
        FROM reignition_links
        WHERE parent_code IS NOT NULL AND parent_code <> child_code AND parent_alert < child_alert
          AND parent_district = child_district AND parent_municipality = child_municipality
    """).create_view("reignition_matched_pairs", replace=True)


def create_parent_followup(con):
    """Allow seven full days after each valid parent end, including cross-period links."""
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW parent_candidates AS
        SELECT p.*,
               epoch((SELECT max(alert_utc) FROM bi_fires) - reported_end_utc) / 3600 AS coverage_h,
               CASE WHEN reported_area_ha <= 1 THEN '1 · ≤1 ha'
                    WHEN reported_area_ha <= 10 THEN '2 · >1–10 ha'
                    WHEN reported_area_ha <= {LARGE_FIRE_HECTARES} THEN '3 · >10–100 ha'
                    WHEN reported_area_ha <= 1000 THEN '4 · >100–1,000 ha'
                    ELSE '5 · >1,000 ha' END AS parent_size_band
        FROM strategic_fires p
        WHERE NULLIF(TRIM(sgif_event_id), '') IS NOT NULL AND reported_area_ha >= 0
          AND alert_utc IS NOT NULL AND reported_end_utc >= alert_utc
          AND NULLIF(TRIM(district), '') IS NOT NULL AND NULLIF(TRIM(municipality), '') IS NOT NULL;

        CREATE OR REPLACE TEMP VIEW parent_timed_links AS
        SELECT parent_sgif_id AS parent_id, sgif_event_id AS child_id,
               reported_area_ha AS child_area, is_large AS large_child, post_end_gap_hours AS hours
        FROM bi_fires
        WHERE is_recorded_reignition AND parent_link_valid AND parent_end_timing_valid
          AND post_end_gap_hours > 0;

        CREATE OR REPLACE TEMP VIEW parent_seven_day_cohort AS
        SELECT p.*, MIN(l.hours) AS first_h, COUNT(l.child_id) AS links
        FROM parent_candidates p LEFT JOIN parent_timed_links l
             ON p.sgif_event_id = l.parent_id AND l.hours <= {FOLLOWUP_HOURS}
        WHERE p.has_usable_cause_code AND p.is_recorded_reignition IS FALSE
          AND p.coverage_h >= {FOLLOWUP_HOURS}
        GROUP BY ALL;
    """)


def prepare_events(con):
    """Match all children before limiting either parent or child to the report periods."""
    create_events(con)
    create_parent_pairs(con)
    # Snapshot links before restricting child years. Parent alerts may precede the cycle.
    con.execute("CREATE TEMP TABLE all_links AS SELECT * FROM reignition_links")
    con.execute(
        "CREATE OR REPLACE TEMP VIEW reignition_links AS SELECT * FROM all_links WHERE year(child_alert) BETWEEN 2016 AND 2025"
    )

    con.execute("""
        CREATE TEMP VIEW timed_reignition_links AS
        SELECT child_code, reported_end_gap_h,
               row_number() OVER (PARTITION BY period, parent_code ORDER BY child_alert, child_code) AS observed_rank
        FROM reignition_matched_pairs WHERE reported_end_gap_h IS NOT NULL
    """)
    con.execute("""
        CREATE TEMP TABLE parent_flags AS
        SELECT links.child_code,
               links.parent_key IS NOT NULL AS has_parent_key,
               links.parent_code AS parent_sgif_id,
               links.parent_code IS NOT NULL AS parent_exact_match,
               matched.child_code IS NOT NULL AS parent_link_valid,
               timed.reported_end_gap_h IS NOT NULL AS parent_end_timing_valid,
               timed.reported_end_gap_h AS post_end_gap_hours,
               timed.observed_rank = 1 AS is_first_timed_alert
        FROM reignition_links links
        LEFT JOIN reignition_matched_pairs matched USING (child_code)
        LEFT JOIN timed_reignition_links timed USING (child_code)
    """)
    retained = [f"events.{source} AS {name}" for source, name in SOURCE_FIELDS.items()]
    utc = [f"timezone('UTC', {source}) AS {name}" for source, name in TIMESTAMPS.items()]
    additional = "events.Reacendimento_IncendioPai AS source_parent_key, " + ", ".join(
        "events." + quoted(x) for x in EXTRA_FIELDS
    )
    bands = [f"{intervals(*spec)} AS {name}" for name, spec in BANDS.items()]
    selectors = ",\n            ".join([*retained, *utc, *bands])
    sort_fields = ",\n               ".join(
        [
            _position("strategic_period", ["2000–2015", REFERENCE, CYCLE]),
            _position("season_utc", SEASONS),
            _position("source_size_label", [*SOURCE_SIZE_LABELS, MISSING]),
            _position("size_band", [*SIZE_LABELS, MISSING]),
            *(
                _position(name, [*spec[2], MISSING])
                for name, spec in BANDS.items()
                if name != "utc_hour_band"
            ),
        ]
    )
    con.sql(f"""
        WITH labelled AS (
            SELECT {selectors}, {additional},
                   timezone({quoted_value(LOCAL_ZONE)}, DHInicio) AS alert_local,
                   period AS strategic_period,
                   CASE WHEN Mes IN (12, 1, 2) THEN 'Winter'
                        WHEN Mes BETWEEN 3 AND 5 THEN 'Spring'
                        WHEN Mes BETWEEN 6 AND 8 THEN 'Summer' ELSE 'Autumn' END AS season_utc,
                   {source_size_classes(SOURCE_SIZE_CODES, SOURCE_SIZE_LABELS)} AS source_size_label,
                   CASE WHEN reported_ha IS NULL THEN {quoted_value(MISSING)}
                        WHEN {large_fire_condition(EXTREME_HECTARES)} THEN {quoted_value(SIZE_LABELS[2])}
                        WHEN {large_fire_condition()} THEN {quoted_value(SIZE_LABELS[1])}
                        ELSE {quoted_value(SIZE_LABELS[0])} END AS size_band,
                   {large_fire_condition()} AS is_large,
                   {large_fire_condition(EXTREME_HECTARES)} AS is_extreme,
                   usable_cause_code IS NOT NULL AS has_usable_cause_code,
                   CASE WHEN usable_cause_code IS NOT NULL THEN {REIGNITION_PREDICATE} END AS is_recorded_reignition,
                   parents.* EXCLUDE (child_code)
            FROM events LEFT JOIN parent_flags parents ON events.Codigo = parents.child_code
        )
        SELECT *, CAST(alert_utc AS DATE) AS alert_date_utc,
               strftime(alert_utc, '%b') AS alert_month_name_utc,
               month(alert_local)::SMALLINT AS alert_month_local,
               hour(alert_local)::SMALLINT AS alert_hour_local,
               {sort_fields}
        FROM labelled
    """).create_view("linked_events")
    # Keep the child-period first alert distinct from the fixed parent-period cohort.
    con.execute("""
        CREATE TEMP TABLE bi_fires AS SELECT * FROM linked_events WHERE alert_year BETWEEN 2016 AND 2025;
        CREATE TEMP VIEW strategic_fires AS SELECT * FROM bi_fires;
    """)
    create_parent_followup(con)
    con.execute("""
        CREATE TEMP VIEW processed AS
        SELECT f.*, p.sgif_event_id IS NOT NULL AS eligible_parent_7d,
               p.first_h AS first_link_hours_7d,
               (SELECT max(DHInicio AT TIME ZONE 'UTC') FROM fires) AS observation_end_utc
        FROM bi_fires f LEFT JOIN parent_seven_day_cohort p USING (sgif_event_id)
    """)


def main():
    source = source_file("FOGOS.csv", RAW)
    metadata = source_file("FOGOS-metadata.csv", METADATA)
    draft = OUTPUT.with_suffix(".parquet.tmp")
    try:
        with duckdb.connect(config={"threads": 4, "TimeZone": "UTC", "memory_limit": "4GB"}) as con:
            read_release(con, source, metadata)
            prepare_events(con)
            con.sql("FROM processed ORDER BY sgif_event_id").write_parquet(
                str(draft), compression="zstd"
            )
            stats = (
                con.read_parquet(str(draft))
                .aggregate(
                    "count(*), count(distinct sgif_event_id), min(alert_year), max(alert_year)"
                )
                .fetchall()[0]
            )
            if stats != (110444, 110444, 2016, 2025):
                raise ValueError(f"Unexpected event count, key count or alert years: {stats}")
        draft.replace(OUTPUT)
    finally:
        draft.unlink(missing_ok=True)
    print(f"{stats[0]:,} distinct fires | {stats[2]}–{stats[3]} | {OUTPUT.name}")


if __name__ == "__main__":
    main()
