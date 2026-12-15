"""Dimension grouping, ordered metric matrices and systematic data checks."""

import numpy as np
import pandas as pd

from _01_common import quoted_value
from _02_metrics import REIGNITION_PREDICATE, grouped_metrics, reconcile_metrics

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


def duration_band(field, bounds, labels):
    return (
        f"CASE WHEN {field} = 0 THEN 'Zero' ELSE "
        + intervals(field, bounds, labels[:1] + labels[2:])
        + " END"
    )


def explore_dimension(
    con,
    matrices,
    name,
    expression,
    *,
    overall,
    large_cutoff,
    order=None,
    kind="bar",
    where="TRUE",
):
    table = grouped_metrics(con, {name: expression}, where, large_cutoff=large_cutoff)
    if order is not None:
        table = table.sort_values(
            name,
            key=lambda group: group.map(
                {value: i for i, value in enumerate(order)}
            ).fillna(len(order)),
            kind="stable",
        )
    elif kind == "line":
        table = table.sort_values(name)
    else:
        table = table.sort_values(["M01", name], ascending=[False, True])
    total = (
        overall
        if where == "TRUE"
        else grouped_metrics(con, where=where, large_cutoff=large_cutoff).iloc[0]
    )
    reconcile_metrics(table, total)
    assert name not in matrices
    matrices[name] = table.reset_index(drop=True)
    return table


def explore_strategic_dimension(
    con, matrices, name, expression, *, where, totals, large_cutoff, order=None
):
    """Aggregate and reconcile each period, then align both to the same categories."""
    table = grouped_metrics(
        con, {name: expression, "Period": "period"}, where, large_cutoff=large_cutoff
    )
    periods = totals.index
    assert set(table["Period"]) == set(periods)
    for period in periods:
        reconcile_metrics(table.loc[table["Period"].eq(period)], totals.loc[period])

    frequency = table.groupby(name, sort=False)["M01"].sum().rename("M01").reset_index()
    if order is None:
        categories = frequency.sort_values(["M01", name], ascending=[False, True])[
            name
        ].tolist()
    else:
        observed = set(frequency[name])
        categories = [group for group in order if group in observed] + sorted(
            observed.difference(order)
        )

    # One row per common category and period. An absent category has zero events and
    # zero eligible records. Area statistics, rates and M02 remain undefined.
    grid = pd.MultiIndex.from_product([categories, periods], names=[name, "Period"])
    table = table.set_index([name, "Period"]).reindex(grid)
    for count in ["M01", "cause_code_n", "eligible"]:
        table[count] = table[count].fillna(0).astype("int64")
    table["large_ha"] = table["large_ha"].fillna(0)
    assert table["M02"].isna().equals(table["cause_code_n"].eq(0))
    assert name not in matrices
    matrices[name] = table.reset_index()
    return matrices[name]


REIGNITION_CLASSES = [
    "Recorded reignition (711)",
    "Other usable cause code",
    "Unusable cause code",
]
REIGNITION_CLASS = f"""CASE WHEN {REIGNITION_PREDICATE} THEN '{REIGNITION_CLASSES[0]}'
    WHEN usable_cause_code IS NOT NULL THEN '{REIGNITION_CLASSES[1]}' ELSE '{REIGNITION_CLASSES[2]}' END"""


def strategic_area_samples(con, where, totals):
    samples = {}
    for period, row in totals.iterrows():
        sample = con.sql(f"""
            SELECT reported_ha FROM events
            WHERE ({where}) AND period = {quoted_value(period)} AND reported_ha IS NOT NULL
        """).fetchnumpy()["reported_ha"]
        assert len(sample) == row["eligible"]
        np.testing.assert_allclose(
            [sample.sum(), sample.mean(), np.median(sample)],
            row[["M03", "M04", "M05"]].to_numpy(dtype=float),
            rtol=1e-12,
        )
        samples[period] = sample
    return samples


def validate_grain(con):
    grain = con.sql("""
        SELECT count(*) AS records, count(Codigo) AS populated_keys,
               count(DISTINCT Codigo) AS distinct_keys, min(Ano) AS first_year,
               max(Ano) AS last_year, count(DISTINCT Ano) AS years,
               count(*) FILTER (WHERE Ano BETWEEN 2016 AND 2020) AS reference_records,
               count(*) FILTER (WHERE Ano BETWEEN 2021 AND 2025) AS cycle_records,
               count(*) FILTER (WHERE DHInicio IS NULL OR Ano IS NULL OR Mes IS NULL OR Dia IS NULL OR Hora IS NULL
                                 OR Ano <> year(DHInicio) OR Mes <> month(DHInicio)
                                 OR Dia <> day(DHInicio) OR Hora <> hour(DHInicio)) AS invalid_utc_components
        FROM source
    """).df()
    assert len(con.table("source").columns) == 75
    assert tuple(grain.iloc[0]) == (
        528809,
        528809,
        528809,
        2000,
        2025,
        26,
        69834,
        40610,
        0,
    )
    assert (
        str(con.table("source").types[con.table("source").columns.index("DHInicio")])
        == "TIMESTAMP WITH TIME ZONE"
    )
    return grain


def validate_overall_metrics(con, overall):
    area_sample = con.sql(
        "SELECT reported_ha FROM events WHERE reported_ha IS NOT NULL"
    ).fetchnumpy()["reported_ha"]
    np.testing.assert_allclose(
        [area_sample.mean(), np.median(area_sample)],
        overall.loc[0, ["M04", "M05"]].astype(float),
    )
    assert overall.at[0, "eligible"] == 528809
    assert np.count_nonzero(area_sample == 0) == 16041
    direct_m02, direct_covered = con.sql("""
        SELECT count(DISTINCT Codigo) FILTER (WHERE CodCausa = '711'),
               count(NULLIF(NULLIF(trim(CodCausa), ''), '0'))
        FROM source
    """).fetchall()[0]
    assert (direct_m02, direct_covered) == (33034, 252595)
    assert (overall.at[0, "M02"], overall.at[0, "cause_code_n"]) == (
        direct_m02,
        direct_covered,
    )


def alert_year_coverage(con):
    year_coverage = con.sql("""
        SELECT Ano AS alert_year, min(DHInicio)::DATE AS first_alert, max(DHInicio)::DATE AS last_alert,
               count(DISTINCT month(DHInicio)) AS months, count(DISTINCT DHInicio::DATE) AS days_with_alerts,
               count(FonteAlerta) AS alert_sources, count(GrupoCausa) AS cause_groups,
               count(DH1Intervencao) AS intervention_timestamps,
               count(*) AS records
        FROM events GROUP BY Ano ORDER BY Ano
    """).df()
    assert year_coverage["months"].eq(12).all()
    return year_coverage


def cause_group_coverage(con):
    return con.sql("""
        SELECT period, count(*) AS records, count(nullif(trim(GrupoCausa), '')) AS populated_groups,
               count(*) FILTER (WHERE GrupoCausa IS NULL) AS null_group,
               count(*) FILTER (WHERE trim(GrupoCausa) = '') AS blank_group,
               count(*) FILTER (WHERE GrupoCausa = 'Indeterminadas') AS indeterminate_group,
               round(100.0 * count(nullif(trim(GrupoCausa), '')) / count(*), 2) AS group_coverage_pct
        FROM events GROUP BY period ORDER BY period
    """).df()


def fire_size_distribution(area_sample):
    largest_first = np.sort(area_sample)[::-1]
    percentile_values = np.quantile(area_sample, [0.5, 0.9, 0.95, 0.99, 1])
    percentiles = pd.Series(
        percentile_values,
        index=["Median", "90th pct", "95th pct", "99th pct", "Largest"],
    ).to_frame("Reported ha")
    top_one_percent = int(np.ceil(len(area_sample) * 0.01))
    top_share = largest_first[:top_one_percent].sum() / area_sample.sum()
    return percentiles, largest_first, top_one_percent, top_share
