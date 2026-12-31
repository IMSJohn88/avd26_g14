"""Approved in-memory benchmarks and the Chapter 4 readback checks."""

import math
from decimal import Decimal
import pandas as pd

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
