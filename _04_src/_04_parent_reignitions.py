"""Parent-period follow-up on the validated, event-grain BI extract."""

from _01_common import quoted
from _02_metrics import LARGE_FIRE_HECTARES

CHECKPOINT_HOURS = (0, 6, 12, 24, 48, 72, 168)
FOLLOWUP_HOURS = CHECKPOINT_HOURS[-1]


def create_parent_followup(con):
    """Use the published exact-key, chronology, locality and reported-end flags.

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


def parent_rates(con, *dimensions, hours=FOLLOWUP_HOURS, parent_filter="p.has_usable_cause_code AND p.is_recorded_reignition IS FALSE", where="TRUE"):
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
