"""Dataset checks for source quality, projection, metrics and link eligibility."""

import math
from decimal import Decimal

import pandas as pd

from _01_common import quoted, quoted_value
from _02_metrics import COUNT_REIGNITIONS, REIGNITION_CODE, large_fire_condition


def source_overview(con, stored_rows):
    overview = con.sql("""
        SELECT count(*) AS records, min(DHInicio)::DATE AS first_alert,
               max(DHInicio)::DATE AS last_alert, count(DISTINCT Distrito) AS districts,
               count(DISTINCT Concelho) AS municipalities,
               count(Codigo) AS sgif_present, count(DISTINCT Codigo) AS sgif_distinct,
               count(CodigoSado) AS sado_present, count(DISTINCT CodigoSado) AS sado_distinct,
               count(*) FILTER (WHERE CodigoSado = '0') AS sado_code_zero
        FROM fires
    """).df()
    sgif_distinct = int(overview.at[0, "sgif_distinct"])
    if sgif_distinct == stored_rows:
        # An exact duplicate of a whole record would also repeat its Codigo.
        exact_duplicate_rows = 0
    else:
        repeated = con.sql("""
            WITH repeated_keys AS (
                SELECT Codigo FROM fires GROUP BY Codigo HAVING count(*) > 1
            )
            SELECT f.* FROM fires AS f
            JOIN repeated_keys AS r ON f.Codigo IS NOT DISTINCT FROM r.Codigo
        """)
        exact_duplicate_rows = (
            repeated.count("*").fetchall()[0][0]
            - repeated.distinct().count("*").fetchall()[0][0]
        )
    duplicates = pd.Series(
        {
            "Excess rows with repeated or missing SGIF key": stored_rows
            - sgif_distinct,
            "Excess identical full rows": exact_duplicate_rows,
        }
    ).to_frame("Records")
    return overview, duplicates


def alert_year_coverage(con, stored_rows):
    annual = con.sql("""
        SELECT Ano AS alert_year, count(*) AS records
        FROM fires
        GROUP BY Ano
        ORDER BY Ano
    """).df()

    con.execute("""
        CREATE OR REPLACE TEMP VIEW period_fires AS
        SELECT *,
            CASE
                WHEN Ano BETWEEN 1980 AND 1999 THEN '1980–1999'
                WHEN Ano BETWEEN 2000 AND 2015 THEN '2000–2015'
                WHEN Ano BETWEEN 2016 AND 2020 THEN '2016–2020'
                WHEN Ano BETWEEN 2021 AND 2025 THEN '2021–2025'
            END AS period
        FROM fires
    """)
    period_counts = con.sql("""
        SELECT period, count(DISTINCT Ano) AS years, count(*) AS records
        FROM period_fires
        GROUP BY period
        ORDER BY period
    """).df()
    assert len(annual) == 46 and annual["records"].sum() == stored_rows
    return annual, period_counts


def available(field, types):
    identifier = quoted(field)
    return (
        f"nullif(trim({identifier}), '')" if types[field] == "VARCHAR" else identifier
    )


def field_completeness(con, columns, types, stored_rows):
    stored_counts = con.sql(
        "SELECT "
        + ", ".join(f"count({available(field, types)})" for field in columns)
        + " FROM fires"
    ).fetchall()[0]
    completeness = pd.Series(stored_counts, index=columns, name="present")
    unavailable = stored_rows - completeness
    coverage_summary = pd.Series(
        {
            "Fields present on every record": int((unavailable == 0).sum()),
            "Fields with gaps": int((unavailable > 0).sum()),
            "Fields empty on every record": int((completeness == 0).sum()),
            "Unavailable field values (%)": round(
                100 * unavailable.sum() / (stored_rows * len(columns)), 2
            ),
        }
    ).to_frame("Value")
    largest_gaps = unavailable.nlargest(5).rename("unavailable records").to_frame()
    largest_gaps["unavailable (%)"] = (
        100 * largest_gaps["unavailable records"] / stored_rows
    ).round(2)
    return coverage_summary, largest_gaps


def field_coverage_by_period(con, dimensions, types, stored_rows):
    focus = [field for fields in dimensions.values() for field in fields]
    focus_counts = ",\n".join(
        f"count({available(field, types)}) AS {quoted(field)}" for field in focus
    )
    by_period = con.sql(f"""
        SELECT period, count(*) AS records, {focus_counts},
               count(*) FILTER (WHERE RCM BETWEEN 1 AND 5) AS "RCM (classes 1–5)"
        FROM period_fires
        GROUP BY period
        ORDER BY period
    """).df().set_index("period")
    coverage = (
        by_period.drop(columns="records").div(by_period["records"], axis=0).T.mul(100)
    )
    coverage["All years"] = (
        by_period.drop(columns="records").sum().mul(100 / stored_rows)
    )
    labels = {field: group for group, fields in dimensions.items() for field in fields}
    labels["RCM (classes 1–5)"] = "Fire danger"
    coverage.insert(0, "Dimension", coverage.index.map(labels))
    return coverage


def annual_field_availability(con):
    return con.sql("""
        SELECT Ano AS alert_year, count(*) AS records, count(NUTS2) AS nuts2,
               count(FonteAlerta) AS alert_source, count(GrupoCausa) AS cause_group,
               count(DH1Intervencao) AS intervention_timestamp,
               count(*) FILTER (WHERE RCM BETWEEN 1 AND 5) AS rcm_class_1_to_5
        FROM fires
        GROUP BY Ano
        ORDER BY Ano
    """).df()


def compare_area_and_duration(con, duration_difference_minutes):
    return con.sql(f"""
        SELECT period,
               count(*) FILTER (WHERE AreaTotal IS NULL) AS area_missing,
               count(*) FILTER (WHERE AreaTotal = 0) AS area_zero,
               count(*) FILTER (WHERE AreaTotal = 0 AND AreaTotalEstimada > 0) AS zero_area_with_positive_estimate,
               count(*) FILTER (WHERE AreaTotal > 0 AND AreaTotal <> AreaTotalEstimada) AS positive_area_differs,
               count(*) FILTER (WHERE DuracaoHoras IS NULL) AS duration_missing,
               count(*) FILTER (WHERE DuracaoHoras = 0) AS duration_zero,
               count(*) FILTER (
                   WHERE (DuracaoHoras IS NULL OR DuracaoHoras = 0) AND DuracaoHorasEstimado > 0
               ) AS missing_or_zero_duration_with_positive_estimate,
               count(*) FILTER (
                   WHERE DuracaoHoras > 0
                     AND abs(DuracaoHoras - DuracaoHorasEstimado) * 60 >= {duration_difference_minutes}
               ) AS positive_duration_differs_by_at_least_one_minute
        FROM period_fires
        GROUP BY period
        ORDER BY period
    """).df().set_index("period")


def source_quality_checks(con):
    return con.sql("""
        SELECT
            count(*) FILTER (
                WHERE Ano <> year(DHInicio) OR Mes <> month(DHInicio)
                   OR Dia <> day(DHInicio) OR Hora <> hour(DHInicio)
            ) AS alert_calendar_field_disagreements,
            count(*) FILTER (WHERE DHFim < DHInicio) AS reported_end_before_alert,
            count(*) FILTER (WHERE DHFimEstimado < DHInicio) AS estimated_end_before_alert,
            count(*) FILTER (WHERE DH1Intervencao < DHInicio) AS intervention_before_alert,
            count(*) FILTER (WHERE Tempo1Intervencao = 0) AS recorded_response_minutes_equal_zero,
            count(*) FILTER (WHERE Tempo1Intervencao = 120) AS recorded_response_minutes_equal_120,
            count(*) FILTER (WHERE Tempo1Intervencao > 120) AS recorded_response_minutes_above_120,
            count(*) FILTER (
                WHERE DH1Intervencao IS NOT NULL AND Tempo1Intervencao IS NOT NULL
            ) AS both_response_measures_present,
            count(*) FILTER (
                WHERE date_diff('minute', DHInicio, DH1Intervencao) <> Tempo1Intervencao
            ) AS recorded_minutes_differ_from_timestamp_gap,
            count(*) FILTER (WHERE Observacoes ILIKE '%Area Estimated%') AS notes_marked_area_estimated,
            count(*) FILTER (WHERE Observacoes ILIKE '%DHFim Estimated%') AS notes_marked_end_estimated,
            count(*) FILTER (WHERE RCM = -1) AS rcm_code_minus_one,
            count(*) FILTER (WHERE HumidadeRelativa > 100) AS relative_humidity_above_100_pct,
            count(*) FILTER (WHERE Precepitacao < 0) AS precipitation_below_zero_mm,
            count(*) FILTER (WHERE Precepitacao < 0 AND Precepitacao >= -0.000000000001) AS negative_precipitation_within_1e_12_mm,
            count(*) FILTER (WHERE CosN5Variedade <> trunc(CosN5Variedade)) AS fractional_land_use_class_count,
            count(*) FILTER (WHERE DistIncSimul5000 <> trunc(DistIncSimul5000)) AS fractional_simultaneous_fire_count
        FROM fires
    """).df()


def audit_reignition_fields(con):
    con.sql(f"""
        SELECT *,
               Reacendimento IS NOT DISTINCT FROM 'S' AS direct_s,
               CodCausa IS NOT DISTINCT FROM {quoted_value(REIGNITION_CODE)} AS cause_711,
               nullif(trim(Reacendimento_IncendioPai), '') AS parent_key
        FROM events WHERE Ano BETWEEN 2016 AND 2025
    """).create_view("reignition_review")

    reignition_encoding = con.sql("""
        SELECT coalesce(Reacendimento, 'NULL') AS direct_flag, count(*) AS records,
               count(*) FILTER (WHERE cause_711) AS code_711,
               count(*) FILTER (WHERE TipoCausa IN ('Intencional', 'Negligente', 'Natural'))
                   AS assigned_primary_cause,
               count(parent_key) AS parent_field,
               count(OriginouReacendimento) AS origin_flag_present,
               count(*) FILTER (WHERE OriginouReacendimento = 1) AS origin_flag_yes,
               count(Reacendimentos) AS count_field_present,
               count(*) FILTER (WHERE Reacendimentos > 0) AS count_field_positive
        FROM reignition_review GROUP BY direct_flag ORDER BY direct_flag DESC
    """).df()
    assert reignition_encoding.set_index("direct_flag")["records"].to_dict() == {
        "NULL": 110444
    }
    assert con.sql("""
        SELECT count(*) FROM reignition_review
        WHERE cause_711 IS DISTINCT FROM (TipoCausa IS NOT DISTINCT FROM 'Reacendimento')
           OR cause_711 IS DISTINCT FROM (GrupoCausa IS NOT DISTINCT FROM 'Reacendimentos')
    """).fetchall()[0][0] == 0

    reignition_crosscheck = con.sql("""
        SELECT count(*) FILTER (WHERE cause_711 AND parent_key IS NOT NULL) AS code_711_with_parent,
               count(*) FILTER (WHERE cause_711 AND Reacendimentos > 0) AS code_711_with_positive_count,
               count(*) FILTER (WHERE NOT cause_711 AND Reacendimentos > 0) AS other_with_positive_count,
               count(DISTINCT Reacendimentos) AS distinct_nonnull_count_values,
               min(Reacendimentos) AS min_count_field, max(Reacendimentos) AS max_count_field,
               count(*) FILTER (WHERE parent_key IS NOT NULL
                                AND TipoCausa IN ('Intencional', 'Negligente', 'Natural'))
                   AS assigned_primary_cause_with_parent,
               count(*) FILTER (WHERE Observacoes ILIKE '%reacend%') AS notes_explicitly_naming_reignition,
               count(*) FILTER (WHERE cause_711 AND Observacoes ILIKE '%DHFim%') AS code_711_end_notes,
               count(*) FILTER (WHERE cause_711 AND Observacoes ILIKE '%Area Estimated%') AS code_711_area_notes
        FROM reignition_review
    """).df()

    reignition_coverage = con.sql(f"""
        SELECT coalesce(period, '2016–2025') AS period_label, count(*) AS records,
               count(usable_cause_code) AS usable_cause_codes,
               round(100.0 * count(usable_cause_code) / count(*), 2) AS cause_coverage_pct,
               {COUNT_REIGNITIONS} AS code_711,
               min(Ano) FILTER (WHERE Reacendimento IS NOT NULL) AS first_year_with_direct_flag,
               max(Ano) FILTER (WHERE Reacendimento IS NOT NULL) AS last_year_with_direct_flag
        FROM reignition_review GROUP BY GROUPING SETS ((period), ()) ORDER BY period_label
    """).df().set_index("period_label")
    assert reignition_coverage.loc[["2016–2020", "2021–2025"], "code_711"].tolist() == [
        4985,
        1977,
    ]
    return reignition_encoding, reignition_crosscheck, reignition_coverage


def validate_large_fire_classes(con, large_cutoff, source_upper):
    class_check = con.sql(f"""
        SELECT ClasseArea AS source_class, count(*) AS events,
               min(AreaTotal) AS min_reported_ha, max(AreaTotal) AS max_reported_ha,
               count(*) FILTER (WHERE AreaTotal = {large_cutoff}) AS exactly_100_ha,
               count(*) FILTER (WHERE {large_fire_condition(large_cutoff, "AreaTotal")}) AS reported_over_100,
               count(*) FILTER (WHERE {large_fire_condition(large_cutoff, "AreaTotalEstimada")}) AS estimated_over_100
        FROM events
        GROUP BY ClasseArea ORDER BY min_reported_ha
    """).df()
    assert con.sql(f"""
        SELECT count(*) FROM events
        WHERE (ClasseArea IN ({', '.join(map(quoted_value, source_upper))})) IS DISTINCT FROM ({large_fire_condition(large_cutoff, "AreaTotal")})
    """).fetchall()[0][0] == 0
    return class_check


def large_fire_sensitivity(con, settings, start_year, end_year):
    values = ", ".join(
        f"({quoted_value(label)}, {threshold}, {str(inclusive).lower()}, {str(estimated).lower()})"
        for label, threshold, inclusive, estimated in settings
    )
    sensitivity = con.sql(f"""
        WITH settings(label, threshold, inclusive, estimated) AS (
            VALUES {values}
        ), adjusted AS (
            SELECT period, label, threshold, inclusive,
                   CASE WHEN estimated AND AreaTotalEstimada >= 0 THEN AreaTotalEstimada
                        WHEN NOT estimated THEN reported_ha END AS hectares
            FROM events CROSS JOIN settings WHERE Ano BETWEEN {start_year} AND {end_year}
        ), classified AS (
            SELECT *, CASE WHEN inclusive THEN hectares >= threshold ELSE hectares > threshold END AS large
            FROM adjusted
        )
        SELECT period, label, count(hectares) AS eligible, sum(hectares) AS area_ha,
               count(*) FILTER (WHERE large) AS large_events,
               100.0 * count(*) FILTER (WHERE large)/nullif(count(hectares),0) AS large_events_pct,
               100.0 * sum(CASE WHEN large THEN hectares ELSE 0 END)/nullif(sum(hectares),0) AS large_area_pct
        FROM classified GROUP BY ALL ORDER BY label, period
    """).df()
    return sensitivity


def response_quality_by_period(con, gap, ceiling_minutes, distant_station_m):
    return con.sql(f"""
        SELECT period, count(*) AS events, count(Tempo1Intervencao) AS recorded_minutes,
               count(DH1Intervencao) AS first_intervention_timestamp,
               count(*) FILTER (WHERE Tempo1Intervencao = 0) AS recorded_zero,
               count(*) FILTER (WHERE Tempo1Intervencao = {ceiling_minutes}) AS recorded_120,
               count(*) FILTER (WHERE Tempo1Intervencao > {ceiling_minutes}) AS recorded_over_120,
               count(*) FILTER (WHERE {gap} > {ceiling_minutes}) AS timestamp_over_120,
               count(*) FILTER (WHERE {gap} < 0) AS timestamp_negative,
               count(*) FILTER (WHERE {gap} <> Tempo1Intervencao) AS disagreement_with_both_present,
               count(*) FILTER (WHERE Dist_CBS_m >= {distant_station_m}) AS distance_at_least_100km
        FROM events GROUP BY period ORDER BY period
    """).df()


def duration_quality_by_period(con):
    return con.sql("""
        SELECT period,
               count(*) FILTER (WHERE DHFim < DHInicio) AS reported_end_before_alert,
               count(*) FILTER (WHERE DHFimEstimado < DHInicio) AS estimated_end_before_alert,
               count(*) FILTER (WHERE DuracaoHoras IS NULL) AS duration_missing,
               count(*) FILTER (WHERE DuracaoHoras = 0) AS duration_zero,
               median(DuracaoHoras) AS median_reported_h,
               median(DuracaoHorasEstimado) AS median_estimated_h,
               count(*) FILTER (WHERE Reacendimento = 'S') AS directly_flagged,
               count(*) FILTER (WHERE Reacendimento IS NULL AND Reacendimento_IncendioPai IS NOT NULL) AS null_flag_with_parent
        FROM events GROUP BY period ORDER BY period
    """).df()


# Frozen release-v3 benchmarks for the two five-year windows.

# Rows follow the original daily FWI bands, columns the five structural hazards.
# Each cell holds (all eligible events, large fires), including true zero counts.
MATRIX = [
    [(769, 0), (2287, 3), (2600, 1), (2674, 11), (2778, 36)],
    [(829, 0), (2586, 0), (2244, 4), (1811, 7), (1255, 6)],
    [(998, 1), (3056, 3), (2614, 9), (1971, 18), (1302, 35)],
    [(1167, 2), (3233, 18), (2375, 30), (1624, 37), (890, 56)],
    [(227, 1), (592, 9), (326, 19), (182, 29), (83, 17)],
]


def validate_processed(con):
    """Stop publication on any key, time, coverage or benchmark regression."""

    def row(sql):
        return con.sql(sql).fetchall()[0]

    assert row("""
        SELECT count(*), count(distinct sgif_event_id), min(alert_year), max(alert_year),
               countif(reported_area_ha = 0), countif(reported_area_ha IS NULL),
               countif(reported_area_ha < 0), countif(is_recorded_reignition IS NULL),
               countif(parent_link_valid), countif(parent_end_timing_valid),
               countif(is_recorded_reignition AND parent_exact_match),
               countif(post_end_gap_hours <= 0)
        FROM readback
    """) == (110444, 110444, 2016, 2025, 268, 0, 0, 11823, 5677, 5594, 5944, 0)
    assert row("""
        SELECT count(*) FROM readback
        WHERE alert_local IS DISTINCT FROM timezone('Europe/Lisbon', timezone('UTC', alert_utc))
           OR alert_year IS DISTINCT FROM year(alert_utc)
           OR alert_month_local IS DISTINCT FROM month(alert_local)
           OR alert_hour_local IS DISTINCT FROM hour(alert_local)
           OR is_large IS DISTINCT FROM (reported_area_ha > 100)
           OR observation_end_utc IS DISTINCT FROM timestamp '2025-12-31 18:10:00'
           OR (first_link_hours_7d IS NOT NULL AND
               (NOT eligible_parent_7d OR first_link_hours_7d <= 0 OR first_link_hours_7d > 168))
    """) == (0,)
    # Reported area is complete in this release. Check the original all-event denominators.
    results = con.sql("""
        SELECT strategic_period, count(*) AS events, sum(reported_area_ha) AS hectares,
               countif(is_recorded_reignition) AS recorded_links,
               countif(has_usable_cause_code) AS covered, median(reported_area_ha) AS median_ha,
               countif(is_large) AS large_n,
               sum(reported_area_ha) FILTER (WHERE NOT is_large)/count(*) AS smaller,
               sum(reported_area_ha) FILTER (WHERE is_large)/count(*) AS larger
        FROM readback GROUP BY ALL ORDER BY 1
    """).fetchall()
    reference, cycle = results
    assert [r[1:7] for r in results] == [
        (69834, Decimal("861559.734339091954280"), 4985, 58968, Decimal("0.0542"), 625),
        (
            40610,
            Decimal("581312.823515709767420917800"),
            1977,
            39653,
            Decimal("0.06"),
            352,
        ),
    ]
    change = float(cycle[2] / cycle[1] - reference[2] / reference[1])
    large_change = cycle[8] - reference[8]
    observed = [
        100 * (cycle[1] / reference[1] - 1),
        100 * (cycle[2] / reference[2] - 1),
        100 * (cycle[2] / cycle[1] / (reference[2] / reference[1]) - 1),
        *reference[7:],
        *cycle[7:],
        change,
        cycle[7] - reference[7],
        large_change,
        100 * large_change / change,
    ]
    expected = [
        -41.84781052209525,
        -32.52785612576955,
        16.02683317687784,
        1.3802261367546544,
        10.957026982629771,
        1.5616975968062694,
        12.752826498631056,
        1.9772709760528997,
        0.181471460051615,
        1.795799516001285,
        90.82212492625189,
    ]
    for value, target in zip(observed, expected, strict=True):
        assert math.isclose(value, target, abs_tol=1e-11, rel_tol=0), (value, target)
    con.execute(
        "CREATE OR REPLACE TEMP VIEW cycle_check AS SELECT * FROM readback WHERE alert_year>=2021"
    )
    cause = row("""
        SELECT count(*), countif(cause_group='Incendiarismo - Imputáveis'),
               median(reported_area_ha) FILTER (WHERE cause_group='Incendiarismo - Imputáveis'),
               median(reported_area_ha),countif(cause_group IS NULL),countif(cause_group='Indeterminadas')
        FROM cycle_check WHERE is_large
    """)
    assert cause == (
        352,
        134,
        Decimal("395.595807881498499994112"),
        Decimal("276.018534378838499971072"),
        2,
        45,
    )
    assert row("""
        WITH flags AS (
            SELECT *, district IN ('Vila Real','Viseu','Guarda') AS selected,
                   alert_month_local BETWEEN 7 AND 9 AND alert_hour_local BETWEEN 13 AND 18 AS peak,
                   daily_fwi>=0 AND structural_hazard BETWEEN 0 AND 5 AS eligible,
                   daily_fwi>=30 AND structural_hazard BETWEEN 2 AND 5 AS joint
            FROM cycle_check WHERE reported_area_ha>=0
        )
        SELECT countif(is_large AND selected),countif(is_large AND peak),countif(eligible),
               countif(eligible AND is_large),countif(joint),countif(is_large AND joint),
               countif(is_large AND selected AND peak AND joint)
        FROM flags
    """) == (120, 176, 40473, 352, 5480, 188, 36)
    matrix = con.sql("""
        SELECT fwi_band_sort,hazard_band_sort,count(*),countif(is_large)
        FROM cycle_check WHERE reported_area_ha>=0 AND daily_fwi>=0 AND structural_hazard BETWEEN 0 AND 5
        GROUP BY ALL ORDER BY 1,2
    """).fetchall()
    assert [r[2:] for r in matrix] == [cell for band in MATRIX for cell in band]
    assert con.sql("""
        SELECT is_large,count(*),count(first_link_hours_7d)
        FROM cycle_check WHERE eligible_parent_7d GROUP BY ALL ORDER BY 1
    """).fetchall() == [(False, 37297, 714), (True, 330, 37)]
    assert row("""
        SELECT countif(first_link_hours_7d<=48),countif(first_link_hours_7d<=72),
               countif(first_link_hours_7d<=168)
        FROM cycle_check WHERE is_large AND eligible_parent_7d
    """) == (24, 30, 37)
    # Seven-day risk is defined on eligible parents. Timing shares use only affected parents.
    large_rate, smaller_rate = row("""
        SELECT countif(is_large AND first_link_hours_7d IS NOT NULL)/countif(is_large),
               countif(NOT is_large AND first_link_hours_7d IS NOT NULL)/countif(NOT is_large)
        FROM cycle_check WHERE eligible_parent_7d
    """)
    assert math.isclose(
        large_rate / smaller_rate, 5.856841524488583, rel_tol=0, abs_tol=1e-12
    )
    assert row("""
        SELECT countif(first_link_hours_7d IS NOT NULL AND is_large AND alert_year>=2021 AND first_link_hours_7d<=24),
               countif(is_large AND alert_year>=2021 AND first_link_hours_7d<=6),
               countif(is_large AND alert_year>=2021 AND first_link_hours_7d<=12),
               countif(alert_year>=2021 AND has_usable_cause_code AND NOT is_recorded_reignition
                       AND reported_end_utc>observation_end_utc - INTERVAL 7 DAY)
        FROM readback
    """) == (14, 3, 6, 12)
    # Rebuild from ungrouped timed children. A cohort follows its parent across the
    # period boundary and includes eligible events with no subsequent alert.
    assert row("""
        WITH timed AS (
            SELECT parent_sgif_id, min(post_end_gap_hours) AS first_h
            FROM readback
            WHERE parent_end_timing_valid AND post_end_gap_hours > 0 AND post_end_gap_hours <= 168
            GROUP BY parent_sgif_id
        ), audit AS (
            SELECT e.*, t.first_h, coalesce(
                is_recorded_reignition IS FALSE AND has_usable_cause_code
                AND reported_area_ha >= 0 AND reported_end_utc >= alert_utc
                AND reported_end_utc <= observation_end_utc - INTERVAL 7 DAY
                AND nullif(trim(district),'') IS NOT NULL AND nullif(trim(municipality),'') IS NOT NULL,
                false) AS complete_window
            FROM readback e LEFT JOIN timed t ON e.sgif_event_id = t.parent_sgif_id
        )
        SELECT countif(eligible_parent_7d IS DISTINCT FROM complete_window),
               countif(first_link_hours_7d IS DISTINCT FROM CASE WHEN complete_window THEN first_h END)
        FROM audit
    """) == (0, 0)
    return pd.DataFrame(
        results,
        columns=[
            "UTC period",
            "Events",
            "Reported ha",
            "Reignitions",
            "Usable causes",
            "Median ha",
            "Large fires",
            "≤100 contribution",
            ">100 contribution",
        ],
    )
