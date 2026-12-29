"""One event-grain contract for the three notebooks and the future local import."""

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from _01_common import quoted, quoted_value
from _02_metrics import (
    MISSING,
    REIGNITION_PREDICATE,
    create_events,
    intervals,
    large_fire_condition,
    source_size_classes,
)
from _04_parent_reignitions import (
    create_parent_pairs,
    create_parent_followup,
    first_alert_per_parent,
    parent_link_timing,
)

ANALYSIS_SELECTION = [
    (
        "Identification",
        "Codigo Tipo",
        "SGIF event key and recorded forest/agricultural fire type.",
        "A record key is distinct from an operational incident. Keep the key local.",
    ),
    (
        "Time",
        "Ano Mes Dia Hora DHInicio",
        "Alert calendar and UTC alert timestamp for historical patterns and seasonality.",
        "Alert time is the recorded reference point. Actual ignition time is unavailable.",
    ),
    (
        "Fire size",
        "AreaTotal AreaTotalEstimada ClasseArea",
        "Reported total hectares, estimated hectares for sensitivity, and the source size class.",
        "Zeroes stay in the data. Verify size-class derivation before applying it to either area measure.",
    ),
    (
        "Fire size",
        "AreaPov AreaMato AreaAgric",
        "Reported hectares of forest stands, shrublands and agricultural land.",
        "Agricultural area has an older coverage gap. Component and total definitions need checking.",
    ),
    (
        "Geography",
        "Distrito Concelho",
        "Harmonised district and municipality.",
        "Origin precision changes after 2000. Keys and timestamps can be linked to other records.",
    ),
    (
        "Fire causes",
        "CodCausa TipoCausa GrupoCausa",
        "Harmonised cause code and the cause type and group classifications.",
        "Coverage varies by period and classification level. Retain the all-event denominator.",
    ),
    (
        "Meteorology",
        "Temperatura HumidadeRelativa Precepitacao",
        "ERA5 alert-condition temperature, humidity and precipitation.",
        "Reanalysis estimates. Preserve humidity above 100% and the small negative precipitation values.",
    ),
    (
        "Meteorology",
        "VentoIntensidade VentoDirecao VentoIntensidade_vetor VentoDirecao_vetor",
        "Alert wind speed and direction, alongside resultant vector speed and direction.",
        "The scalar and resultant vector quantities have different definitions. Direction is circular.",
    ),
    (
        "Fire danger",
        "fwi dsr isi dc dmc ffmc bui",
        "Daily fire weather, severity, spread, moisture and buildup indices.",
        "Modelled indices for the point/date, with related components and distinct scales.",
    ),
    (
        "Fire danger",
        "hFWI hFFMC hISI RCM",
        "Hourly fire weather, fine-fuel moisture and spread indices, plus IPMA risk class.",
        "RCM has time coverage shifts and an unresolved −1 code. Keep daily and hourly measures distinct.",
    ),
    (
        "Environment",
        "AltitudeMedia DecliveMedio Rugosidade HorasExposicaoMedia Perigosidade",
        "Origin terrain, solar exposure and structural fire hazard.",
        "Hazard is structural. Its observed values include fractions and −1.",
    ),
    (
        "Environment",
        "ModFarsite AreaManchaModFarsite CosN5Variedade",
        "Origin fuel model, fuel patch area and COS land-use class variety.",
        "Coverage differs across periods. The dictionary describes class variety as a count, while values can be fractional.",
    ),
    (
        "Environment",
        "ndvi evi ndii7 gpp_8d gpp_acum_ms fapar lai",
        "Pre-fire MODIS greenness, moisture, productivity and canopy measures.",
        "Sensor coverage and composite timing vary. Accumulated GPP units are marked for verification.",
    ),
    (
        "Detection",
        "FonteAlerta",
        "Recorded alert source.",
        "Channel coverage changes over time. A channel describes the alert and provides limited evidence about detection.",
    ),
    (
        "Emergency response",
        "DH1Intervencao DHResolucao DHConclusao Tempo1Intervencao TempoResolucao TempoRescaldo",
        "First intervention, resolution and conclusion timestamps with recorded response intervals in minutes.",
        "Timestamp coverage varies. Investigate the 120-minute ceiling, zeroes and disagreements with timestamp gaps.",
    ),
    (
        "Emergency response",
        "Dist_CBS_m NIncSimulDistrito NIncSimulDistrito_Estimado NIncSimul5000 NIncSimul5000_Estimado",
        "Straight-line distance to nearest station and district/5 km simultaneous-fire counts using reported or estimated end times.",
        "Distance is a proximity proxy. Simultaneity describes retrospective context, with possible imputation in estimated variants.",
    ),
    (
        "Emergency response",
        "NIncSimul500090 NIncSimul500090_Estimado",
        "Simultaneous fires within 5 km during the first 90 minutes, under reported or estimated end times.",
        "A local workload proxy for fire activity. It gives no direct information on dispatch or crew availability.",
    ),
    (
        "Fire duration",
        "DuracaoHoras DuracaoHorasEstimado DHFim DHFimEstimado",
        "Reported and estimated duration in hours and reported and estimated extinction timestamps.",
        "Reported extinction refers to the last team's departure. Estimated values may reflect corrections or imputation.",
    ),
    (
        "Reignitions",
        "Reacendimento Reacendimento_IncendioPai OriginouReacendimento Reacendimentos",
        "Recorded reignition flag, parent-code field, indicator of causing a reignition and associated count.",
        "Flag missingness, parent linkage and the caused-a-reignition indicator have different meanings. Verify encoding before counting new fires.",
    ),
]


def select_analysis_columns(columns, metadata):
    listed_columns = [
        field for _, names, _, _ in ANALYSIS_SELECTION for field in names.split()
    ]
    assert len(listed_columns) == len(set(listed_columns))
    assert set(listed_columns) <= set(columns) & set(metadata.index)
    analysis_columns = [field for field in columns if field in listed_columns]
    selection_table = pd.DataFrame(
        ANALYSIS_SELECTION,
        columns=[
            "Analytical dimension",
            "Original FOGOS columns",
            "Purpose",
            "Limitations",
        ],
    )
    return analysis_columns, selection_table


REFERENCE = "2016–2020"
CYCLE = "2021–2025"
EXTREME_HECTARES = 1000
LOCAL_ZONE = "Europe/Lisbon"
TIMING_HOURS = (24, 48, 72)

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
# Use the interval edges and labels from exploration §§02.7, 02.8 and 02.10.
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


def prepare_events(con, fields):
    """Match all children before limiting either parent or child to the report periods."""
    con.execute("CREATE TEMP VIEW parent_lookup AS SELECT * FROM fires")
    create_events(con, "fires")
    create_parent_pairs(con)
    # Snapshot exact matches before restricting child years. Keep the parent lookup unrestricted.
    con.execute("CREATE TEMP TABLE all_links AS SELECT * FROM reignition_links")
    con.execute(
        "CREATE OR REPLACE TEMP VIEW reignition_links AS SELECT * FROM all_links WHERE year(child_alert) BETWEEN 2016 AND 2025"
    )
    coverage, timing, _ = parent_link_timing(con, REFERENCE, CYCLE, TIMING_HOURS, 30)
    first = first_alert_per_parent(con, timing, TIMING_HOURS[1])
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
    utc = [
        f"timezone('UTC', {source}) AS {name}" for source, name in TIMESTAMPS.items()
    ]
    extras = [
        x
        for x in fields
        if x not in SOURCE_FIELDS
        and x not in TIMESTAMPS
        and x != "Reacendimento_IncendioPai"
    ]
    additional = "events.Reacendimento_IncendioPai AS source_parent_key, " + ", ".join(
        "events." + quoted(x) for x in extras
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
    assert con.sql("""
        SELECT countif(year(parent_alert)<2016),
               countif(year(child_alert)>=2021 AND year(parent_alert)<=2020 AND reported_end_gap_h IS NOT NULL)
        FROM reignition_matched_pairs
    """).fetchall()[0] == (0, 0)
    con.execute(
        "CREATE TEMP VIEW analytical_source AS SELECT * FROM fires WHERE Ano BETWEEN 2016 AND 2025"
    )
    create_events(con, "analytical_source")
    return coverage.join(timing), first


def load_analysis_source(con, path):
    """Expose the original field names for existing DuckDB exploration queries."""
    con.read_parquet(str(path)).create_view("processed_input", replace=True)
    names = {**SOURCE_FIELDS, **TIMESTAMPS}
    fields = [x for _, names, _, _ in ANALYSIS_SELECTION for x in names.split()]
    expressions = []
    for field in fields:
        value = quoted(names.get(field, field))
        if field in TIMESTAMPS:
            value = f"timezone('UTC', {value})"
        if field == "Reacendimento_IncendioPai":
            value = "source_parent_key"
        expressions.append(f"{value} AS {quoted(field)}")
    con.sql("SELECT " + ", ".join(expressions) + " FROM processed_input").create_view(
        "source", replace=True
    )
    # All in-scope matches in v3 resolved in the decade. Refuse a partial audit if that changes.
    assert con.sql("""
        SELECT count(*) FROM processed_input c LEFT JOIN processed_input p
          ON c.parent_sgif_id=p.sgif_event_id
        WHERE c.parent_exact_match AND p.sgif_event_id IS NULL
    """).fetchall()[0][0] == 0
    con.execute("CREATE OR REPLACE TEMP VIEW parent_lookup AS SELECT * FROM source")


def publish(con, destination, validate):
    """Replace the accepted file only after schema, contents and regressions pass."""
    if not __debug__:
        raise RuntimeError("Run preparation with Python assertions enabled.")
    destination.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=destination.parent, prefix="tmp-") as work:
        staged = Path(work) / destination.name
        con.sql("SELECT * FROM processed ORDER BY sgif_event_id").write_parquet(
            str(staged), compression="zstd"
        )
        con.read_parquet(str(staged)).create_view("readback", replace=True)
        try:
            expected, actual = con.table("processed"), con.table("readback")
            assert expected.columns == actual.columns and expected.types == actual.types
            assert (
                con.sql(
                    "SELECT count(*) FROM ((FROM processed EXCEPT ALL FROM readback) UNION ALL (FROM readback EXCEPT ALL FROM processed))"
                ).fetchall()[0][0]
                == 0
            )
            summary = validate(con)
        finally:
            con.execute("DROP VIEW readback")
        staged.replace(destination)
    return summary
