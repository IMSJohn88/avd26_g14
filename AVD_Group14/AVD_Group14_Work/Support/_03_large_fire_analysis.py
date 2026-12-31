"""Read-only strategic comparisons on the processed events."""

import pandas as pd

from _01_common import FIRES, quoted, quoted_value
from _02_metrics import LARGE_FIRE_HECTARES

REFERENCE, CYCLE = "2016–2020", "2021–2025"
PERIODS = [REFERENCE, CYCLE]
SIZE_CATEGORIES = ["≤100 ha", ">100 ha"]
FOCUSED_FWI_BAND = "30–<50"
VALID_HAZARD_BANDS = ["0–<1", "1–<2", "2–<3", "3–<4", "4–5"]
# Fixed across periods. Six highest pooled large-area named causes after retaining
# the indeterminate category separately. Validate the ranking if the data changes.
DISPLAY_CAUSES = {
    "Incendiarismo - Imputáveis": "Imputable deliberate fires",
    "Acidentais - Transportes e Comunicações": "Transport and communications",
    "Reacendimentos": "Reignitions",
    "Naturais": "Natural causes",
    "Queimadas para gestão de pasto para gado": "Pasture burning",
    "Uso do fogo - Fumar": "Smoking",
    "Indeterminadas": "Indeterminate",
}
TARGETS = {
    "Recorded events": -0.30,
    "Reported area (ha)": -0.30,
    "Mean fire size (ha)": 0.0,
}


def load_strategic_fires(con, fact_path):
    """Use validated event flags and derive the two-size and UTC weekday axes."""
    con.read_parquet(str(fact_path)).create_view("bi_fires", replace=True)
    cause_labels = "\n".join(
        f"WHEN cause_group = {quoted_value(source)} THEN {quoted_value(label)}"
        for source, label in DISPLAY_CAUSES.items()
    )
    con.execute(f"""
        CREATE OR REPLACE TEMP VIEW strategic_fires AS
        SELECT *,
               CASE WHEN reported_area_ha IS NULL OR reported_area_ha < 0 THEN 'Unclassified'
                    WHEN is_large THEN {quoted_value(SIZE_CATEGORIES[1])}
                    ELSE {quoted_value(SIZE_CATEGORIES[0])} END AS principal_size,
               CASE WHEN NULLIF(TRIM(cause_group), '') IS NULL THEN 'Missing classification'
                    ELSE cause_group END AS recorded_cause,
               CASE WHEN NULLIF(TRIM(cause_group), '') IS NULL THEN 'Missing classification'
                    {cause_labels}
                    ELSE 'Other populated causes' END AS cause_display,
               CASE WHEN temperature_c IS NULL THEN 'Missing'
                    WHEN temperature_c < 10 THEN '<10 °C'
                    WHEN temperature_c < 20 THEN '10–<20 °C'
                    WHEN temperature_c < 30 THEN '20–<30 °C'
                    WHEN temperature_c < 35 THEN '30–<35 °C'
                    ELSE '≥35 °C' END AS alert_temperature_band,
               isodow(alert_local) AS weekday_local,
               isodow(alert_utc) AS weekday_utc
        FROM bi_fires
        WHERE strategic_period IN ({', '.join(map(quoted_value, PERIODS))})
    """)
    missing_or_bad = con.sql(f"""
        SELECT COUNT(*) FROM strategic_fires
        WHERE is_large IS DISTINCT FROM (reported_area_ha > {LARGE_FIRE_HECTARES})
           OR district IS NULL OR alert_utc IS NULL
           OR (strategic_period = '{REFERENCE}') IS DISTINCT FROM (alert_year BETWEEN 2016 AND 2020)
           OR (strategic_period = '{CYCLE}') IS DISTINCT FROM (alert_year BETWEEN 2021 AND 2025)
    """).fetchall()[0][0]
    assert (
        missing_or_bad == 0
    ), "Check the strategic period, area flag or population coverage"


def breakdown(con, *dimensions, where="TRUE"):
    """Summarise dimensions at event grain. Shares use full national period totals.

    `where` is a notebook-owned SQL predicate restricting only the numerator and
    within-category denominator. Conditional eligibility is explicit in the output.
    """
    grouping = ", ".join(quoted(key) for key in ("strategic_period", *dimensions))
    return con.sql(f"""
        WITH national AS (
            SELECT strategic_period, COUNT(DISTINCT sgif_event_id) AS events,
                   SUM(reported_area_ha) FILTER (WHERE reported_area_ha >= 0) AS area,
                   COUNT(DISTINCT sgif_event_id) FILTER (WHERE is_large) AS large_events,
                   SUM(reported_area_ha) FILTER (WHERE is_large) AS large_area
            FROM strategic_fires GROUP BY strategic_period
        ), grouped AS (
            SELECT {grouping}, COUNT(DISTINCT sgif_event_id) AS events,
                   COUNT(DISTINCT sgif_event_id) FILTER (WHERE reported_area_ha >= 0) AS area_eligible_events,
                   COALESCE(SUM(reported_area_ha) FILTER (WHERE reported_area_ha >= 0), 0) AS area,
                   COUNT(DISTINCT sgif_event_id) FILTER (WHERE is_large) AS large_events,
                   COALESCE(SUM(reported_area_ha) FILTER (WHERE is_large), 0) AS large_area
            FROM strategic_fires WHERE {where}
            GROUP BY {grouping}
        )
        SELECT g.*, g.large_area / NULLIF(g.large_events, 0) AS mean_large_ha,
               100 * g.events / NULLIF(n.events, 0) AS event_share_pct,
               100 * g.area / NULLIF(n.area, 0) AS area_share_pct,
               100 * g.large_events / NULLIF(n.large_events, 0) AS large_event_share_pct,
               100 * g.large_area / NULLIF(n.large_area, 0) AS large_area_share_pct,
               100 * g.large_events / NULLIF(g.events, 0) AS large_rate_pct,
               100 * g.large_events / NULLIF(g.area_eligible_events, 0) AS eligible_large_rate_pct
        FROM grouped g JOIN national n USING (strategic_period)
        ORDER BY {', '.join(f'g.{quoted(key)}' for key in ('strategic_period', *dimensions))}
    """).df()


def severity_distribution(
    con, *dimensions, large_only=False, where="TRUE", exclude_top=0
):
    """Summarise eligible reported sizes, retaining zeros and count at event grain.

    ``where`` is a notebook-owned SQL predicate. Optional trimming removes exactly
    the largest ``exclude_top`` records within each retained period and population.
    Event keys break exact ties internally and are never returned.
    """
    if not isinstance(exclude_top, int) or exclude_top < 0:
        raise ValueError("exclude_top must be a nonnegative integer")
    grouping = ", ".join(quoted(key) for key in ("strategic_period", *dimensions))
    population = "reported_area_ha >= 0"
    if large_only:
        population += " AND is_large"
    selected = f"SELECT * FROM strategic_fires WHERE {population} AND ({where})"
    if exclude_top:
        selected += f"""
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY strategic_period ORDER BY reported_area_ha DESC, sgif_event_id
            ) > {exclude_top}
        """
    return con.sql(f"""
        SELECT {grouping}, COUNT(DISTINCT sgif_event_id) AS events,
               SUM(reported_area_ha) AS area, AVG(reported_area_ha) AS mean_ha,
               MEDIAN(reported_area_ha) AS median_ha,
               QUANTILE_CONT(reported_area_ha, 0.75) AS p75_ha,
               QUANTILE_CONT(reported_area_ha, 0.90) AS p90_ha,
               QUANTILE_CONT(reported_area_ha, 0.95) AS p95_ha,
               MAX(reported_area_ha) AS max_ha,
               100 * MAX(reported_area_ha) / NULLIF(SUM(reported_area_ha), 0) AS largest_area_pct,
               (SUM(reported_area_ha) - MAX(reported_area_ha)) /
                   NULLIF(COUNT(DISTINCT sgif_event_id) - 1, 0) AS mean_without_largest_ha
        FROM ({selected}) AS eligible
        GROUP BY {grouping} ORDER BY {grouping}
    """).df()


def decompose_mean(distribution, category):
    """Decompose a complete category partition using symmetric midpoint weights.

    Contribution is category area divided by the population-wide event count.
    For a category absent in one period, carry its observed mean into the missing
    period for the decomposition only: its contribution change is all composition.
    """
    counts = (
        distribution.pivot(index=category, columns="strategic_period", values="events")
        .reindex(columns=PERIODS, fill_value=0)
        .fillna(0)
    )
    areas = (
        distribution.pivot(index=category, columns="strategic_period", values="area")
        .reindex(columns=PERIODS, fill_value=0)
        .fillna(0)
    )
    weights = counts / counts.sum()
    means = areas / counts.where(counts.ne(0))
    reference_mean = means[REFERENCE].fillna(means[CYCLE])
    cycle_mean = means[CYCLE].fillna(means[REFERENCE])
    reference_weight, cycle_weight = weights[REFERENCE], weights[CYCLE]
    result = pd.DataFrame(
        {
            "reference_contribution_ha": areas[REFERENCE] / counts[REFERENCE].sum(),
            "cycle_contribution_ha": areas[CYCLE] / counts[CYCLE].sum(),
            "composition_ha": (cycle_weight - reference_weight)
            * (reference_mean + cycle_mean)
            / 2,
            "within_group_size_ha": (cycle_mean - reference_mean)
            * (reference_weight + cycle_weight)
            / 2,
        }
    )
    result["change_ha"] = (
        result.cycle_contribution_ha - result.reference_contribution_ha
    )
    total_change = result.change_ha.sum()
    result["share_of_change_pct"] = (
        100 * result.change_ha / total_change if total_change else float("nan")
    )
    return result


def strategic_scorecard(con):
    """Compare observed national results and the fictional investor targets."""
    totals = breakdown(con).set_index("strategic_period").loc[PERIODS]
    totals["mean_ha"] = totals.area / totals.area_eligible_events
    score = totals[["events", "area", "mean_ha"]].T
    score.index = list(TARGETS)
    score["Observed change (%)"] = 100 * (score[CYCLE] / score[REFERENCE] - 1)
    score["Fictional target (%)"] = pd.Series(TARGETS) * 100
    score["Favourable variance (pp)"] = (
        score["Fictional target (%)"] - score["Observed change (%)"]
    )
    score["Result"] = (
        score["Favourable variance (pp)"].ge(0).map({True: "Met", False: "Missed"})
    )
    return score


def period_changes(table, dimension, measures):
    """Relative changes for levels and percentage-point changes for shares/rates."""
    wide = table.pivot(index=dimension, columns="strategic_period", values=measures)
    for measure in measures:
        reference, cycle = wide[measure][REFERENCE], wide[measure][CYCLE]
        if measure.endswith("_pct"):
            wide[measure, "Change (pp)"] = cycle - reference
        else:
            wide[measure, "Change (%)"] = (
                100 * (cycle - reference) / reference.where(reference.ne(0))
            )
    return wide.reindex(columns=measures, level=0)


def exceptional_burden(con, dimension):
    """By group and period, quantify concentration in its peak year and largest fire."""
    group = quoted(dimension)
    return con.sql(f"""
        WITH annual AS (
            SELECT strategic_period, {group}, alert_year,
                   COUNT(*) AS n, SUM(reported_area_ha) AS ha,
                   MAX(reported_area_ha) AS largest_fire_ha
            FROM strategic_fires WHERE is_large GROUP BY ALL
        ), ranked AS (
            SELECT *, ROW_NUMBER() OVER (cohort ORDER BY ha DESC, alert_year) AS rank,
                   SUM(ha) OVER cohort AS total_ha, SUM(n) OVER cohort AS total_n,
                   MAX(largest_fire_ha) OVER cohort AS max_fire_ha
            FROM annual WINDOW cohort AS (PARTITION BY strategic_period, {group})
        )
        SELECT strategic_period, {group}, alert_year AS peak_year, n AS peak_year_large_fires,
               total_n AS period_large_fires, ha AS peak_year_large_ha, total_ha AS period_large_ha,
               100 * ha / total_ha AS peak_year_area_pct, max_fire_ha AS largest_fire_ha,
               100 * max_fire_ha / total_ha AS largest_fire_area_pct,
               (total_ha - ha) / 4 AS large_ha_per_year_excluding_peak
        FROM ranked WHERE rank = 1 ORDER BY strategic_period, total_ha DESC, {group}
    """).df()


def post_fire_timing(con):
    """Aggregate the validated link and fixed first-child flags by child period."""
    return con.sql("""
        SELECT strategic_period,
               COUNT(*) FILTER (WHERE is_recorded_reignition) AS recorded_reignitions,
               COUNT(*) FILTER (WHERE has_parent_key) AS with_reported_key,
               COUNT(*) FILTER (WHERE parent_exact_match) AS exact_links,
               COUNT(*) FILTER (WHERE parent_link_valid) AS valid_links,
               COUNT(*) FILTER (WHERE parent_end_timing_valid) AS eligible_alerts,
               COUNT(DISTINCT parent_sgif_id) FILTER (WHERE parent_end_timing_valid) AS timed_parents,
               MEDIAN(post_end_gap_hours) FILTER (WHERE parent_end_timing_valid) AS median_hours,
               COUNT(*) FILTER (WHERE parent_end_timing_valid AND post_end_gap_hours <= 24) AS within_24h,
               COUNT(*) FILTER (WHERE parent_end_timing_valid AND post_end_gap_hours <= 48) AS within_48h,
               COUNT(*) FILTER (WHERE parent_end_timing_valid AND post_end_gap_hours <= 72) AS within_72h,
               COUNT(*) FILTER (WHERE is_first_timed_alert) AS first_alerts,
               COUNT(*) FILTER (WHERE is_first_timed_alert AND post_end_gap_hours <= 48) AS first_within_48h,
               100 * within_24h / NULLIF(eligible_alerts, 0) AS within_24h_pct,
               100 * within_48h / NULLIF(eligible_alerts, 0) AS within_48h_pct,
               100 * within_72h / NULLIF(eligible_alerts, 0) AS within_72h_pct,
               100 * first_within_48h / NULLIF(first_alerts, 0) AS first_within_48h_pct,
               100 * eligible_alerts / NULLIF(recorded_reignitions, 0) AS eligible_pct
        FROM strategic_fires GROUP BY strategic_period ORDER BY strategic_period
    """).df()


def fwi_intervals(con, *, pool_daily_tail=False, include_coverage=True):
    """Summarise raw FWI in five-unit intervals with optional coverage diagnostics.

    Use include_coverage=False when reusing the diagnostic table from another
    call on the same population. The first return value is then None.
    """
    coverage = None
    if include_coverage:
        coverage = con.sql("""
            SELECT strategic_period, metric, COUNT(*) AS recorded, COUNT_IF(fwi IS NULL) AS missing,
                   COUNT_IF(fwi < 0) AS negative, MIN(fwi) FILTER (WHERE fwi >= 0) AS valid_min,
                   MAX(fwi) FILTER (WHERE fwi >= 0) AS valid_max
            FROM strategic_fires UNPIVOT INCLUDE NULLS (fwi FOR metric IN (daily_fwi, hourly_fwi))
            GROUP BY ALL ORDER BY 1, 2
        """).df()
    interval = (
        "LEAST(FLOOR(fwi / 5)::INT * 5, 70)"
        if pool_daily_tail
        else "FLOOR(fwi / 5)::INT * 5"
    )
    grouped = con.sql(f"""
        SELECT strategic_period, metric, {interval} AS lower_fwi,
               COUNT(*) AS eligible, COUNT_IF(is_large)::BIGINT AS large_fires,
               COUNT_IF(is_large) / COUNT(*) AS observed_rate,
               SUM(reported_area_ha) FILTER (WHERE is_large) AS large_area,
               AVG(reported_area_ha) FILTER (WHERE is_large) AS mean_large_ha,
               MEDIAN(reported_area_ha) FILTER (WHERE is_large) AS median_large_ha
        FROM strategic_fires UNPIVOT (fwi FOR metric IN (daily_fwi, hourly_fwi))
        WHERE fwi >= 0 AND reported_area_ha >= 0
        {"AND metric = 'daily_fwi'" if pool_daily_tail else ""}
        GROUP BY ALL ORDER BY 1, 2, 3
    """).df()
    return coverage, grouped
