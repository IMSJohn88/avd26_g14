"""Tables and charts used by the exploratory notebook."""

from textwrap import shorten

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import HTML, display
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter, MaxNLocator

from _21_univariate import MISSING

METRIC_LABELS = {
    "M01": "Recorded events (n)",
    "M02": "Recorded reignitions (n)",
    "M03": "Reported area (ha)",
    "M04": "Mean size (ha)",
    "M05": "Median size (ha)",
    "M06": "Large events (n)",
    "M07": "Large event share (%)",
    "M08": "Large area share (%)",
}
METRIC_IDS = list(METRIC_LABELS)


def formatted_metrics(table):
    result = table.copy()
    if "cause_code_n" in result:
        coverage_pct = 100 * result.pop("cause_code_n") / result["M01"]
        result["Cause-code coverage (%)"] = coverage_pct.map(
            lambda value: "—" if pd.isna(value) else f"{value:.2f}"
        )
    for metric in [metric for metric in METRIC_IDS if metric in result]:
        decimals = (
            0
            if metric in {"M01", "M02", "M06"}
            else 2 if metric in {"M03", "M07", "M08"} else 3
        )
        result[metric] = result[metric].map(
            lambda value: "—" if pd.isna(value) else f"{value:,.{decimals}f}"
        )
    return result.rename(
        columns={
            metric: f"{metric} · {label}" for metric, label in METRIC_LABELS.items()
        }
    )


def show_dimension_panel(
    table,
    panels,
    *,
    scope_label,
    green,
    kind="bar",
    limit=None,
    size_groups=False,
    plot_m02=True,
    category_colours=None,
):
    name = table.columns[0]
    shown = table
    if limit is not None and len(table) > limit:
        special = table[name].isin([MISSING, "Blank"])
        # Preserve missing or blank rows, and select remaining categories by the same count rule.
        shown = pd.concat(
            [table.loc[~special].head(limit - int(special.sum())), table.loc[special]]
        )
        display(
            HTML(
                f"<p>Showing {len(shown)} of {len(table)} groups by recorded-event count, with missing/blank groups kept visible where present.</p>"
            )
        )
        if len(table) <= 350:
            full = formatted_metrics(table[[name, *METRIC_IDS, "cause_code_n"]])
            display(
                HTML(
                    "<details><summary>Complete numerical matrix</summary>"
                    '<div style="max-height:28em;overflow:auto">'
                    + full.to_html(index=False, escape=True)
                    + "</div></details>"
                )
            )
    display(
        formatted_metrics(shown[[name, *METRIC_IDS, "cause_code_n"]]).set_index(name)
    )
    if size_groups:
        display(
            HTML(
                "<p>Groups are defined using fire size. M04–M08 partly reflect those definitions.</p>"
            )
        )

    horizontal = kind == "horizontal"
    rows, cols = (4, 2) if horizontal else (2, 4)
    fig, axes = plt.subplots(
        rows,
        cols,
        figsize=(12.2, 8.4) if horizontal else (14.2, 5.2),
        layout="constrained",
    )
    labels = [str(x) for x in shown[name]]
    positions = np.arange(len(shown))
    colours = np.array(
        [category_colours[label] if category_colours else green for label in labels]
    )
    plotted = 0
    for ax, metric in zip(axes.flat, METRIC_IDS):
        ax.set_title(f"{metric} · {METRIC_LABELS[metric]}", fontsize=9)
        values = shown[metric].astype(float).to_numpy()
        valid = np.isfinite(values)
        if not valid.any() or (metric == "M02" and not plot_m02):
            if metric == "M02" and not plot_m02:
                reason = "Defined by cause category\nSee the matrix"
            elif metric == "M02":
                reason = "Unavailable\nNo usable cause codes"
            else:
                reason = "Undefined for these groups"
            ax.text(
                0.5,
                0.5,
                reason,
                ha="center",
                va="center",
                transform=ax.transAxes,
                fontsize=9,
            )
            ax.set(xticks=[], yticks=[])
            continue
        plotted += 1
        if horizontal:
            bars = ax.barh(positions[valid], values[valid], color=green)
            np.testing.assert_array_equal(
                [bar.get_width() for bar in bars], values[valid]
            )
            ax.set_yticks(
                positions,
                [shorten(label, width=36, placeholder="…") for label in labels],
                fontsize=6.5,
            )
            ax.invert_yaxis()
            numeric_axis = ax.xaxis
        else:
            if kind == "line":
                (line,) = ax.plot(positions, values, color=green, linewidth=1.5)
                np.testing.assert_allclose(line.get_ydata(), values, equal_nan=True)
            else:
                bars = ax.bar(positions[valid], values[valid], color=colours[valid])
                np.testing.assert_array_equal(
                    [bar.get_height() for bar in bars], values[valid]
                )
            step = 2 if len(labels) > 16 else 1
            ax.set_xticks(
                positions[::step],
                labels[::step],
                rotation=50 if len(labels) > 5 else 0,
                ha="right" if len(labels) > 5 else "center",
                fontsize=7,
            )
            numeric_axis = ax.yaxis
        numeric_axis.set_major_locator(MaxNLocator(4))
        numeric_axis.set_major_formatter(
            FuncFormatter(
                lambda value, _: (
                    f"{value:,.1f}".rstrip("0").rstrip(".")
                    if abs(value) >= 1
                    else f"{value:.2g}"
                )
            )
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=7)
        if metric == "M02":
            for position in positions[~valid]:
                if horizontal:
                    ax.annotate(
                        "n/a",
                        (0, position),
                        xycoords=ax.get_yaxis_transform(),
                        xytext=(3, 0),
                        textcoords="offset points",
                        va="center",
                        fontsize=7,
                    )
                else:
                    ax.annotate(
                        "n/a",
                        (position, 0),
                        xycoords=ax.get_xaxis_transform(),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha="center",
                        fontsize=7,
                    )
        if metric in {"M02", "M07", "M08"}:
            ax.set_xlim(left=0) if horizontal else ax.set_ylim(bottom=0)
    fig.suptitle(f"{name} · {scope_label} · PRFD v3", fontsize=12)
    panels[name] = (len(axes.flat), plotted)
    plt.show()
    plt.close(fig)


def show_strategic_panel(
    table,
    panels,
    *,
    period_colours,
    scope_label,
    kind="bar",
    limit=None,
    size_groups=False,
    plot_m02=True,
):
    """Display aligned period matrices and one comparable eight-metric panel."""
    name = table.columns[0]
    categories = list(table[name].drop_duplicates())
    shown = categories
    if limit is not None and len(categories) > limit:
        special = [label for label in categories if label in {MISSING, "Blank"}]
        regular = [label for label in categories if label not in special]
        shown = regular[: limit - len(special)] + special
        display(
            HTML(
                f"<p>Showing {len(shown)} of {len(categories)} groups, ranked by combined "
                "recorded events, with missing and blank groups retained where present.</p>"
            )
        )

    columns = [name, "Period", *METRIC_IDS, "eligible", "cause_code_n"]
    visible = table.set_index(name).loc[shown].reset_index()
    if shown != categories:
        full = formatted_metrics(
            table[columns].rename(columns={"eligible": "Area-eligible events (n)"})
        )
        display(
            HTML(
                "<details><summary>Complete numerical matrix</summary>"
                '<div style="max-height:28em;overflow:auto">'
                + full.to_html(index=False, escape=True)
                + "</div></details>"
            )
        )
    display(
        formatted_metrics(
            visible[columns].rename(columns={"eligible": "Area-eligible events (n)"})
        ).set_index([name, "Period"])
    )
    if size_groups:
        display(
            HTML(
                "<p>Groups are defined using fire size. M04–M08 partly reflect those definitions.</p>"
            )
        )

    horizontal = kind == "horizontal"
    rows, cols = (4, 2) if horizontal else (2, 4)
    fig, axes = plt.subplots(
        rows,
        cols,
        figsize=(12.2, 10.5 if len(shown) > 14 else 8.4) if horizontal else (14.2, 5.2),
        layout="constrained",
    )
    positions = np.arange(len(shown))
    labels = [str(label) for label in shown]
    plotted = 0
    for ax, metric in zip(axes.flat, METRIC_IDS):
        ax.set_title(f"{metric} · {METRIC_LABELS[metric]}", fontsize=9)
        if metric == "M02" and not plot_m02:
            ax.text(
                0.5,
                0.5,
                "Defined by cause category\nSee the matrix",
                ha="center",
                va="center",
                transform=ax.transAxes,
                fontsize=9,
            )
            ax.set(xticks=[], yticks=[])
            continue

        plotted += 1
        for (period, colour), offset in zip(
            period_colours.items(), [-0.19, 0.19], strict=True
        ):
            column = (
                visible.loc[visible["Period"].eq(period)]
                .set_index(name)[metric]
                .reindex(shown)
            )
            values = column.to_numpy(dtype=float, na_value=np.nan)
            valid = np.isfinite(values)
            offset_positions = positions if kind == "line" else positions + offset
            if kind == "line":
                (line,) = ax.plot(
                    positions,
                    values,
                    color=colour,
                    linewidth=1.5,
                    marker=".",
                    markersize=3,
                )
                np.testing.assert_allclose(line.get_ydata(), values, equal_nan=True)
            elif horizontal:
                bars = ax.barh(
                    offset_positions[valid], values[valid], height=0.36, color=colour
                )
                np.testing.assert_array_equal(
                    [bar.get_width() for bar in bars], values[valid]
                )
            else:
                bars = ax.bar(
                    offset_positions[valid], values[valid], width=0.36, color=colour
                )
                np.testing.assert_array_equal(
                    [bar.get_height() for bar in bars], values[valid]
                )
            if metric == "M02":
                for position in offset_positions[~valid]:
                    if horizontal:
                        ax.annotate(
                            "n/a",
                            (0, position),
                            xycoords=ax.get_yaxis_transform(),
                            xytext=(3, 0),
                            textcoords="offset points",
                            va="center",
                            fontsize=6,
                            color=colour,
                        )
                    else:
                        ax.annotate(
                            "n/a",
                            (position, 0),
                            xycoords=ax.get_xaxis_transform(),
                            xytext=(0, 3),
                            textcoords="offset points",
                            ha="center",
                            fontsize=6,
                            color=colour,
                        )

        if horizontal:
            ax.set_yticks(
                positions,
                [shorten(label, width=36, placeholder="…") for label in labels],
                fontsize=6.5,
            )
            ax.invert_yaxis()
            ax.set_xlim(left=0)
            numeric_axis = ax.xaxis
        else:
            step = 2 if len(labels) > 16 else 1
            ax.set_xticks(
                positions[::step],
                labels[::step],
                rotation=50 if len(labels) > 5 else 0,
                ha="right" if len(labels) > 5 else "center",
                fontsize=7,
            )
            ax.set_ylim(bottom=0)
            numeric_axis = ax.yaxis
        numeric_axis.set_major_locator(MaxNLocator(4))
        numeric_axis.set_major_formatter(
            FuncFormatter(
                lambda value, _: (
                    f"{value:,.1f}".rstrip("0").rstrip(".")
                    if abs(value) >= 1
                    else f"{value:.2g}"
                )
            )
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=7)

    fig.suptitle(f"{name} · {scope_label} · PRFD v3", fontsize=12)
    fig.legend(
        handles=[
            Patch(facecolor=colour, label=period)
            for period, colour in period_colours.items()
        ],
        loc="outside lower center",
        ncols=2,
        frameon=False,
        fontsize=8,
    )
    panels[name] = (len(axes.flat), plotted)
    plt.show()
    plt.close(fig)


def plot_fire_size_distribution(
    samples, largest_by_period, large_cutoff, period_colours, scope_label
):
    positive = {period: sample[sample > 0] for period, sample in samples.items()}
    bins = np.geomspace(
        min(a.min() for a in positive.values()),
        max(a.max() for a in positive.values()) * 1.001,
        52,
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), layout="constrained")
    for period, colour in period_colours.items():
        counts, edges, _ = axes[0].hist(
            positive[period],
            bins=bins,
            histtype="step",
            color=colour,
            linewidth=1.5,
            label=period,
        )
        np.testing.assert_array_equal(
            counts, np.histogram(positive[period], bins=edges)[0]
        )
        largest_first = largest_by_period[period]
        cumulative = 100 * np.cumsum(largest_first) / samples[period].sum()
        (line,) = axes[1].plot(
            100 * np.arange(1, len(largest_first) + 1) / len(largest_first),
            cumulative,
            color=colour,
            label=period,
        )
        np.testing.assert_array_equal(line.get_ydata(), cumulative)
    axes[0].set(
        xscale="log",
        yscale="log",
        title="Positive reported fire sizes",
        xlabel="Reported size (ha, log scale)",
        ylabel="Events (log scale)",
    )
    axes[0].axvline(large_cutoff, color="#777777", linestyle="--", linewidth=1)
    axes[0].legend(frameon=False, fontsize=8)
    axes[1].set(
        xlim=(0, 10),
        ylim=(0, 100),
        title="Area concentrated in the largest events",
        xlabel="Largest events included (%)",
        ylabel="Cumulative reported area (%)",
    )
    fig.suptitle(f"{scope_label} · PRFD v3")
    plt.show()
    plt.close(fig)


def show_table(title, table):
    display(
        HTML(
            f"<details><summary>{title} ({len(table):,} rows)</summary>"
            '<div style="max-height:23em;overflow:auto">'
            + table.round(3).to_html(index=False, escape=True, na_rep="—")
            + "</div></details>"
        )
    )


def period_bars(ax, table, group, metric, order, period_colours):
    values = table.pivot(index=group, columns="Period", values=metric).reindex(
        index=order, columns=list(period_colours)
    )
    positions = np.arange(len(order))
    for (period_label, colour), offset in zip(period_colours.items(), [-0.19, 0.19]):
        data = values[period_label].to_numpy(dtype=float, na_value=np.nan)
        valid = np.isfinite(data)
        bars = ax.bar(
            positions[valid] + offset,
            data[valid],
            width=0.37,
            label=period_label,
            color=colour,
        )
        np.testing.assert_array_equal([bar.get_height() for bar in bars], data[valid])
    ax.set_xticks(
        positions,
        order,
        rotation=28 if len(order) > 4 else 0,
        ha="right" if len(order) > 4 else "center",
        fontsize=8,
    )
    ax.set_ylabel(metric)


def heatmap(ax, values, vmax, counts=None, vmin=0):
    data = values.to_numpy(dtype=float, na_value=np.nan)
    image = ax.imshow(data, vmin=vmin, vmax=vmax, cmap="Greens", aspect="auto")
    np.testing.assert_allclose(image.get_array().filled(np.nan), data, equal_nan=True)
    ax.set_xticks(
        range(len(values.columns)), values.columns, rotation=25, ha="right", fontsize=8
    )
    ax.set_yticks(range(len(values.index)), values.index, fontsize=8)
    if counts is not None:
        for i, j in np.ndindex(data.shape):
            n = counts.iloc[i, j]
            label = (
                f"{data[i,j]:.1f}%\nn={n:,.0f}"
                if np.isfinite(data[i, j])
                else f"n={n:,.0f}" if pd.notna(n) else "—"
            )
            ax.text(
                j,
                i,
                label,
                ha="center",
                va="center",
                fontsize=7,
                color="white" if data[i, j] > 0.62 * vmax else "#2B2B2B",
            )
    return image


def show_cross_figure(cross_figures, fig, title):
    assert title not in cross_figures
    cross_figures[title] = sum(ax.get_label() != "<colorbar>" for ax in fig.axes)
    fig.suptitle(f"{title} · PRFD v3")
    plt.show()
    plt.close(fig)


def plot_rate_heatmaps(
    cross_figures,
    table,
    row,
    column,
    row_order,
    col_order,
    title,
    *,
    period_colours,
    sparse_n,
):
    rates, counts = [], []
    for period_label in period_colours:
        rows = table[table["Period"].eq(period_label)]
        rate = rows.pivot(index=row, columns=column, values="Large %").reindex(
            index=row_order, columns=col_order
        )
        count = rows.pivot(index=row, columns=column, values="Area n").reindex(
            index=row_order, columns=col_order
        )
        rates.append(rate.where(count.ge(sparse_n)))
        counts.append(count)
    ceiling = max(float(rate.max().max()) for rate in rates if rate.notna().any().any())
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(11, max(3.2, 0.49 * len(row_order) + 1.4)),
        sharey=True,
        layout="constrained",
    )
    for ax, period_label, data, count in zip(axes, period_colours, rates, counts):
        image = heatmap(ax, data, ceiling, counts=count)
        ax.set(title=period_label, xlabel=column)
    axes[0].set_ylabel(row)
    fig.colorbar(image, ax=axes, label="Large events (%)")
    show_cross_figure(cross_figures, fig, title)


def cumulative_line(ax, gaps, label, colour, cutoff_h, display_hours, linestyle="-"):
    elapsed = np.sort(gaps)
    cumulative = 100 * np.arange(1, len(elapsed) + 1) / len(elapsed)
    (line,) = ax.step(
        np.r_[0, elapsed],
        np.r_[0, cumulative],
        where="post",
        label=f"{label} (n={len(elapsed):,})",
        color=colour,
        linestyle=linestyle,
    )
    np.testing.assert_array_equal(line.get_ydata()[1:], cumulative)
    assert cumulative[-1] == 100
    ax.axvline(cutoff_h, linestyle=":", color="#777777", linewidth=0.8)
    ax.set(
        xlim=(0, display_hours),
        ylim=(0, 100),
        xticks=range(0, display_hours + 1, 24),
        xlabel="Hours from reported parent end to linked alert",
        ylabel="% of timed links",
    )


def plot_annual_large_fires(cross_figures, large_years, green, charcoal, focal_year):
    fig, axes = plt.subplots(2, 1, figsize=(9, 5), sharex=True, layout="constrained")
    for ax, metric in zip(axes, ["Events", "Mean ha"]):
        (line,) = ax.plot(large_years["Year"], large_years[metric], color=green)
        np.testing.assert_array_equal(line.get_ydata(), large_years[metric])
        ax.axvline(focal_year, color=charcoal, linewidth=1, linestyle="--")
        ax.set(
            ylabel="Large events" if metric == "Events" else "Mean size (ha)",
            ylim=(0, None),
        )
    axes[1].plot(
        large_years["Year"], large_years["Median ha"], color=charcoal, label="Median"
    )
    axes[1].lines[0].set_label("Mean")
    axes[1].legend(frameon=False)
    axes[1].set_xlabel("UTC alert year")
    show_cross_figure(
        cross_figures, fig, "Annual frequency and size of events above 100 ha"
    )


def plot_reference_sensitivity(cross_figures, benchmark_areas, green, charcoal):
    fig, ax = plt.subplots(figsize=(7, 3), layout="constrained")
    bars = ax.bar(
        ["2016–2020", "Reference without 2017", "2021–2025"],
        benchmark_areas,
        color=[charcoal, "#777777", green],
    )
    np.testing.assert_array_equal([bar.get_height() for bar in bars], benchmark_areas)
    ax.bar_label(bars, labels=[f"{v:,.0f}" for v in benchmark_areas], padding=3)
    ax.set(ylabel="Reported ha per year", ylim=(0, max(benchmark_areas) * 1.15))
    show_cross_figure(
        cross_figures, fig, "Annual-average reported area and the 2017 sensitivity"
    )


def plot_district_change(cross_figures, district_change, focus, green, charcoal):
    fig, ax = plt.subplots(figsize=(7.8, 4), layout="constrained")
    is_focus = district_change.index.isin(focus)
    x, y = district_change["Events change %"], district_change["Area ha change %"]
    points = ax.scatter(x, y, c=np.where(is_focus, green, charcoal))
    np.testing.assert_allclose(points.get_offsets(), np.column_stack([x, y]))
    for name in focus:
        ax.annotate(
            name,
            (x[name], y[name]),
            xytext=(4, 3),
            textcoords="offset points",
            fontsize=8,
        )
    ax.axhline(0, color="#777777", linewidth=0.8)
    ax.axvline(0, color="#777777", linewidth=0.8)
    ax.set(xlabel="Change in recorded events (%)", ylabel="Change in reported area (%)")
    show_cross_figure(
        cross_figures, fig, "District changes from 2016–2020 to 2021–2025"
    )


def plot_district_seasons(
    cross_figures, district_season, districts, seasons, period_colours
):
    fig, axes = plt.subplots(1, 2, figsize=(9, 5.3), sharey=True, layout="constrained")
    for ax, period_label in zip(axes, period_colours):
        values = (
            district_season[district_season["Period"].eq(period_label)]
            .pivot(index="District", columns="Season", values="District period area %")
            .reindex(index=districts, columns=seasons)
        )
        image = heatmap(ax, values, 100)
        ax.set_title(period_label)
    fig.colorbar(image, ax=axes, label="% of district's reported area in period")
    show_cross_figure(cross_figures, fig, "Seasonal distribution of district area")


def plot_district_years(
    cross_figures, district_year, focus, reference_years, cycle_years, green
):
    fig, axes = plt.subplots(
        2, 3, figsize=(11, 5.3), sharex=True, sharey=True, layout="constrained"
    )
    for ax, name in zip(axes.flat, focus):
        rows = district_year[
            district_year["District"].eq(name)
            & district_year["Year"].ge(reference_years[0])
        ]
        (line,) = ax.plot(rows["Year"], rows["Area ha"], marker=".", color=green)
        np.testing.assert_array_equal(line.get_ydata(), rows["Area ha"])
        ax.axvline(
            reference_years[1] + 0.5, color="#777777", linewidth=0.8, linestyle="--"
        )
        ax.set(title=name, ylim=(0, None), xticks=[*reference_years, cycle_years[1]])
    fig.supylabel("Reported ha")
    fig.supxlabel("UTC alert year")
    show_cross_figure(
        cross_figures,
        fig,
        "Annual area in districts with fewer events and more reported area",
    )


def plot_large_fires_by_season_hour(
    cross_figures, hour_large, period_colours, charcoal
):
    ceiling = hour_large.to_numpy().max()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True, layout="constrained")
    for ax, period in zip(axes, period_colours, strict=True):
        table = hour_large[period]
        image = heatmap(ax, table, ceiling)
        for i, j in np.ndindex(table.shape):
            n = table.iloc[i, j]
            ax.text(
                j,
                i,
                f"{n:,}",
                ha="center",
                va="center",
                color="white" if n > 0.62 * ceiling else charcoal,
                fontsize=8,
            )
        ax.set(title=period, xlabel="UTC alert-hour band")
    fig.colorbar(image, ax=axes, label="Events >100 ha (n)")
    show_cross_figure(
        cross_figures, fig, "Large-event frequency by season and alert hour, 2016–2025"
    )


def plot_cause_shares(
    cross_figures, cause_period, cause_display, short_causes, period_colours
):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8), layout="constrained")
    for ax, metric in zip(axes, ["Events % of period", "Area ha % of period"]):
        period_bars(ax, cause_period, "Cause", metric, cause_display, period_colours)
        ax.set_xticks(
            range(len(short_causes)), short_causes, rotation=28, ha="right", fontsize=8
        )
    axes[0].set_ylabel("% of all period events")
    axes[1].set_ylabel("% of all period area")
    axes[0].legend(frameon=False)
    show_cross_figure(
        cross_figures,
        fig,
        "Frequency and area shares for selected recorded cause groups",
    )


def plot_focal_cause_seasons(
    cross_figures, cause_season, cause_focus, seasons, period_colours
):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.1), sharey=True, layout="constrained")
    for ax, name, title in zip(
        axes, cause_focus, ["Deliberate (imputáveis)", "Transport and communications"]
    ):
        period_bars(
            ax,
            cause_season[cause_season["Cause"].eq(name)],
            "Season",
            "Area ha",
            seasons,
            period_colours,
        )
        ax.set_title(title)
    axes[0].legend(frameon=False)
    show_cross_figure(
        cross_figures, fig, "Seasonal reported area for two focal cause groups"
    )


def plot_fwi_shares(cross_figures, fwi_period, fwi_labels, period_colours):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.1), layout="constrained")
    for ax, metric in zip(axes, ["Events % of period", "Area ha % of period"]):
        period_bars(
            ax, fwi_period, "FWI", metric, fwi_labels + [MISSING], period_colours
        )
        ax.set_xlabel("Daily FWI")
    axes[0].legend(frameon=False)
    show_cross_figure(
        cross_figures,
        fig,
        "Recorded-event and reported-area shares by daily FWI, 2016–2025",
    )


def plot_hazard_at_fwi(
    cross_figures, hazard_weather, hazard_labels, focal_fwi_label, period_colours
):
    hazard_focus = hazard_weather[hazard_weather["FWI"].eq(focal_fwi_label)]
    fig, ax = plt.subplots(figsize=(7, 3.2), layout="constrained")
    period_bars(
        ax, hazard_focus, "Hazard", "Large %", hazard_labels[1:], period_colours
    )
    ax.set(xlabel="Structural hazard band", ylabel="Large events (%)")
    ax.legend(frameon=False)
    show_cross_figure(
        cross_figures,
        fig,
        "Structural fire hazard and large-event shares at FWI 30–<50",
    )


def plot_alert_channels(cross_figures, alert_period, alert_focus, period_colours):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.4), layout="constrained")
    for ax, metric in zip(axes, ["All events %", "Large %"]):
        period_bars(ax, alert_period, "Channel", metric, alert_focus, period_colours)
    axes[0].set_ylabel("% of all period events")
    axes[1].set_ylabel("% of area-eligible events within channel")
    axes[0].legend(frameon=False)
    show_cross_figure(
        cross_figures, fig, "Alert-channel mix and associated large-event shares"
    )


def plot_reignition_districts(cross_figures, reign_geo, district_order, period_colours):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), layout="constrained")
    for ax, metric in zip(axes, ["Code 711", "Code 711 % of all"]):
        period_bars(ax, reign_geo, "District", metric, district_order, period_colours)
    axes[0].legend(frameon=False)
    show_cross_figure(
        cross_figures, fig, "District counts and all-event shares for code 711"
    )


def plot_reignition_seasons(
    cross_figures, reign_season, district_order, seasons, period_colours
):
    season_panels = [
        reign_season[reign_season["Period"].eq(label)]
        .pivot(index="District", columns="Season", values="Code 711")
        .reindex(index=district_order, columns=seasons)
        for label in period_colours
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9, 5.2), sharey=True, layout="constrained")
    season_max = max(table.max().max() for table in season_panels)
    for ax, label, table in zip(axes, period_colours, season_panels):
        image = heatmap(ax, table, season_max)
        ax.set_title(label)
    fig.colorbar(image, ax=axes, label="Recorded reignitions (n)")
    show_cross_figure(
        cross_figures, fig, "Recorded reignitions by district and UTC alert season"
    )


def plot_reignition_conditions(
    cross_figures, reign_conditions, cycle, fwi_labels, ndvi_labels, green, charcoal
):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.2), layout="constrained")
    for ax, field, order in [
        (axes[0], "FWI", fwi_labels),
        (axes[1], "NDVI", ndvi_labels),
    ]:
        rows = reign_conditions[reign_conditions["Period"].eq(cycle)]
        counts = rows.groupby(["Cohort", field])["Events"].sum().unstack()
        known = counts.drop(columns=MISSING, errors="ignore")
        shares = known.div(known.sum(axis=1), axis=0).mul(100)
        for cohort, colour in [
            ("Code 711", green),
            ("Other recorded events", charcoal),
        ]:
            values = shares.loc[cohort].reindex(order)
            (line,) = ax.plot(
                order,
                values,
                marker="o",
                color=colour,
                label=f"{cohort} (valid n={known.loc[cohort].sum():,})",
            )
            np.testing.assert_array_equal(line.get_ydata(), values)
        ax.set(xlabel=field, ylabel="% within cohort with valid value", ylim=(0, None))
        ax.tick_params(axis="x", labelsize=8, rotation=20)
        ax.legend(frameon=False, fontsize=8)
    show_cross_figure(
        cross_figures,
        fig,
        "First-cycle environment distributions by recorded classification",
    )


def plot_reignition_years(cross_figures, reign_year, green, charcoal):
    fig, ax = plt.subplots(figsize=(8, 3), layout="constrained")
    covered_years = reign_year["Code 711"].notna()
    ax.plot(
        reign_year.loc[covered_years, "Year"],
        reign_year.loc[covered_years, "Code 711"],
        color=green,
    )
    second = ax.twinx()
    second.set_label("coverage scale")
    second.plot(
        reign_year["Year"],
        reign_year["Cause coverage %"],
        color=charcoal,
        linestyle="--",
    )
    ax.set(
        xlabel="UTC alert year", ylabel="Recorded reignitions (solid)", ylim=(0, None)
    )
    second.set(ylabel="Usable cause code % (dashed)", ylim=(0, 100))
    show_cross_figure(
        cross_figures,
        fig,
        "Annual recorded reignitions and cause-code coverage, 2000–2025",
    )


def plot_post_end_gaps(
    cross_figures,
    post_end_gaps,
    pair_timing,
    timing_counts,
    period_colours,
    cycle,
    green,
    cutoff_h,
    display_hours,
):
    fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained")
    for label, colour in period_colours.items():
        gaps = post_end_gaps.loc[
            post_end_gaps["period"].eq(label), "reported_end_gap_h"
        ]
        assert gaps.le(cutoff_h).sum() == pair_timing.at[label, "within_48h"]
        cumulative_line(ax, gaps, label, colour, cutoff_h, display_hours)
    cycle_gaps = post_end_gaps[post_end_gaps["period"].eq(cycle)]
    first_gaps = cycle_gaps.groupby("parent_code")["reported_end_gap_h"].min()
    assert len(first_gaps) == timing_counts.at[cycle, "Timed parents"]
    assert (
        first_gaps.le(cutoff_h).sum() == timing_counts.at[cycle, "Parents within 48 h"]
    )
    cumulative_line(
        ax,
        first_gaps,
        f"{cycle}, first observed per parent",
        green,
        cutoff_h,
        display_hours,
        "--",
    )
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    show_cross_figure(
        cross_figures, fig, "Recorded post-end alert gaps among linked code-711 events"
    )


def plot_parent_timing_bands(
    cross_figures, parent_tables, source_size_labels, seasons, period_colours
):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), layout="constrained")
    for ax, dimension, order in zip(
        axes,
        ["Parent size (ha)", "Parent UTC alert season"],
        [source_size_labels, seasons],
    ):
        table = parent_tables[dimension]
        chart_rows = table[~table["Small group"]]
        shown = [label for label in order if label in chart_rows[dimension].values]
        period_bars(ax, chart_rows, dimension, "Within 48 h %", shown, period_colours)
        ax.set(
            ylabel="Valid linked alerts within 48 h (%)",
            xlabel=dimension,
            ylim=(0, 100),
        )
    axes[0].legend(frameon=False)
    show_cross_figure(
        cross_figures,
        fig,
        "Post-end timing across parent size classes and seasons (n ≥100 per bar)",
    )
