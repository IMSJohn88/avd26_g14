"""DuckDB implementation of the eight core metrics documented in the dataset notebook."""

import numpy as np
import pandas as pd

from _01_common import quoted, quoted_value

REIGNITION_CODE = "711"
LARGE_FIRE_HECTARES = 100
REIGNITION_PREDICATE = f"CodCausa = '{REIGNITION_CODE}'"
USABLE_CAUSE_CODE = "NULLIF(NULLIF(trim(CodCausa), ''), '0')"
REPORTED_HECTARES = "CASE WHEN AreaTotal >= 0 THEN AreaTotal END"
COUNT_EVENTS = "count(DISTINCT Codigo)"
COUNT_CAUSES = "count(usable_cause_code)"
COUNT_REIGNITIONS = (
    f"CASE WHEN {COUNT_CAUSES} > 0 THEN {COUNT_EVENTS} "
    f"FILTER (WHERE {REIGNITION_PREDICATE}) END"
)
SUM_AREA = "sum(reported_ha)"
MEAN_AREA = "avg(reported_ha)"
MEDIAN_AREA = "median(reported_ha)"
COUNT_AREA = "count(reported_ha)"


def large_fire_condition(cutoff=LARGE_FIRE_HECTARES, area="reported_ha"):
    return f"{area} > {cutoff}"


def large_fire_count(cutoff=LARGE_FIRE_HECTARES):
    return f"count(*) FILTER (WHERE {large_fire_condition(cutoff)})"


def create_events(con, source):
    """Expose the period and eligible area and cause expressions for aggregation."""
    con.sql(f"""
        SELECT *,
               CASE WHEN Ano < 2016 THEN '2000–2015'
                    WHEN Ano <= 2020 THEN '2016–2020' ELSE '2021–2025' END AS period,
               {REPORTED_HECTARES} AS reported_ha,
               {USABLE_CAUSE_CODE} AS usable_cause_code
        FROM {quoted(source)}
    """).create_view("events", replace=True)


def grouped_metrics(
    con, dimensions=None, where="TRUE", *, large_cutoff=LARGE_FIRE_HECTARES
):
    """Calculate M01–M08 and the underlying denominators at the requested grain."""
    groups = dimensions or {}
    group_sql = "".join(
        f"{expression} AS {quoted(key)}, " for key, expression in groups.items()
    )
    return con.sql(f"""
        WITH aggregated AS (
            SELECT {group_sql}
                   {COUNT_EVENTS} AS M01, {COUNT_REIGNITIONS} AS M02,
                   {COUNT_CAUSES} AS cause_code_n,
                   {SUM_AREA} AS M03, {MEAN_AREA} AS M04, {MEDIAN_AREA} AS M05,
                   CASE WHEN {COUNT_AREA} > 0 THEN {large_fire_count(large_cutoff)} END AS M06,
                   {COUNT_AREA} AS eligible,
                   coalesce({SUM_AREA} FILTER (WHERE {large_fire_condition(large_cutoff)}), 0) AS large_ha
            FROM events
            WHERE {where}
            GROUP BY ALL
        )
        SELECT *, 100.0 * M06 / nullif(eligible, 0) AS M07,
                  100.0 * large_ha / nullif(M03, 0) AS M08
        FROM aggregated
    """).df()


def reconcile_metrics(table, total):
    """Check that additive metrics and shares agree with their scope totals."""
    additive = ["M01", "M03", "M06", "eligible", "large_ha", "cause_code_n"]
    np.testing.assert_allclose(
        table[additive].sum().astype(float), total[additive].astype(float), rtol=1e-12
    )
    covered = table["cause_code_n"].gt(0)
    assert table["M02"].isna().equals(~covered)
    assert (
        table.loc[covered, "M02"].between(0, table.loc[covered, "cause_code_n"]).all()
    )
    if pd.isna(total["M02"]):
        assert not covered.any()
    else:
        assert table["M02"].sum() == total["M02"]
    np.testing.assert_allclose(
        (table["M04"] * table["eligible"]).sum() / total["eligible"],
        total["M04"],
        rtol=1e-12,
    )
    np.testing.assert_allclose(
        table["M07"].astype(float),
        100 * table["M06"].astype(float) / table["eligible"].replace(0, np.nan),
        equal_nan=True,
    )
    np.testing.assert_allclose(
        table["M08"],
        100 * table["large_ha"] / table["M03"].replace(0.0, np.nan),
        equal_nan=True,
    )


MISSING = "Missing (NULL)"


def category(field):
    return (
        f"CASE WHEN {field} IS NULL THEN '{MISSING}' "
        f"WHEN trim(CAST({field} AS VARCHAR)) = '' THEN 'Blank' ELSE CAST({field} AS VARCHAR) END"
    )


def intervals(field, bounds, labels):
    assert len(labels) == len(bounds) + 1 and bounds == sorted(set(bounds))
    cases = " ".join(
        f"WHEN {field} < {bound} THEN {quoted_value(label)}"
        for bound, label in zip(bounds, labels)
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
