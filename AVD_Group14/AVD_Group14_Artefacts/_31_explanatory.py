"""Chapter 4 print figures. Run this file beside the supplied Data folder to display all charts."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

INK = "#2B2B2B"
GREEN = "#2E8B57"
GREY = "#687371"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "figure.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})


def panel(head, reason, title, height=4.5, left=.12, right=.95, bottom=.83):
    fig = plt.figure(figsize=(8, height))
    for y, line, size, weight in [(0.23, head, 16, "bold"), (.54, reason, 11, "normal"),
                                  (.94, title, 11, "bold")]:
        fig.text(.025, 1-y/height, line, fontsize=size, weight=weight, va="center")
    fig.text(.025, .14/height, "Almeida et al. (2026)  ·  PRFD v3  ·  ICNF / SGIF  ·  Mainland Portugal  ·  UTC alert years",
             fontsize=10, color=GREY)
    return fig.add_axes([left, bottom/height, right-left, 1-(1.28+bottom)/height])


def finish(ax):
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for artist in [*ax.texts, *fig.texts]:
        box = artist.get_window_extent(renderer)
        assert fig.bbox.contains(*box.min) and fig.bbox.contains(*box.max), artist.get_text()
    if __name__ == "__main__":
        global number
        number += 1
        # Save at the same density as the inline report figures.
        fig.savefig(output / f"Figure_4_{number:02d}.png", dpi=150, bbox_inches="tight", pad_inches=.1)
    else:
        plt.show()
    plt.close(fig)


def plan(changes, targets):
    ax = panel("Keep mean fire size on the investor agenda",
               "Counts and area cleared both targets. Mean size rose 16.03% against a flat limit.",
               "National change (%)   ·   2021–2025 relative to 2016–2020   |   Black ticks = fictional plan",
               left=.26, right=.96)
    ax.axvline(0, color=GREY, lw=1)
    for i, (v, t) in enumerate(zip(changes, targets)):
        color = GREEN if i == 2 else GREY
        ax.barh(i, v, height=.38, color=color)
        ax.plot(t, i, "|", ms=27, mew=3, color=INK)
        ax.text(t, i-.35, f"{t:g}%", ha="center", va="center")
        ax.text(v + (1 if v>0 else -1), i, f"{v:+.2f}%", va="center",
                ha="left" if v>0 else "right", weight="bold", color=color)
    ax.set(xticks=range(-50,31,10), yticks=range(3), yticklabels=["Recorded fires", "Reported area", "Mean fire size"],
           ylim=(2.45, -.6), xlim=(-58, 30), xlabel="Change from reference (%)")
    finish(ax)


def contributions(values, slope):
    a, b = values
    delta = b-a
    ax = panel("Prioritise fires above 100 reported hectares",
               "Large fires contributed 1.7958 of the 1.9773 ha increase per event (90.82%).",
               "Contribution to national mean size (ha per recorded fire)   ·   Both size groups",
               height=5.1, bottom=1.05)
    if slope:
        for i, label in enumerate(["≤100 ha", ">100 ha", "Overall mean"]):
            color = [GREY, GREEN, INK][i]
            ax.plot([0,1], values[:,i], "o-", color=color, lw=3 if i==1 else 1.5)
            ax.text(-.04, a[i], f"{label}   {a[i]:.4f}", ha="right", va="center", color=color)
            ax.text(1.04, b[i], f"{b[i]:.4f}   (+{delta[i]:.4f})", va="center", color=color)
        ax.set(xlim=(-.69,1.54), xticks=[0,1], xticklabels=fire_periods)
    else:
        levels = [0,a[2],a[2]+delta[0],0]
        heights = [a[2],delta[0],delta[1],b[2]]
        ax.bar(range(4), heights, bottom=levels, color=[INK,GREY,GREEN,INK], width=.63)
        for i, (base, h) in enumerate(zip(levels, heights)):
            ax.text(i, base+h+.3, format(h, "+.4f" if base else ".4f"), ha="center")
            if i<3:
                ax.plot([i+.315,i+.685], [base+h]*2, color=GREY, lw=1)
        ax.set(xlim=(-.5,3.5),xticks=range(4), xticklabels=["2016–2020\nMean","≤100 ha\nChange",">100 ha\nChange","2021–2025\nMean"])
    ax.set(yticks=range(0,17,4), ylim=(0,16), ylabel="ha per event")
    ax.figure.text(.025,.43/5.1,"Each group’s area ÷ all fires in its period. Changes use unrounded inputs.", fontsize=10)
    finish(ax)


fire_periods = ["2016–2020", "2021–2025"]


def causes(table, median):
    ax = panel("Review the deliberate classification with partners",
               "134 of 352 large fires (38.07%) had this classification. Median size reached 395.60 ha.",
               "Large fires by recorded cause   ·   2021–2025   ·   Median hectares on a log scale",
               height=5.6, left=.13, right=.96)
    ax.set_yscale("log")
    ticks = [150,300,600,1200,2400,4800,9600]
    ax.set(yticks=ticks, yticklabels=ticks, ylim=(125,12000), xlim=(-4,145), xticks=range(0,141,20),
           xlabel="Large fires (count)", ylabel="Median reported area (ha)")
    ax.axhline(median, color=GREY, ls="--", lw=1)
    ax.text(142, median*1.05, f"National median  {median:.2f}", ha="right")
    offsets = [( -6,9),(8,-9),(8,-5),(7,12),(6,-13),(5,38),(8,40),(6,50),(7,0)]
    for i, (name,n,m) in enumerate(table.itertuples(index=False,name=None)):
        color = GREEN if i==0 else INK
        ax.scatter(n,m,color=color,s=85 if i==0 else 28)
        ax.annotate(f"{name} ({n})", (n,m), xytext=offsets[i], textcoords="offset points",
                    ha="right" if i==0 else "left", va="center", color=color, fontsize=10,
                    arrowprops=dict(arrowstyle="-", lw=.65, color=color))
    finish(ax)


def geography(d):
    ax = panel("Review Vila Real, Viseu and Guarda together",
               "The three districts account for 120 of 352 large fires (34.09%).",
               "Large fires by district   ·   2021–2025                                     Median size (ha)",
               height=7, left=.25, right=.77)
    for i,(name,n,m) in enumerate(d.itertuples(index=False,name=None)):
        color = GREEN if name in ["Vila Real","Viseu","Guarda"] else GREY
        ax.barh(i,n,color=color,height=.64)
        ax.text(n+1,i,str(n),va="center",color=color)
        ax.text(1.28,i,f"{m:,.1f}",transform=ax.get_yaxis_transform(),ha="right",va="center",color=color)
    ax.set_xticks(range(0,71,10))
    ax.set(yticks=range(len(d)), yticklabels=d.iloc[:,0], ylim=(len(d)-.4,-.6),
           xlim=(0,70), xlabel="Large fires (count)")
    finish(ax)


def heat(data, weather=False):
    if weather:
        ax = panel("Test readiness when both indicators are elevated",
                   "Daily FWI ≥30 and hazard ≥2 cover 188 of 352 eligible large fires (53.41%).",
                   "Share of all eligible large fires (%)   ·   2021–2025   ·   Green border marks focus",
                   5, left=.19)
        rows = ["<10","10–<20","20–<30","30–<50","≥50"]
        cols = ["0–<1","1–<2","2–<3","3–<4","4–5"]
        ax.set(xlabel="Structural hazard",ylabel="Daily FWI")
        rect = (1.5,2.5,3,2)
    else:
        ax = panel("Test summer afternoon coverage",
                   "July–September, 13:00–18:59 local time, covers 176 of 352 large fires (50%).",
                   "Large fires by local alert month and hour   ·   2021–2025   ·   Counts per hour",
                   5.4, left=.1, right=.97)
        rows = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
        cols = range(24)
        ax.set_xlabel("Local alert hour (Europe/Lisbon)")
        rect = (12.5,5.5,6,3)
    palette = LinearSegmentedColormap.from_list("volume", ["#F3F4F3","#454D49"])
    ax.imshow(data, cmap=palette, aspect="auto", vmin=0)
    ax.set(yticks=range(len(rows)), yticklabels=rows, xticks=range(len(cols)), xticklabels=cols)
    for (i,j), v in np.ndenumerate(data):
        if weather or v:
            ax.text(j,i,f"{v:.2f}%" if weather else str(int(v)),ha="center",va="center",
                    color="white" if v>data.max()*.55 else INK,fontsize=11 if weather else 9.5)
    ax.add_patch(Rectangle(rect[:2],*rect[2:],fill=False,edgecolor=GREEN,lw=3,clip_on=False))
    finish(ax)


def weekdays(days):
    ax = panel("Test coverage across all seven days",
               "Monday led with 76 large fires. Even Thursday, the quietest day, recorded 32.",
               "Large fires by local alert weekday   ·   2021–2025",3.9)
    ax.bar(range(7), days, color=GREY)
    ax.set(xlim=(-.6,6.6),xticks=range(7),xticklabels="Mon Tue Wed Thu Fri Sat Sun".split(),
           yticks=range(0,91,15),ylim=(0,90),ylabel="Large fires")
    ax.bar_label(ax.containers[0], padding=3)
    finish(ax)


def rates(affected, eligible):
    ax = panel("Evaluate follow-up for large parents first",
               "The seven-day observed rate was 5.86 times as high after large fires.",
               "Parents with a linked reignition within 168 hours   ·   2021–2025 parent alerts",3.8,left=.23)
    for i,(a,n) in enumerate(zip(affected,eligible)):
        v = 100*a/n
        ax.barh(i,v,color=[GREEN,GREY][i],height=.48)
        ax.text(v+.3,i,f"{v:.2f}%   ({a:,}/{n:,})",va="center")
    ax.set(xticks=range(0,19,3), yticks=[0,1],yticklabels=["Large >100 ha","Smaller ≤100 ha"],ylim=(1.6,-.6),
           xlim=(0,18),xlabel="Share of eligible parents (%)")
    finish(ax)


def timing(hours, counts, units=False):
    ax = panel("Compare 48 and 72 hours before setting patrols",
               "Of 37 affected large parents, 24 had a first link by 48 h, 30 by 72 h and 37 by 168 h.",
               "First linked alert after reported end   ·   Affected large parents, 2021–2025",
               3.7 if units else 4.5, left=.05 if units else .12)
    if units:
        start = 0
        for n,color,label in zip(np.diff([0,*counts]),[GREEN,GREY,INK],
                                 ["≤48 h",">48–72 h",">72–168 h"]):
            ax.scatter(start+np.arange(n),np.zeros(n),s=92,color=color)
            ax.text(start+(n-1)/2,.32,f"{label}\n{n} parents",ha="center",color=color)
            start += n+1
        ax.set(xlim=(-1,start),ylim=(-.65,.85))
        ax.text(.5,.12,"One dot per affected parent   ·   Cumulative totals: 24 → 30 → 37",
                transform=ax.transAxes,ha="center")
        ax.axis("off")
    else:
        ax.step(np.r_[0,np.sort(hours),168],np.r_[np.arange(len(hours)+1),len(hours)],where="post",color=GREEN,lw=2)
        for h,n in zip([48,72,168],counts):
            ax.scatter(h,n,color=GREEN)
            ax.annotate(f"{n} ({100*n/37:.2f}%)" if h<168 else "37",(h,n),xytext=(-6,6),textcoords="offset points",ha="right")
        ax.set(yticks=range(0,41,10), xlim=(0,170),ylim=(0,42),xticks=[0,24,48,72,96,120,144,168],
               ylabel="Affected parents (cumulative)",xlabel="Hours since reported end")
    finish(ax)


def coverage(counts):
    ax = panel("Check what a three-way restriction would miss",
               "Only 36 of 352 large fires met all three criteria. The individual groups overlap.",
               "Share of large fires   ·   Mainland Portugal, 2021–2025", height=3.65, left=.21, bottom=.65)
    pct = 100 * np.asarray(counts) / 352
    bars = ax.barh(range(4), pct, color=[GREY]*3+[GREEN], height=.58)
    ax.set(yticks=range(4), yticklabels=["District","Local shift","Weather + hazard","All three"], xlim=(0,80),
           xticks=[0,20,40,60], xlabel="")
    ax.invert_yaxis()
    ax.bar_label(bars, labels=[f"{n} / 352   {v:.2f}%" for n,v in zip(counts,pct)], padding=5)
    finish(ax)


cause_names = {
    "Incendiarismo - Imputáveis": "Imputable deliberate fires",
    "Acidentais - Transportes e Comunicações": "Transport and communications",
    "Reacendimentos": "Reignitions",
    "Naturais": "Natural causes",
    "Queimadas para gestão de pasto para gado": "Pasture burning",
    "Uso do fogo - Fumar": "Smoking",
    "Indeterminadas": "Indeterminate",
}

def prepare(con, path):
    """Use the supplied ten-year extract and the approved parent eligibility flags."""
    con.read_parquet(str(path)).create_view("base_fires")
    labels = " ".join(f"WHEN cause_group = '{key}' THEN '{val}'" for key,val in cause_names.items())
    con.execute(f"""
        CREATE TEMP VIEW strategic_fires AS
        SELECT *, CASE WHEN cause_group IS NULL OR trim(cause_group) = '' THEN 'Missing classification'
                       {labels} ELSE 'Other populated causes' END AS cause_display
        FROM base_fires
    """)
    con.execute("CREATE TEMP VIEW cycle AS FROM strategic_fires WHERE alert_year BETWEEN 2021 AND 2025")
    con.execute("CREATE TEMP VIEW parent_seven_day_cohort AS SELECT is_large, alert_year, first_link_hours_7d AS first_h FROM cycle WHERE eligible_parent_7d")

def render_chapter():
    from pathlib import Path
    import duckdb

    project = Path(__file__).resolve().parents[1]
    con = duckdb.connect(config={'TimeZone':'UTC'})
    prepare(con, project / 'AVD_Group14_Data' / 'AVD_Group14_Data_Fires.parquet')

    def query(sql):
        return con.sql(sql).df()

    periods = query('''
        select strategic_period, count(*) as events, sum(reported_area_ha) as area,
               avg(reported_area_ha) as mean_size,
               sum(reported_area_ha) filter (where reported_area_ha <= 100) / count(*) as smaller,
               sum(reported_area_ha) filter (where reported_area_ha > 100) / count(*) as large
        from strategic_fires group by 1 order by 1
    ''')
    assert periods.events.tolist() == [69834, 40610]
    metrics = periods[['events','area','mean_size']].to_numpy()
    changes = 100 * (metrics[1] / metrics[0] - 1)
    targets = np.array([-30, -30, 0])
    np.testing.assert_array_equal(changes.round(2), [-41.85,-32.53,16.03])
    np.testing.assert_array_equal(targets, [-30,-30,0])
    plan(changes, targets)

    values = periods[['smaller','large','mean_size']].to_numpy()
    delta = values[1] - values[0]
    np.testing.assert_allclose(values[:,:2].sum(axis=1), values[:,2], atol=1e-10, rtol=0)
    assert abs(delta[:2].sum()-delta[2]) < 1e-10
    np.testing.assert_allclose(values, [[1.3802,10.9570,12.3373],[1.5617,12.7528,14.3145]], atol=.00005, rtol=0)
    assert round(100*delta[1]/delta[2],2) == 90.82
    contributions(values, slope=True)

    contributions(values, slope=False)

    def profile(dimension):
        return query(f'''
            select {dimension} as category, count(*) as fires, median(reported_area_ha) as hectares
            from cycle where reported_area_ha > 100 group by 1 order by 2 desc, 1
        ''')

    cause_table = profile('cause_display')
    national = con.sql("select median(reported_area_ha) from cycle where is_large").fetchall()[0][0]
    assert cause_table.fires.tolist() == [134,62,61,45,20,16,9,3,2]
    assert cause_table.fires.sum() == 352 and round(cause_table.hectares.iloc[0],2) == 395.60
    causes(cause_table, float(national))


    districts = profile('district')
    focus = districts.set_index('category').loc[['Vila Real','Viseu','Guarda']]
    assert districts.fires.sum() == 352 and focus.fires.tolist() == [62,31,27]
    np.testing.assert_allclose(focus.hectares.round(2), [276.78,744.03,638])
    geography(districts)

    local = query('''
        select month(alert_local) as m, hour(alert_local) as h, isodow(alert_local) as dow
        from cycle where reported_area_ha > 100
    ''')
    grid = np.zeros((12,24), dtype=int)
    np.add.at(grid, (local.m-1, local.h), 1)
    days = np.bincount(local.dow, minlength=8)[1:]
    assert grid.sum() == 352 and grid[6:9,13:19].sum() == 176
    assert days.tolist() == [76,48,52,32,40,55,49]
    heat(grid)


    cells = query('''
        select fwi_band_sort, hazard_band_sort, count(*) as eligible, countif(is_large) as large
        from cycle where daily_fwi >= 0 and structural_hazard between 0 and 5
        group by all order by 1,2
    ''')
    assert cells.eligible.sum() == 40473 and cells.large.sum() == 352
    matrix = cells.large.to_numpy().reshape(5,5)
    shares = matrix * 100 / matrix.sum()
    assert np.isclose(shares.sum(),100) and matrix[3:,2:].sum() == 188
    heat(shares, weather=True)
    screens = query('''
        SELECT district IN ('Vila Real','Viseu','Guarda') AS place,
               alert_month_local BETWEEN 7 AND 9 AND alert_hour_local BETWEEN 13 AND 18 AS shift_ok,
               daily_fwi >= 30 AND structural_hazard BETWEEN 2 AND 5 AS environment
        FROM cycle WHERE is_large
    ''')
    coverage_counts = screens.sum().tolist() + [int(screens.all(axis=1).sum())]
    assert coverage_counts == [120,176,188,36]
    coverage(coverage_counts)


    cohort = query('''
        select is_large, first_h from parent_seven_day_cohort where alert_year >= 2021
    ''')
    groups = [cohort.loc[cohort.is_large == flag,'first_h'] for flag in (True,False)]
    eligible = np.array([len(g) for g in groups])
    affected = np.array([g.count() for g in groups])
    assert eligible.tolist() == [330,37297] and affected.tolist() == [37,714]
    assert round((affected/eligible)[0]/(affected/eligible)[1],2) == 5.86
    rates(affected,eligible)

    hours = groups[0].dropna().to_numpy()
    checkpoints = [48,72,168]
    counts = np.array([[(g <= h).sum() for h in checkpoints] for g in groups])
    assert counts.tolist() == [[24,30,37],[525,591,714]]
    assert np.diff(np.r_[0,counts[0]]).tolist() == [24,6,7]
    timing(hours, counts[0])

    timing(hours, counts[0], units=True)
    con.close()


if __name__ == "__main__":
    from pathlib import Path
    import sys
    if len(sys.argv) != 2:
        raise SystemExit("Supply an output directory for the eleven chapter charts.")
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    number = 0
    render_chapter()
