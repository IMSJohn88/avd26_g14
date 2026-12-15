"""Build and reconcile the local event-level Power BI Parquet."""

from datetime import datetime
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

import pandas as pd

from _01_common import open_connection, quoted_value
from _02_metrics import REIGNITION_PREDICATE, create_events, grouped_metrics, large_fire_condition
from _21_univariate import MISSING, category, intervals
from _22_multivariate import (
    create_parent_pairs,
    district_peak_years,
    first_alert_per_parent,
    parent_link_timing,
    source_size_classes,
)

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
    "[Area-1]", "[Area1-10]", "[Area10-50]", "[Area-50-100]",
    "[Area100-500]", "[Area500-1000]", "[Area+1000]",
]
SOURCE_SIZE_LABELS = ["0–1", "1–10", ">10–50", ">50–100", ">100–500", ">500–1,000", ">1,000"]
SIZE_LABELS = ["≤100 ha", ">100–1,000 ha", ">1,000 ha"]
SEASONS = ["Winter", "Spring", "Summer", "Autumn"]
# Use the interval edges and labels from exploration §§02.7, 02.8 and 02.10.
BANDS = {
    "utc_hour_band": ("Hora", [6, 12, 18], ["00–05", "06–11", "12–17", "18–23"]),
    "fwi_band": ("fwi", [10, 20, 30, 50], ["<10", "10–<20", "20–<30", "30–<50", "≥50"]),
    "hazard_band": (
        "Perigosidade", [0, 1, 2, 3, 4], ["Below 0", "0–<1", "1–<2", "2–<3", "3–<4", "4–5"]
    ),
    "intervention_band": (
        "Tempo1Intervencao", [0, 1, 15, 30, 60, 120, 121],
        ["Negative", "0 min", "1–<15 min", "15–<30 min", "30–<60 min", "60–<120 min", "120 min", ">120 min"],
    ),
}


def _position(column, labels):
    return f"list_position({list(labels)!r}, {column})::SMALLINT AS {column}_sort"


def _prepare(con, complete_path):
    create_parent_pairs(con, complete_path)
    coverage, timing, _ = parent_link_timing(con, REFERENCE, CYCLE, TIMING_HOURS, 30)
    first = first_alert_per_parent(con, timing, TIMING_HOURS[1])
    con.execute("""
        CREATE TEMP TABLE bi_parents AS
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
    bands = [f"{intervals(*spec)} AS {name}" for name, spec in BANDS.items()]
    selectors = ",\n            ".join([*retained, *utc, *bands])
    sort_fields = ",\n               ".join([
        _position("strategic_period", ["2000–2015", REFERENCE, CYCLE]),
        _position("season_utc", SEASONS),
        _position("source_size_label", [*SOURCE_SIZE_LABELS, MISSING]),
        _position("size_band", [*SIZE_LABELS, MISSING]),
        *(_position(name, [*spec[2], MISSING]) for name, spec in BANDS.items() if name != "utc_hour_band"),
    ])
    con.sql(f"""
        WITH labelled AS (
            SELECT {selectors},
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
            FROM events LEFT JOIN bi_parents parents ON events.Codigo = parents.child_code
        )
        SELECT *, CAST(alert_utc AS DATE) AS alert_date_utc,
               strftime(alert_utc, '%b') AS alert_month_name_utc,
               month(alert_local)::SMALLINT AS alert_month_local,
               hour(alert_local)::SMALLINT AS alert_hour_local,
               {sort_fields}
        FROM labelled
    """).create_view("bi_projection")
    return coverage.join(timing), first


def _metrics(con):
    return pd.concat([
        grouped_metrics(con, {"Scope": "'2000–2025'"}),
        grouped_metrics(con, {"Scope": "period"}, where="Ano BETWEEN 2016 AND 2025"),
    ]).set_index("Scope").sort_index()


def _validate_structure(con, fact):
    rows, identifiers, nonnull, first, last, years, districts = con.sql(f"""
        SELECT count(*), count(DISTINCT sgif_event_id), count(sgif_event_id),
               min(alert_year), max(alert_year), count(DISTINCT alert_year),
               count(DISTINCT district)
        FROM {fact}
    """).fetchall()[0]
    assert (rows, identifiers, nonnull, first, last, years, districts) == (
        528809, 528809, 528809, 2000, 2025, 26, 18
    )
    return rows


def _validate_projection(con):
    expected_schema = con.sql("DESCRIBE bi_projection").fetchall()
    exported_schema = con.sql("DESCRIBE bi_readback").fetchall()
    assert [row[:2] for row in expected_schema] == [row[:2] for row in exported_schema]
    columns = [row[0] for row in expected_schema]
    assert _validate_structure(con, "bi_projection") == _validate_structure(con, "bi_readback")
    differences = " OR ".join(f"e.{c} IS DISTINCT FROM b.{c}" for c in columns if c != "sgif_event_id")
    assert con.sql(f"""
        SELECT count(*) FROM bi_projection e FULL JOIN bi_readback b USING (sgif_event_id)
        WHERE e.sgif_event_id IS NULL OR b.sgif_event_id IS NULL OR {differences}
    """).fetchall()[0][0] == 0, "Parquet values differ from the audited source projection"
    assert con.sql("""
        SELECT count(*) FROM bi_readback
        WHERE is_large IS DISTINCT FROM (source_size_label IN ('>100–500', '>500–1,000', '>1,000'))
           OR is_extreme IS DISTINCT FROM (source_size_label = '>1,000')
           OR alert_year IS DISTINCT FROM year(alert_utc)
           OR alert_month_utc IS DISTINCT FROM month(alert_utc)
           OR alert_hour_utc IS DISTINCT FROM hour(alert_utc)
           OR has_usable_cause_code IS DISTINCT FROM (is_recorded_reignition IS NOT NULL)
           OR (NOT coalesce(is_recorded_reignition, false) AND parent_exact_match IS NOT NULL)
           OR (post_end_gap_hours IS NOT NULL AND post_end_gap_hours <= 0)
    """).fetchall()[0][0] == 0, "Size, time, cause or linkage semantics changed"
    return len(columns)


def _severity(con):
    large = large_fire_condition()
    return con.sql(f"""
        SELECT period, count(*) FILTER (WHERE {large}) AS large_events,
               sum(reported_ha) FILTER (WHERE {large}) AS large_area_ha,
               avg(reported_ha) FILTER (WHERE {large}) AS mean_large_ha,
               sum(reported_ha) AS area_ha,
               sum(reported_ha) FILTER (WHERE Ano <> 2017) AS area_without_2017
        FROM events WHERE Ano >= 2016 GROUP BY period ORDER BY period
    """).fetchall()


def _district_year(con):
    return con.sql("""
        SELECT Distrito, Ano, count(DISTINCT Codigo), sum(reported_ha)
        FROM events GROUP BY ALL ORDER BY Distrito, Ano
    """).fetchall()


def _headline_checks(con, expected_metrics, expected_severity, expected_districts):
    # Restore the shared metric inputs by aliasing the retained source values.
    con.sql("""
        SELECT sgif_event_id AS Codigo, alert_year AS Ano, cause_code AS CodCausa,
               reported_area_ha AS AreaTotal, district AS Distrito
        FROM bi_readback
    """).create_view("bi_metric_input")
    create_events(con, "bi_metric_input")
    metrics = _metrics(con)
    pd.testing.assert_frame_equal(metrics, expected_metrics, check_exact=True)
    assert metrics.loc[[REFERENCE, CYCLE], ["M01", "M02", "M06"]].values.tolist() == [
        [69834, 4985, 625], [40610, 1977, 352]
    ]
    assert _district_year(con) == expected_districts
    severity = _severity(con)
    assert severity == expected_severity
    ref, cycle = severity
    assert (round(ref[4], 2), round(cycle[4], 2)) == (Decimal("861559.73"), Decimal("581312.82"))
    assert [round(row[3], 2) for row in severity] == [1224.28, 1471.28]
    assert (round(ref[4] / 5, 2), round(cycle[4] / 5, 2), round(ref[5] / 4, 2)) == (
        Decimal("172311.95"), Decimal("116262.56"), Decimal("80409.68")
    )
    return metrics, severity


def _principal_breakdowns(con):
    sizes = con.sql("""
        WITH grouped AS (
            SELECT strategic_period, size_band, size_band_sort, count(*) AS events,
                   sum(reported_area_ha) AS reported_ha
            FROM bi_readback WHERE alert_year >= 2016 GROUP BY ALL
        )
        SELECT * EXCLUDE (size_band_sort),
               100.0 * events / sum(events) OVER (PARTITION BY strategic_period) AS event_pct,
               100.0 * reported_ha / sum(reported_ha) OVER (PARTITION BY strategic_period) AS area_pct
        FROM grouped ORDER BY strategic_period, size_band_sort
    """).df()
    assert sizes["events"].tolist() == [69209, 523, 102, 40258, 272, 80]
    assert sizes["area_pct"].round(2).tolist() == [11.19, 18.20, 70.61, 10.91, 13.56, 75.53]

    districts = con.sql("""
        SELECT district AS "District", count(*) FILTER (WHERE alert_year <= 2020) AS reference_events,
               count(*) FILTER (WHERE alert_year > 2020) AS cycle_events,
               sum(reported_area_ha) FILTER (WHERE alert_year <= 2020) AS "Ref Area ha",
               sum(reported_area_ha) FILTER (WHERE alert_year > 2020) AS cycle_area_ha
        FROM bi_readback WHERE alert_year >= 2016 GROUP BY district ORDER BY district
    """).df().set_index("District")
    districts["event_change_pct"] = 100 * (districts.cycle_events / districts.reference_events - 1)
    districts["area_change_pct"] = 100 * (districts.cycle_area_ha / districts["Ref Area ha"] - 1)
    assert len(districts) == 18 and districts.event_change_pct.lt(0).all()
    peaks = district_peak_years(con, districts, (2016, 2020), (2021, 2025))
    divergent = districts[districts.area_change_pct.gt(0)].join(peaks)
    assert set(divergent.index) == {"Beja", "Guarda", "Porto", "Vila Real", "Viseu", "Évora"}
    assert divergent.index[
        divergent["Cycle ha/year without peak"] > divergent["Reference ha/year"]
    ].tolist() == ["Vila Real"]
    assert round(divergent.at["Vila Real", "Cycle ha/year without peak"], 1) == 9318.7

    causes = con.sql(f"""
        WITH grouped AS (
            SELECT strategic_period, {category("cause_group")} AS cause, count(*) AS events,
                   sum(reported_area_ha) AS reported_ha, count_if(is_large) AS large_events
            FROM bi_readback WHERE alert_year >= 2016 GROUP BY ALL
        )
        SELECT *,
               100.0 * events / sum(events) OVER (PARTITION BY strategic_period) AS event_pct,
               100.0 * reported_ha / sum(reported_ha) OVER (PARTITION BY strategic_period) AS area_pct
        FROM grouped ORDER BY strategic_period, cause
    """).df()
    deliberate = causes[causes.cause.eq("Incendiarismo - Imputáveis")]
    assert deliberate.events.tolist() == [10541, 7547]
    assert deliberate.large_events.tolist() == [213, 134]
    assert deliberate.reported_ha.round(2).tolist() == [336953.13, 233663.14]
    assert causes.loc[causes.cause.eq("Indeterminadas"), "events"].tolist() == [22067, 13145]
    assert causes.loc[causes.cause.eq(MISSING), "events"].tolist() == [10866, 957]
    return sizes, divergent, deliberate


def _supporting_checks(con, link_audit, first_audit):
    timing_hours = TIMING_HOURS
    within = [f"count_if(post_end_gap_hours <= {h})" for h in timing_hours]
    links = con.sql(f"""
        SELECT strategic_period, count(*) AS code_711, count_if(has_parent_key) AS parent_keys,
               count_if(parent_exact_match) AS exact_matches, count_if(parent_link_valid) AS valid_links,
               count_if(parent_end_timing_valid) AS timed_alerts,
               {", ".join(f"{expr} AS within_{h}h" for expr, h in zip(within, timing_hours))},
               count_if(is_first_timed_alert) AS first_alerts,
               count_if(is_first_timed_alert AND post_end_gap_hours <= {timing_hours[1]}) AS first_within_cutoff
        FROM bi_readback WHERE is_recorded_reignition GROUP BY strategic_period ORDER BY strategic_period
    """).df().set_index("strategic_period")
    target = link_audit[[
        "Code 711", "Parent key n", "Exact match n", "matched_links", "valid_reported_end",
        "within_24h", "within_48h", "within_72h",
    ]].join(first_audit[["Timed parents", "Parents within 48 h"]]).reindex(links.index)
    assert links.values.tolist() == target.values.tolist()
    support = con.sql(f"""
        SELECT count_if(has_usable_cause_code), count_if(is_large AND daily_fwi >= 30),
               count_if(is_large AND fwi_band = '30–<50' AND hazard_band = '4–5'),
               count_if(fwi_band = '30–<50' AND hazard_band = '4–5'),
               count_if(is_large AND fwi_band = '30–<50' AND intervention_band = '1–<15 min'),
               count_if(fwi_band = '30–<50' AND intervention_band = '1–<15 min'),
               count_if(is_recorded_reignition AND district IN ('Porto', 'Braga', 'Viana do Castelo'))
        FROM bi_readback WHERE strategic_period = {quoted_value(CYCLE)}
    """).fetchall()[0]
    assert support == (39653, 218, 56, 890, 68, 5599, 1226)
    assert con.sql("SELECT count_if(has_usable_cause_code) FROM bi_readback WHERE alert_year BETWEEN 2016 AND 2020").fetchall()[0][0] == 58968
    return links


def _validate_local_time(con):
    zone = ZoneInfo(LOCAL_ZONE)
    # Test both sides of the skipped spring hour and repeated autumn hour.
    for value in ("2024-03-31T00:59:59", "2024-03-31T01:00:00", "2024-10-27T00:59:59", "2024-10-27T01:00:00"):
        utc = datetime.fromisoformat(value + "+00:00")
        expected = utc.astimezone(zone).replace(tzinfo=None)
        converted = con.execute("SELECT timezone(?, ?::TIMESTAMPTZ)", [LOCAL_ZONE, utc]).fetchall()[0][0]
        assert converted == expected
    assert con.sql("""
        SELECT count(*) FROM bi_readback
        WHERE alert_local IS DISTINCT FROM timezone('Europe/Lisbon', timezone('UTC', alert_utc))
           OR alert_month_local IS DISTINCT FROM month(alert_local)
           OR alert_hour_local IS DISTINCT FROM hour(alert_local)
    """).fetchall()[0][0] == 0

    # Check half-open shift boundaries and the earlier large-alert alignment counts.
    boundaries = con.sql("""
        SELECT h >= opens AND h < closes
        FROM (VALUES (7), (8), (19), (20)) AS hours(h)
        CROSS JOIN (VALUES (8, 20)) AS shifts(opens, closes)
        ORDER BY h
    """).fetchall()
    assert boundaries == [(False,), (True,), (True,), (False,)]
    assert con.sql("""
        SELECT count(*), count_if(alert_hour_local >= 8 AND alert_hour_local < 20),
               count_if(alert_hour_local >= 10 AND alert_hour_local < 22),
               count_if(alert_hour_local >= 12 AND alert_hour_local < 24)
        FROM bi_readback WHERE alert_year >= 2016 AND alert_month_local BETWEEN 6 AND 8 AND is_large
        GROUP BY strategic_period ORDER BY strategic_period
    """).fetchall() == [(362, 268, 280, 291), (204, 172, 175, 172)]


def export_fact_fires(analysis_path, complete_path, destination):
    """Stage, audit from disk and atomically replace the local export."""
    destination = Path(destination)
    with open_connection(temp_directory="") as con, TemporaryDirectory(
        dir=destination.parent, prefix="tmp-fact-fires-"
    ) as folder:
        con.read_parquet(str(analysis_path)).create_view("bi_source")
        create_events(con, "bi_source")
        source_metrics = _metrics(con)
        source_severity = _severity(con)
        source_districts = _district_year(con)
        link_audit, first_audit = _prepare(con, complete_path)
        staged = Path(folder) / destination.name
        con.table("bi_projection").write_parquet(str(staged), compression="zstd")
        con.read_parquet(str(staged)).create_view("bi_readback")
        columns = _validate_projection(con)
        metrics, severity = _headline_checks(con, source_metrics, source_severity, source_districts)
        sizes, districts, causes = _principal_breakdowns(con)
        links = _supporting_checks(con, link_audit, first_audit)
        _validate_local_time(con)
        con.execute("DROP VIEW bi_readback")
        staged.replace(destination)
        con.read_parquet(str(destination)).create_view("bi_final")
        rows = _validate_structure(con, "bi_final")
    return {
        "rows": rows, "columns": columns, "bytes": destination.stat().st_size,
        "metrics": metrics, "severity": severity, "sizes": sizes,
        "districts": districts, "causes": causes, "links": links,
    }
