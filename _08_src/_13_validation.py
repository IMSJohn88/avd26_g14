"""Dataset checks for source quality, projection, metrics and link eligibility."""

import pandas as pd

from _01_common import quoted, quoted_value
from _02_metrics import COUNT_REIGNITIONS, REIGNITION_CODE, large_fire_condition
from _11_ingestion import file_digest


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


def validate_analysis_projection(
    con,
    analysis_stage,
    reused,
    analysis_columns,
    annual,
    start_year,
    end_year,
    strategic_periods,
    parquet_path,
    complete_sha256,
):
    projected = con.table("analysis_projection")
    prepared = con.table("analysis_stage")
    assert prepared.columns == projected.columns == analysis_columns
    assert prepared.types == projected.types

    observed_annual = con.sql("""
        SELECT Ano AS alert_year, count(*) AS records
        FROM analysis_stage
        GROUP BY Ano
        ORDER BY Ano
    """).df()
    expected_annual = annual.loc[
        annual["alert_year"].between(start_year, end_year)
    ].reset_index(drop=True)
    pd.testing.assert_frame_equal(observed_annual, expected_annual)
    analysis_rows = int(observed_annual["records"].sum())
    assert analysis_rows == 528_809
    assert observed_annual["alert_year"].tolist() == list(
        range(start_year, end_year + 1)
    )

    null_counts = ", ".join(
        f"count(*) - count({quoted(field)})" for field in analysis_columns
    )
    expected_nulls = con.sql(
        f"SELECT {null_counts} FROM analysis_projection"
    ).fetchall()[0]
    observed_nulls = con.sql(f"SELECT {null_counts} FROM analysis_stage").fetchall()[0]
    assert observed_nulls == expected_nulls

    # EXCEPT ALL preserves multiplicity, so duplicate rows affect these counts.
    missing_rows = con.sql("""
        SELECT count(*) FROM (
            SELECT * FROM analysis_projection
            EXCEPT ALL
            SELECT * FROM analysis_stage
        )
    """).fetchall()[0][0]
    extra_rows = con.sql("""
        SELECT count(*) FROM (
            SELECT * FROM analysis_stage
            EXCEPT ALL
            SELECT * FROM analysis_projection
        )
    """).fetchall()[0][0]
    if missing_rows or extra_rows:
        raise ValueError(
            f"Projection reconciliation failed: {missing_rows} missing, {extra_rows} extra rows."
        )

    identifiers = con.sql("""
        SELECT count(Codigo) AS present_sgif_keys,
               count(DISTINCT Codigo) AS distinct_sgif_keys,
               count(*) FILTER (WHERE Reacendimento = 'S') AS flagged_reignitions,
               count(*) FILTER (WHERE Reacendimento IS NULL) AS null_reignition_flags,
               count(*) FILTER (WHERE Reacendimento IS NOT NULL AND Reacendimento <> 'S')
                   AS other_nonnull_reignition_flags,
               count(*) FILTER (WHERE Reacendimento IS NULL AND Reacendimento_IncendioPai IS NOT NULL)
                   AS null_flag_with_parent_field,
               count(*) FILTER (WHERE AreaTotal = 0) AS zero_area_rows
        FROM analysis_stage
    """).df().iloc[0]
    assert (
        identifiers.present_sgif_keys == identifiers.distinct_sgif_keys == analysis_rows
    )

    period_rows = {
        label: int(
            observed_annual.loc[
                observed_annual["alert_year"].between(start, end), "records"
            ].sum()
        )
        for label, (start, end) in strategic_periods.items()
    }
    assert period_rows == {"2016–2020": 69_834, "2021–2025": 40_610}
    complete_after = file_digest(parquet_path)
    assert complete_after == complete_sha256

    reconciliation = pd.Series(
        {
            "Records": f"{analysis_rows:,}",
            "Original columns": len(analysis_columns),
            "Alert years": f"{start_year}–{end_year}",
            "Reference period records (2016–2020)": f"{period_rows['2016–2020']:,}",
            "First cycle records (2021–2025)": f"{period_rows['2021–2025']:,}",
            "Source rows missing from output": missing_rows,
            "Output rows absent from source projection": extra_rows,
            "Annual record counts": f"All {end_year - start_year + 1} years match",
            "NULL counts": "Match for all selected columns",
            "Complete Parquet SHA-256": "Unchanged during validation",
            "Analytical file": (
                "Reused and reconciled" if reused else "Created and reconciled"
            ),
            "Bytes": f"{analysis_stage.stat().st_size:,}",
            "MiB": f"{analysis_stage.stat().st_size / 2**20:.2f}",
        }
    ).to_frame("Result")
    return reconciliation, identifiers


def audit_reignition_fields(con):
    con.sql(f"""
        SELECT *,
               Reacendimento IS NOT DISTINCT FROM 'S' AS direct_s,
               CodCausa IS NOT DISTINCT FROM {quoted_value(REIGNITION_CODE)} AS cause_711,
               nullif(trim(Reacendimento_IncendioPai), '') AS parent_key
        FROM events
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
        "S": 3696,
        "NULL": 525113,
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
        SELECT coalesce(period, '2000–2025') AS period_label, count(*) AS records,
               count(usable_cause_code) AS usable_cause_codes,
               round(100.0 * count(usable_cause_code) / count(*), 2) AS cause_coverage_pct,
               {COUNT_REIGNITIONS} AS code_711,
               min(Ano) FILTER (WHERE Reacendimento IS NOT NULL) AS first_year_with_direct_flag,
               max(Ano) FILTER (WHERE Reacendimento IS NOT NULL) AS last_year_with_direct_flag
        FROM reignition_review GROUP BY GROUPING SETS ((period), ()) ORDER BY period_label
    """).df().set_index("period_label")
    assert reignition_coverage.at["2000–2025", "first_year_with_direct_flag"] == 2000
    assert reignition_coverage.at["2000–2025", "last_year_with_direct_flag"] == 2000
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
        FROM analytical_source
        GROUP BY ClasseArea ORDER BY min_reported_ha
    """).df()
    assert con.sql(f"""
        SELECT count(*) FROM analytical_source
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


def audit_parent_keys(con, reignition_coverage):
    con.sql("""
        SELECT c.Codigo AS child_code, c.period, c.direct_s, c.cause_711,
               c.DHInicio AS child_alert, c.Distrito AS child_district, c.Concelho AS child_municipality,
               p.Codigo AS parent_code, p.Ano AS parent_year, p.DHInicio AS parent_alert,
               p.Distrito AS parent_district, p.Concelho AS parent_municipality,
               p.OriginouReacendimento AS parent_origin_flag
        FROM reignition_review c
        LEFT JOIN fires p ON c.parent_key = p.Codigo
        WHERE c.parent_key IS NOT NULL
    """).create_view("reignition_links")

    link_audit = con.sql("""
        SELECT coalesce(period, '2000–2025') AS period_label,
               count(*) AS parent_fields, count(DISTINCT child_code) AS distinct_children,
               count(parent_code) AS resolved, count(*)-count(parent_code) AS unresolved,
               count(*) FILTER (WHERE parent_year NOT BETWEEN 2000 AND 2025) AS exact_parent_outside_scope,
               count(*) FILTER (WHERE parent_code = child_code) AS self_links,
               count(*) FILTER (WHERE parent_code <> child_code AND parent_alert = child_alert) AS same_alert_nonself,
               count(*) FILTER (WHERE parent_alert > child_alert) AS later_parent_alert,
               count(*) FILTER (WHERE parent_district <> child_district
                                      OR parent_municipality <> child_municipality) AS different_locality,
               count(*) FILTER (WHERE parent_origin_flag = 1) AS parent_flag_yes,
               count(*) FILTER (WHERE direct_s AND parent_code IS NOT NULL) AS direct_s_resolved,
               count(*) FILTER (WHERE cause_711) AS code_711_with_parent_field,
               count(*) FILTER (WHERE cause_711 AND parent_code IS NOT NULL) AS code_711_resolved
        FROM reignition_links GROUP BY GROUPING SETS ((period), ()) ORDER BY period_label
    """).df().set_index("period_label")
    assert link_audit["parent_fields"].eq(link_audit["distinct_children"]).all()
    assert (
        link_audit["parent_fields"]
        .eq(link_audit["resolved"] + link_audit["unresolved"])
        .all()
    )
    assert link_audit.at["2000–2025", "resolved"] == 23079
    link_audit["code_711_exact_match_pct"] = (
        100 * link_audit["code_711_resolved"] / reignition_coverage["code_711"]
    )
    return link_audit
