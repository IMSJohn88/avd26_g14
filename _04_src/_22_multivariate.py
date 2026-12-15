"""Targeted DuckDB cross-tabulations and linked parent-fire analysis."""

import numpy as np
import pandas as pd

from _01_common import quoted, quoted_value
from _02_metrics import (
    COUNT_AREA,
    COUNT_CAUSES,
    COUNT_EVENTS,
    COUNT_REIGNITIONS,
    MEAN_AREA,
    MEDIAN_AREA,
    SUM_AREA,
    REIGNITION_PREDICATE,
    large_fire_count,
    large_fire_condition,
)
from _21_univariate import MISSING

SEVERITY_MEASURES = ["Events", "Area ha", "Mean ha", "Median ha", "Large n", "Area n"]
REIGNITION_COHORT = (
    f"CASE WHEN {REIGNITION_PREDICATE} THEN 'Code 711' ELSE 'Other recorded events' END"
)


def source_size_classes(codes, labels):
    return (
        "CASE ClasseArea "
        + " ".join(
            f"WHEN {quoted_value(code)} THEN {quoted_value(label)}"
            for code, label in zip(codes, labels, strict=True)
        )
        + f" ELSE {quoted_value(MISSING)} END"
    )


def summarize(con, cross_tables, name, dimensions, metrics, *, where, large_cutoff):
    measures = {
        "Events": COUNT_EVENTS,
        "Area ha": SUM_AREA,
        "Mean ha": MEAN_AREA,
        "Median ha": MEDIAN_AREA,
        "Large n": large_fire_count(large_cutoff),
        "Area n": COUNT_AREA,
        "Cause n": COUNT_CAUSES,
        "Code 711": COUNT_REIGNITIONS,
    }
    groups = [
        f"{expression} AS {quoted(label)}" for label, expression in dimensions.items()
    ]
    aggregates = [f'{measures[label]} AS "{label}"' for label in metrics]
    table = con.sql(f"""
        SELECT {", ".join(groups + aggregates)}
        FROM events WHERE {where}
        GROUP BY ALL ORDER BY {", ".join(str(i + 1) for i in range(len(groups)))}
    """).df()
    # Check each period independently when present, including missing dimension rows.
    additive_measures = {
        "Events",
        "Area ha",
        "Large n",
        "Area n",
        "Cause n",
        "Code 711",
    }
    totals = [label for label in metrics if label in additive_measures]
    period_groups = table.groupby("Period") if "Period" in table else [(None, table)]
    for period_label, rows in period_groups:
        scope = (
            where
            if period_label is None
            else f"({where}) AND period = {quoted_value(period_label)}"
        )
        direct = con.sql(
            f"SELECT {', '.join(measures[label] for label in totals)} FROM events WHERE {scope}"
        ).fetchall()[0]
        np.testing.assert_allclose(
            rows[totals].sum().astype(float),
            [float(value or 0) for value in direct],
            rtol=1e-12,
        )
    if "Large n" in table and "Area n" in table:
        table["Large %"] = pct(table["Large n"], table["Area n"])
    if "Code 711" in table:
        assert table["Code 711"].isna().equals(table["Cause n"].eq(0))
    assert name not in cross_tables
    cross_tables[name] = table
    return table


def pct(numerator, denominator):
    return 100 * numerator / denominator.replace(0, np.nan)


def size_class_severity(con, summarize, source_size_expr, strategic, large_cutoff):
    strategic_sizes = summarize(
        "Period × source size",
        {"Period": "period", "Size ha": source_size_expr},
        SEVERITY_MEASURES,
    )
    strategic_sizes["Period area %"] = pct(
        strategic_sizes["Area ha"],
        strategic_sizes.groupby("Period")["Area ha"].transform("sum"),
    )
    upper_tail = con.sql(f"""
        SELECT period AS "Period", count(*) AS "Large n",
               sum(reported_ha) AS "Large ha", avg(reported_ha) AS "Mean ha",
               median(reported_ha) AS "Median ha", quantile_cont(reported_ha, .9) AS "P90 ha",
               max(reported_ha) AS "Max ha",
               (sum(reported_ha)-max(reported_ha))/(count(*)-1) AS "Mean without largest ha",
               avg(reported_ha) FILTER (WHERE ClasseArea <> '[Area+1000]') AS "Mean below top source class ha"
        FROM events WHERE {strategic} AND {large_fire_condition(large_cutoff)}
        GROUP BY period ORDER BY period
    """).df()
    np.testing.assert_array_equal(
        upper_tail["Large n"], strategic_sizes.groupby("Period")["Large n"].sum()
    )
    return strategic_sizes, upper_tail


def annual_large_fires(summarize, large_cutoff):
    return summarize(
        "Annual large-fire outcomes",
        {"Year": "Ano"},
        ["Events", "Area ha", "Mean ha", "Median ha"],
        where=large_fire_condition(large_cutoff),
    )


def reference_year_sensitivity(annual_matrix, reference_years, cycle_years, focal_year):
    bench_years = annual_matrix[annual_matrix["Alert year"].between(*reference_years)]
    cycle_annual_area = annual_matrix.loc[
        annual_matrix["Alert year"].between(*cycle_years), "M03"
    ].mean()
    leave_one_out = (
        (bench_years["M03"].sum() - bench_years["M03"]) / (len(bench_years) - 1)
    ).rename("Reference ha/year without year")
    reference_sensitivity = pd.concat(
        [bench_years["Alert year"], leave_one_out], axis=1
    )
    reference_sensitivity["Cycle ha/year"] = cycle_annual_area
    benchmark_areas = [
        bench_years["M03"].mean(),
        reference_sensitivity.set_index("Alert year").at[
            focal_year, leave_one_out.name
        ],
        cycle_annual_area,
    ]
    return reference_sensitivity, benchmark_areas


def district_severity(
    summarize,
    district_expr,
    season_expr,
    districts,
    reference,
    cycle,
    focus,
    strategic,
    large_cutoff,
):
    district_period = summarize(
        "Period × district",
        {"Period": "period", "District": district_expr},
        SEVERITY_MEASURES,
    )
    district_year = summarize(
        "Year × district", {"Year": "Ano", "District": district_expr}, SEVERITY_MEASURES
    )
    district_season = summarize(
        "Period × district × season",
        {"Period": "period", "District": district_expr, "Season": season_expr},
        ["Events", "Area ha", "Large n"],
    )
    district_season["District period area %"] = pct(
        district_season["Area ha"],
        district_season.groupby(["Period", "District"])["Area ha"].transform("sum"),
    )
    district_change = pd.DataFrame(index=districts)
    for metric in ["Events", "Area ha", "Large n", "Mean ha"]:
        values = district_period.pivot(
            index="District", columns="Period", values=metric
        ).reindex(
            index=districts,
            columns=[reference, cycle],
        )
        district_change[f"Ref {metric}"] = values[reference]
        district_change[f"Cycle {metric}"] = values[cycle]
        district_change[f"{metric} change %"] = pct(
            values[cycle] - values[reference], values[reference]
        )
    assert len(districts) == 18
    assert set(
        district_change.query("`Events change %` < 0 and `Area ha change %` > 0").index
    ) == set(focus)
    district_large = summarize(
        "Period × district, large events",
        {"Period": "period", "District": district_expr},
        ["Events", "Area ha", "Mean ha", "Median ha"],
        where=f"{strategic} AND {large_fire_condition(large_cutoff)}",
    )
    return (
        district_period,
        district_year,
        district_season,
        district_change,
        district_large,
    )


def district_peak_years(con, district_change, reference_years, cycle_years):
    peaks = (
        con.sql(f"""
        WITH annual AS (
            SELECT Distrito AS "District", Ano AS "Year", sum(reported_ha) AS area
            FROM events WHERE Ano BETWEEN {cycle_years[0]} AND {cycle_years[1]} GROUP BY ALL
        )
        SELECT "District", arg_max("Year", area ORDER BY "Year") AS "Peak year",
               max(area) AS "Peak ha", 100*max(area)/nullif(sum(area),0) AS "Peak % of cycle area",
               (sum(area) - max(area))/({cycle_years[1]} - {cycle_years[0]}) AS "Cycle ha/year without peak"
        FROM annual GROUP BY "District"
    """)
        .df()
        .set_index("District")
        .join(
            district_change["Ref Area ha"]
            .div(reference_years[1] - reference_years[0] + 1)
            .rename("Reference ha/year")
        )
    )
    return peaks


def large_fires_by_season_hour(
    summarize,
    season_expr,
    hour_band_expr,
    source_size_expr,
    seasons,
    hour_bands,
    periods,
):
    season_hour = summarize(
        "Period × season × UTC hour × size",
        {
            "Period": "period",
            "Season": season_expr,
            "UTC hours": hour_band_expr,
            "Size ha": source_size_expr,
        },
        ["Events", "Large n"],
    )
    hour_large = (
        season_hour.groupby(["Season", "Period", "UTC hours"])["Large n"]
        .sum()
        .unstack(["Period", "UTC hours"], fill_value=0)
        .reindex(
            index=seasons,
            columns=pd.MultiIndex.from_product([periods, hour_bands]),
            fill_value=0,
        )
    )
    np.testing.assert_array_equal(
        hour_large.T.groupby(level=0, sort=False).sum().sum(axis=1),
        season_hour.groupby("Period")["Large n"].sum().reindex(periods),
    )
    return hour_large


def cause_severity(summarize, cause_expr, cause_coverage, reference, cycle, deliberate):
    cause_period = summarize(
        "Period × cause",
        {"Period": "period", "Cause": cause_expr},
        ["Events", "Area ha", "Large n", "Area n", "Cause n"],
    )
    cause_populated = ~cause_period["Cause"].isin([MISSING, "Blank"])
    cause_denominators = cause_period.groupby("Period")[
        ["Events", "Area ha", "Large n", "Cause n"]
    ].sum()
    cause_denominators["Group n"] = (
        cause_period[cause_populated].groupby("Period")["Events"].sum()
    )
    cause_denominators["Group %"] = pct(
        cause_denominators["Group n"], cause_denominators["Events"]
    )
    cause_denominators["Code %"] = pct(
        cause_denominators["Cause n"], cause_denominators["Events"]
    )
    for metric in ["Events", "Area ha", "Large n"]:
        cause_period[f"{metric} % of period"] = pct(
            cause_period[metric], cause_period["Period"].map(cause_denominators[metric])
        )
    cause_period["Events % of populated groups"] = pct(
        cause_period["Events"],
        cause_period["Period"].map(cause_denominators["Group n"]),
    ).where(cause_populated)
    np.testing.assert_array_equal(
        cause_denominators["Group n"],
        cause_coverage.set_index("period").loc[[reference, cycle], "populated_groups"],
    )
    deliberate_cycle = cause_period.set_index(["Period", "Cause"]).loc[
        (cycle, deliberate)
    ]
    assert (
        deliberate_cycle["Events"] == 7547
        and round(deliberate_cycle["Area ha"]) == 233663
    )
    return cause_period, cause_denominators


def focal_cause_breakdowns(
    summarize,
    cause_expr,
    source_size_expr,
    season_expr,
    district_expr,
    strategic,
    cause_focus,
):
    cause_size = summarize(
        "Period × cause × source size",
        {"Period": "period", "Cause": cause_expr, "Size ha": source_size_expr},
        ["Events", "Area ha", "Large n", "Area n"],
    )
    cause_season = summarize(
        "Period × cause × season",
        {"Period": "period", "Cause": cause_expr, "Season": season_expr},
        ["Events", "Area ha", "Large n", "Area n"],
    )
    cause_district = summarize(
        "Period × focal causes × district",
        {"Period": "period", "Cause": cause_expr, "District": district_expr},
        ["Events", "Area ha", "Large n", "Area n"],
        where=f"{strategic} AND GrupoCausa IN ({', '.join(map(quoted_value, cause_focus))})",
    )
    return cause_size, cause_season, cause_district


def daily_fwi_severity(
    summarize, weather_dimensions, weather_measures, fwi_threshold_expr
):
    fwi_period = summarize("Period × daily FWI", weather_dimensions, weather_measures)
    for metric in ["Events", "Area ha"]:
        fwi_period[f"{metric} % of period"] = pct(
            fwi_period[metric], fwi_period.groupby("Period")[metric].transform("sum")
        )
    fwi_thresholds = summarize(
        "Period × FWI thresholds",
        {"Period": "period", "FWI threshold": fwi_threshold_expr},
        weather_measures,
    )
    fwi_thresholds["Area % of period"] = pct(
        fwi_thresholds["Area ha"],
        fwi_thresholds.groupby("Period")["Area ha"].transform("sum"),
    )
    return fwi_period, fwi_thresholds


def environmental_coverage(con, strategic):
    return con.sql(f"""
        SELECT period, count(*) AS events, count(fwi) AS fwi_n, count(ndvi) AS ndvi_n,
               count(ndii7) AS ndii7_n, count(Perigosidade) AS structural_n,
               count(*) FILTER (WHERE fwi IS NOT NULL AND ndvi IS NOT NULL) AS fwi_ndvi_n,
               count(*) FILTER (WHERE fwi IS NOT NULL AND ndii7 IS NOT NULL) AS fwi_ndii7_n,
               count(*) FILTER (WHERE fwi IS NOT NULL AND Perigosidade IS NOT NULL) AS fwi_structural_n
        FROM events WHERE {strategic} GROUP BY period ORDER BY period
    """).df().set_index("period")


def fwi_context(
    summarize,
    weather_dimensions,
    weather_measures,
    ndvi_expr,
    ndii_expr,
    hazard_expr,
    district_expr,
    season_expr,
):
    vegetation_weather = summarize(
        "Period × FWI × NDVI",
        {**weather_dimensions, "NDVI": ndvi_expr},
        weather_measures,
    )
    moisture_weather = summarize(
        "Period × FWI × NDII7",
        {**weather_dimensions, "NDII7": ndii_expr},
        weather_measures,
    )
    hazard_weather = summarize(
        "Period × FWI × structural hazard",
        {**weather_dimensions, "Hazard": hazard_expr},
        weather_measures,
    )
    district_weather = summarize(
        "Period × FWI × district",
        {**weather_dimensions, "District": district_expr},
        weather_measures,
    )
    season_weather = summarize(
        "Period × FWI × season",
        {**weather_dimensions, "Season": season_expr},
        weather_measures,
    )
    return (
        vegetation_weather,
        moisture_weather,
        hazard_weather,
        district_weather,
        season_weather,
    )


def district_vegetation_at_fwi(
    summarize,
    district_expr,
    ndvi_expr,
    weather_measures,
    strategic,
    fwi_lower,
    fwi_upper,
):
    return summarize(
        "Period × district × NDVI at FWI 30–<50",
        {"Period": "period", "District": district_expr, "NDVI": ndvi_expr},
        weather_measures,
        where=f"{strategic} AND fwi >= {fwi_lower} AND fwi < {fwi_upper}",
    )


def alert_channel_mix(summarize, alert_expr, source_size_expr):
    alert_period = summarize(
        "Period × alert source",
        {"Period": "period", "Channel": alert_expr},
        ["Events", "Area n", "Median ha", "Large n", "Area ha"],
    )
    alert_size = summarize(
        "Period × alert source × size",
        {"Period": "period", "Channel": alert_expr, "Size ha": source_size_expr},
        ["Events", "Area ha"],
    )
    alert_known = ~alert_period["Channel"].isin([MISSING, "Blank"])
    alert_totals = alert_period.groupby("Period")["Events"].sum()
    alert_valid = alert_period[alert_known].groupby("Period")["Events"].sum()
    alert_period["All events %"] = pct(
        alert_period["Events"], alert_period["Period"].map(alert_totals)
    )
    alert_period["Populated channel %"] = pct(
        alert_period["Events"], alert_period["Period"].map(alert_valid)
    ).where(alert_known)
    coverage = pd.DataFrame(
        {
            "Events": alert_totals,
            "Channel n": alert_valid,
            "Channel %": pct(alert_valid, alert_totals),
        }
    )
    return alert_period, alert_size, coverage


def intervention_context(
    summarize,
    response_expr,
    weather_measures,
    source_size_expr,
    fwi_expr,
    distance_expr,
    nearby_expr,
):
    response_dimensions = {"Period": "period", "Response": response_expr}
    response_period = summarize(
        "Period × recorded response", response_dimensions, weather_measures
    )
    response_size = summarize(
        "Period × recorded response × size",
        {**response_dimensions, "Size ha": source_size_expr},
        ["Events", "Area ha"],
    )
    response_fwi = summarize(
        "Period × recorded response × FWI",
        {**response_dimensions, "FWI": fwi_expr},
        weather_measures,
    )
    response_distance = summarize(
        "Period × recorded response × distance",
        {**response_dimensions, "Station distance": distance_expr},
        weather_measures,
    )
    response_simultaneous = summarize(
        "Period × recorded response × simultaneous events",
        {**response_dimensions, "Nearby fires": nearby_expr},
        weather_measures,
    )
    return (
        response_period,
        response_size,
        response_fwi,
        response_distance,
        response_simultaneous,
    )


def reignition_shares(table):
    table["Code 711 % of all"] = pct(table["Code 711"], table["Events"])
    table["Code 711 % of usable codes"] = pct(table["Code 711"], table["Cause n"])
    table["Cause coverage %"] = pct(table["Cause n"], table["Events"])


def recorded_reignition_breakdown(
    summarize, district_expr, season_expr, weather_dimensions, ndvi_expr, ndii_expr
):
    reignition_metrics = ["Events", "Code 711", "Cause n"]
    reign_geo = summarize(
        "Period × district, recorded reignitions",
        {"Period": "period", "District": district_expr},
        reignition_metrics,
    )
    reign_season = summarize(
        "Period × district × season, recorded reignitions",
        {"Period": "period", "District": district_expr, "Season": season_expr},
        reignition_metrics,
    )
    reign_fwi = summarize(
        "Period × FWI, recorded reignitions", weather_dimensions, reignition_metrics
    )
    reign_ndvi = summarize(
        "Period × NDVI, recorded reignitions",
        {"Period": "period", "NDVI": ndvi_expr},
        reignition_metrics,
    )
    reign_ndii = summarize(
        "Period × NDII7, recorded reignitions",
        {"Period": "period", "NDII7": ndii_expr},
        reignition_metrics,
    )
    reign_year = summarize(
        "Annual recorded reignition and coverage",
        {"Year": "Ano"},
        reignition_metrics,
        where="TRUE",
    )
    for table in [
        reign_geo,
        reign_season,
        reign_fwi,
        reign_ndvi,
        reign_ndii,
        reign_year,
    ]:
        reignition_shares(table)
        assert (table["Code 711"].fillna(0) <= table["Cause n"]).all()
    return reign_geo, reign_season, reign_fwi, reign_ndvi, reign_ndii, reign_year


def reignition_cohort_profile(con, strategic, cause_denominators, cohort_expr):
    reign_profile = con.sql(f"""
        SELECT period AS "Period", {cohort_expr} AS "Cohort", {COUNT_EVENTS} AS "Events",
               {COUNT_CAUSES} AS "Cause n", {SUM_AREA} AS "Area ha",
               {MEAN_AREA} AS "Mean ha", {MEDIAN_AREA} AS "Median ha",
               count(DuracaoHoras) AS "Reported duration n", median(DuracaoHoras) AS "Median reported hours",
               count(DuracaoHorasEstimado) AS "Estimated duration n",
               median(DuracaoHorasEstimado) AS "Median estimated hours",
               count(fwi) AS "FWI n", median(fwi) AS "Median FWI",
               count(ndvi) AS "NDVI n", median(ndvi) AS "Median NDVI",
               count(ndii7) AS "NDII7 n", median(ndii7) AS "Median NDII7"
        FROM events WHERE {strategic} GROUP BY ALL ORDER BY 1, 2
    """).df()
    reign_profile["Cause coverage %"] = pct(
        reign_profile["Cause n"], reign_profile["Events"]
    )
    np.testing.assert_array_equal(
        reign_profile.query('Cohort == "Code 711"')["Events"], [4985, 1977]
    )
    np.testing.assert_allclose(
        reign_profile.groupby("Period")["Area ha"].sum(), cause_denominators["Area ha"]
    )
    return reign_profile


def reignition_cohort_breakdowns(summarize, weather_dimensions, cohort_expr, ndvi_expr):
    reign_conditions = summarize(
        "Period × cohort × FWI × NDVI",
        {**weather_dimensions, "Cohort": cohort_expr, "NDVI": ndvi_expr},
        ["Events"],
    )
    reign_month = summarize(
        "Period × month × cohort",
        {"Period": "period", "Month": "Mes", "Cohort": cohort_expr},
        ["Events"],
    )
    return reign_conditions, reign_month


def create_parent_pairs(con, complete_path):
    con.read_parquet(str(complete_path)).create_view(
        "reignition_parent_source", replace=True
    )
    assert con.sql(
        "SELECT count(*), count(Codigo), count(DISTINCT Codigo) FROM reignition_parent_source"
    ).fetchall()[0] == (824488, 824488, 824488)

    con.sql(f"""
        SELECT c.Codigo AS child_code, c.period, c.DHInicio AS child_alert,
               c.Distrito AS child_district, c.Concelho AS child_municipality,
               nullif(trim(c.Reacendimento_IncendioPai), '') AS parent_key,
               p.Codigo AS parent_code, p.DHInicio AS parent_alert,
               p.DHFim AS parent_end, p.DHFimEstimado AS estimated_parent_end,
               p.Distrito AS parent_district, p.Concelho AS parent_municipality,
               p.AreaTotal AS parent_area, p.DuracaoHoras AS parent_duration, p.fwi AS parent_fwi,
               p.ClasseArea AS parent_source_size
        FROM events c LEFT JOIN reignition_parent_source p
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


def parent_link_timing(con, reference, cycle, timing_hours, tail_days):
    period_filter = ", ".join(map(quoted_value, (reference, cycle)))
    link_coverage = con.sql("""
        SELECT coalesce(period, '2000–2025') AS "Period", count(*) AS "Code 711",
               count(parent_key) AS "Parent key n", count(parent_code) AS "Exact match n"
        FROM reignition_links GROUP BY GROUPING SETS ((period), ()) ORDER BY 1
    """).df().set_index("Period")
    pair_timing = con.sql(f"""
        SELECT coalesce(period, '2000–2025') AS "Period", count(*) AS matched_links,
               count(DISTINCT child_code) AS unique_children, count(DISTINCT parent_code) AS unique_parents,
               count(reported_end_gap_h) AS valid_reported_end,
               count(DISTINCT parent_code) FILTER (WHERE reported_end_gap_h IS NOT NULL) AS timed_parents,
               count(*) FILTER (WHERE parent_end IS NULL) AS missing_reported_end,
               count(*) FILTER (WHERE parent_end < parent_alert) AS end_before_parent_alert,
               count(*) FILTER (WHERE parent_end > child_alert) AS child_before_reported_end,
               count(*) FILTER (WHERE parent_end = child_alert) AS child_at_reported_end,
               median(reported_end_gap_h) AS median_from_reported_end_h,
               count(*) FILTER (WHERE reported_end_gap_h <= {timing_hours[0]}) AS within_24h,
               count(*) FILTER (WHERE reported_end_gap_h <= {timing_hours[1]}) AS within_48h,
               count(*) FILTER (WHERE reported_end_gap_h <= {timing_hours[2]}) AS within_72h,
               count(*) FILTER (WHERE reported_end_gap_h > {tail_days}*24) AS reported_gap_over_30d,
               count(estimated_end_gap_h) AS valid_estimated_end,
               median(estimated_end_gap_h) AS median_from_estimated_end_h
        FROM reignition_matched_pairs GROUP BY GROUPING SETS ((period), ()) ORDER BY 1
    """).df().set_index("Period")
    assert pair_timing["matched_links"].equals(pair_timing["unique_children"])
    assert (
        pair_timing["matched_links"]
        .eq(
            pair_timing[
                [
                    "valid_reported_end",
                    "missing_reported_end",
                    "end_before_parent_alert",
                    "child_before_reported_end",
                    "child_at_reported_end",
                ]
            ].sum(axis=1)
        )
        .all()
    )
    assert tuple(link_coverage.loc["2000–2025"]) == (33034, 27744, 22065)
    assert pair_timing.at["2000–2025", "matched_links"] == 20615
    assert pair_timing.loc[
        cycle, ["valid_reported_end", "within_24h", "within_48h", "within_72h"]
    ].tolist() == [1424, 476, 715, 861]
    assert round(pair_timing.at[cycle, "median_from_reported_end_h"], 2) == 47.79
    assert (link_coverage["Exact match n"] >= pair_timing["matched_links"]).all()
    post_end_gaps = con.sql(f"""
        SELECT period, parent_code, reported_end_gap_h FROM reignition_matched_pairs
        WHERE period IN ({period_filter}) AND reported_end_gap_h IS NOT NULL
    """).df()
    assert len(post_end_gaps) == int(
        pair_timing.loc[[reference, cycle], "valid_reported_end"].sum()
    )
    assert post_end_gaps["reported_end_gap_h"].gt(0).all()
    return link_coverage, pair_timing, post_end_gaps


def first_alert_per_parent(con, pair_timing, cutoff_h):
    con.sql("""
        SELECT *, row_number() OVER (PARTITION BY period, parent_code
                                      ORDER BY child_alert, child_code) AS observed_rank,
               month(parent_alert) AS parent_month
        FROM reignition_matched_pairs WHERE reported_end_gap_h IS NOT NULL
    """).create_view("timed_reignition_links", replace=True)
    timing_counts = con.sql(f"""
        WITH by_parent AS (
            SELECT period, parent_code, count(*) AS links, min(reported_end_gap_h) AS first_h
            FROM timed_reignition_links GROUP BY ALL
        )
        SELECT period AS "Period", count(*) AS "Timed parents", sum(links)::BIGINT AS "Timed alerts",
               count(*) FILTER (WHERE links > 1) AS "Parents with multiple timed alerts",
               median(first_h) AS "First observed median h", count(*) FILTER (WHERE first_h <= {cutoff_h}) AS "Parents within 48 h"
        FROM by_parent GROUP BY period ORDER BY period
    """).df().set_index("Period")
    assert timing_counts["Timed alerts"].equals(
        pair_timing.loc[timing_counts.index, "valid_reported_end"]
    )
    assert timing_counts["Timed parents"].equals(
        pair_timing.loc[timing_counts.index, "timed_parents"]
    )
    return timing_counts


def parent_timing_breakdown(
    con, dimension, expression, pair_timing, periods, cutoff_h, sparse_n
):
    period_filter = ", ".join(map(quoted_value, periods))
    table = con.sql(f"""
        SELECT period AS "Period", {expression} AS "{dimension}", count(*) AS "Alerts",
               count(DISTINCT parent_code) AS "Parents",
               count(*) FILTER (WHERE observed_rank = 1) AS "First observed alerts",
               median(reported_end_gap_h) AS "Median h",
               quantile_cont(reported_end_gap_h, .25) AS "Q25 h", quantile_cont(reported_end_gap_h, .75) AS "Q75 h",
               count(*) FILTER (WHERE reported_end_gap_h <= {cutoff_h}) AS "Within 48 h",
               median(reported_end_gap_h) FILTER (WHERE observed_rank = 1) AS "First observed median h"
        FROM timed_reignition_links WHERE period IN ({period_filter})
        GROUP BY ALL ORDER BY 1, 2
    """).df()
    totals = table.groupby("Period")[
        ["Alerts", "First observed alerts", "Within 48 h"]
    ].sum()
    np.testing.assert_array_equal(
        totals,
        pair_timing.loc[
            totals.index, ["valid_reported_end", "timed_parents", "within_48h"]
        ],
    )
    assert table["Parents"].equals(table["First observed alerts"])
    table["Within 48 h %"] = pct(table["Within 48 h"], table["Alerts"])
    table["Small group"] = table["Alerts"].lt(sparse_n)
    return table


def check_strategic_reignitions(con, strategic_matrix, reference, cycle, strategic):
    direct_strategic = con.sql(f"""
        SELECT CASE WHEN Ano <= 2020 THEN '2016–2020' ELSE '2021–2025' END AS period,
               count(DISTINCT Codigo) AS recorded,
               count(DISTINCT Codigo) FILTER (WHERE CodCausa = '711') AS recorded_reignitions,
               count(nullif(nullif(trim(CodCausa), ''), '0')) AS usable_cause_codes,
               count(nullif(trim(TipoCausa), '')) AS populated_cause_types
        FROM source WHERE {strategic} GROUP BY period ORDER BY period
    """).df().set_index("period")
    assert direct_strategic["recorded_reignitions"].tolist() == [4985, 1977]
    np.testing.assert_array_equal(
        strategic_matrix.loc["M02", [reference, cycle]],
        direct_strategic["recorded_reignitions"],
    )
    direct_strategic["Share of all recorded events (%)"] = (
        100 * direct_strategic["recorded_reignitions"] / direct_strategic["recorded"]
    )
    direct_strategic["Cause-code coverage (%)"] = (
        100 * direct_strategic["usable_cause_codes"] / direct_strategic["recorded"]
    )
    np.testing.assert_array_equal(
        direct_strategic["Share of all recorded events (%)"].round(2), [7.14, 4.87]
    )
    return direct_strategic


def validate_cross_tabs(period_matrix, strategic_sizes, district_period, reign_geo):
    # Reconcile key cross-tabs to independent one-dimensional period totals.
    for table, keys in [
        (strategic_sizes, ["Events", "Area ha", "Large n"]),
        (district_period, ["Events", "Area ha", "Large n"]),
        (reign_geo, ["Events", "Code 711", "Cause n"]),
    ]:
        baseline_columns = {
            "Events": "M01",
            "Area ha": "M03",
            "Large n": "M06",
            "Code 711": "M02",
            "Cause n": "cause_code_n",
        }
        aggregated = table.groupby("Period")[keys].sum()
        expected = period_matrix.set_index("Strategic period").loc[
            aggregated.index, [baseline_columns[k] for k in keys]
        ]
        np.testing.assert_allclose(
            aggregated.astype(float), expected.astype(float), rtol=1e-12
        )
