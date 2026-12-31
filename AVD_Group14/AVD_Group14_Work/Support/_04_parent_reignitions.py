"""Parent linkage, child-period diagnostics and fixed-window follow-up."""

from _01_common import quoted, quoted_value
from _02_metrics import LARGE_FIRE_HECTARES, REIGNITION_PREDICATE, source_size_classes

CHECKPOINT_HOURS = (0, 6, 12, 24, 48, 72, 168)
FOLLOWUP_HOURS = CHECKPOINT_HOURS[-1]


def create_parent_followup(con):
    """Use the processed exact-key, chronology, locality and reported-end flags.

    Call after loading the full ``bi_fires`` relation and the strategic parent
    periods with ``load_strategic_fires``. Child links may cross period boundaries.
    """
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


def parent_eligibility(con):
    """Show parent eligibility independently of whether a link was observed."""
    return con.sql(f"""
        SELECT b.strategic_period, b.is_large, COUNT(*) AS recorded,
               COUNT_IF(b.is_recorded_reignition IS TRUE) AS recorded_reignitions,
               COUNT_IF(b.is_recorded_reignition IS NULL) AS unknown_classification,
               COUNT_IF(b.is_recorded_reignition IS FALSE) AS recorded_non_reignitions,
               COUNT_IF(b.is_recorded_reignition IS FALSE AND p.sgif_event_id IS NULL) AS invalid_parent_record,
               COUNT_IF(p.is_recorded_reignition IS FALSE AND p.coverage_h < {FOLLOWUP_HOURS}) AS right_censored,
               COUNT_IF(p.is_recorded_reignition IS FALSE AND p.coverage_h >= {FOLLOWUP_HOURS}) AS eligible
        FROM strategic_fires b LEFT JOIN parent_candidates p USING (sgif_event_id)
        GROUP BY ALL ORDER BY 1, 2
    """).df()


def parent_rates(
    con,
    *dimensions,
    hours=FOLLOWUP_HOURS,
    parent_filter="p.has_usable_cause_code AND p.is_recorded_reignition IS FALSE",
    where="TRUE",
):
    """Compare rates at a fixed window, with cohort membership independent of links.

    Predicates are supplied by repository analysis code. Alternative windows use
    their own administrative eligibility. Use ``parent_curve`` for checkpoints
    that all share the seven-day denominator.
    """
    if not isinstance(hours, int) or hours <= 0:
        raise ValueError("hours must be a positive integer")
    grouping = ", ".join(quoted(key) for key in ("strategic_period", *dimensions))
    return con.sql(f"""
        WITH eligible AS (
            SELECT {grouping}, p.sgif_event_id, COUNT(l.child_id) AS links
            FROM parent_candidates p LEFT JOIN parent_timed_links l
                 ON p.sgif_event_id = l.parent_id AND l.hours <= {hours}
            WHERE p.coverage_h >= {hours} AND ({parent_filter}) AND ({where}) GROUP BY ALL
        )
        SELECT {grouping}, COUNT(*) AS eligible, COUNT_IF(links > 0)::BIGINT AS affected,
               COUNT_IF(links = 0)::BIGINT AS no_observed, SUM(links)::BIGINT AS linked_alerts,
               COUNT_IF(links > 0) / COUNT(*) AS observed_rate
        FROM eligible GROUP BY ALL ORDER BY {grouping}
    """).df()


def parent_curve(con):
    """One fixed parent denominator per period and size, and each first link once."""
    values = ", ".join(f"({h})" for h in CHECKPOINT_HOURS)
    return con.sql(f"""
        SELECT strategic_period, is_large, elapsed_h, COUNT(*) AS eligible,
               COUNT(first_h) AS affected_7d, COUNT_IF(first_h <= elapsed_h)::BIGINT AS affected,
               COUNT_IF(first_h <= elapsed_h) / COUNT(*) AS observed_rate,
               COUNT_IF(first_h <= elapsed_h) / NULLIF(COUNT(first_h), 0) AS affected_share
        FROM parent_seven_day_cohort CROSS JOIN (VALUES {values}) checkpoints(elapsed_h)
        GROUP BY ALL ORDER BY strategic_period, is_large, elapsed_h
    """).df()


def parent_repeat_and_severity(con):
    """Keep repeated-parent summaries separate from child-event area summaries."""
    repeats = con.sql("""
        SELECT strategic_period, is_large, COUNT(*) AS affected, AVG(links) AS mean_links,
               MEDIAN(links) AS median_links, MAX(links) AS max_links,
               COUNT_IF(links >= 2)::BIGINT AS parents_2plus, COUNT_IF(links >= 3)::BIGINT AS parents_3plus,
               AVG(links) FILTER (WHERE link_rank > 1) AS mean_excluding_busiest
        FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY strategic_period, is_large
                       ORDER BY links DESC, sgif_event_id) AS link_rank
            FROM parent_seven_day_cohort WHERE links > 0
        ) GROUP BY ALL ORDER BY 1, 2
    """).df()
    severity = con.sql(f"""
        SELECT p.strategic_period, p.is_large, COUNT(*) AS linked_alerts, COUNT(l.child_area) AS area_n,
               SUM(l.child_area) AS child_area, AVG(l.child_area) AS mean_child_ha,
               MEDIAN(l.child_area) AS median_child_ha, QUANTILE_CONT(l.child_area, .9) AS p90_child_ha,
               MAX(l.child_area) AS max_child_ha, COUNT_IF(l.large_child)::BIGINT AS large_children
        FROM parent_seven_day_cohort p JOIN parent_timed_links l ON l.parent_id = p.sgif_event_id
        WHERE l.hours <= {FOLLOWUP_HOURS} GROUP BY ALL ORDER BY 1, 2
    """).df()
    return repeats, severity


def create_parent_pairs(con):
    """Join code-711 children to the caller's full-release lookup or its retained matches."""
    con.sql(f"""
        SELECT c.Codigo AS child_code, c.period, c.DHInicio AS child_alert,
               c.Distrito AS child_district, c.Concelho AS child_municipality,
               nullif(trim(c.Reacendimento_IncendioPai), '') AS parent_key,
               p.Codigo AS parent_code, p.DHInicio AS parent_alert,
               p.DHFim AS parent_end, p.DHFimEstimado AS estimated_parent_end,
               p.Distrito AS parent_district, p.Concelho AS parent_municipality,
               p.AreaTotal AS parent_area, p.DuracaoHoras AS parent_duration, p.fwi AS parent_fwi,
               p.ClasseArea AS parent_source_size
        FROM events c LEFT JOIN parent_lookup p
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
        SELECT coalesce(period, '2016–2025') AS "Period", count(*) AS "Code 711",
               count(parent_key) AS "Parent key n", count(parent_code) AS "Exact match n"
        FROM reignition_links GROUP BY GROUPING SETS ((period), ()) ORDER BY 1
    """).df().set_index("Period")
    pair_timing = con.sql(f"""
        SELECT coalesce(period, '2016–2025') AS "Period", count(*) AS matched_links,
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
    assert tuple(link_coverage.loc["2016–2025"]) == (6962, 5994, 5944)
    assert pair_timing.at["2016–2025", "matched_links"] == 5677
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
