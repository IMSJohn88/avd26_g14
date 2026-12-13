"""Select the analytical source columns and safely stage the period projection."""

from contextlib import contextmanager, nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from _01_common import quoted

ANALYSIS_SELECTION = [
    (
        "Identification",
        "Codigo Tipo",
        "SGIF event key and recorded forest/agricultural fire type.",
        "A record key is distinct from an operational incident. Keep the key local.",
    ),
    (
        "Time",
        "Ano Mes Dia Hora DHInicio",
        "Alert calendar and UTC alert timestamp for historical patterns and seasonality.",
        "Alert time is the recorded reference point. Actual ignition time is unavailable.",
    ),
    (
        "Fire size",
        "AreaTotal AreaTotalEstimada ClasseArea",
        "Reported total hectares, estimated hectares for sensitivity, and the source size class.",
        "Zeroes stay in the data. Verify size-class derivation before applying it to either area measure.",
    ),
    (
        "Fire size",
        "AreaPov AreaMato AreaAgric",
        "Reported hectares of forest stands, shrublands and agricultural land.",
        "Agricultural area has an older coverage gap. Component and total definitions need checking.",
    ),
    (
        "Geography",
        "Distrito Concelho QO",
        "Harmonised district and municipality, plus the 1 km operational grid of the origin.",
        "Origin precision changes after 2000. Grid, keys and timestamps can be linked to other records.",
    ),
    (
        "Fire causes",
        "CodCausa TipoCausa GrupoCausa",
        "Harmonised cause code and the cause type and group classifications.",
        "Coverage varies by period and classification level. Retain the all-event denominator.",
    ),
    (
        "Meteorology",
        "Temperatura HumidadeRelativa Precepitacao",
        "ERA5 alert-condition temperature, humidity and precipitation.",
        "Reanalysis estimates. Preserve humidity above 100% and the small negative precipitation values.",
    ),
    (
        "Meteorology",
        "VentoIntensidade VentoDirecao VentoIntensidade_vetor VentoDirecao_vetor",
        "Alert wind speed and direction, alongside resultant vector speed and direction.",
        "The scalar and resultant vector quantities have different definitions. Direction is circular.",
    ),
    (
        "Fire danger",
        "fwi dsr isi dc dmc ffmc bui",
        "Daily fire weather, severity, spread, moisture and buildup indices.",
        "Modelled indices for the point/date, with related components and distinct scales.",
    ),
    (
        "Fire danger",
        "hFWI hFFMC hISI RCM",
        "Hourly fire weather, fine-fuel moisture and spread indices, plus IPMA risk class.",
        "RCM has time coverage shifts and an unresolved −1 code. Keep daily and hourly measures distinct.",
    ),
    (
        "Environment",
        "AltitudeMedia DecliveMedio Rugosidade HorasExposicaoMedia Perigosidade",
        "Origin terrain, solar exposure and structural fire hazard.",
        "Hazard is structural. Its observed values include fractions and −1.",
    ),
    (
        "Environment",
        "ModFarsite AreaManchaModFarsite CosN5Variedade",
        "Origin fuel model, fuel patch area and COS land-use class variety.",
        "Coverage differs across periods. The dictionary describes class variety as a count, while values can be fractional.",
    ),
    (
        "Environment",
        "ndvi evi ndii7 gpp_8d gpp_acum_ms fapar lai",
        "Pre-fire MODIS greenness, moisture, productivity and canopy measures.",
        "Sensor coverage and composite timing vary. Accumulated GPP units are marked for verification.",
    ),
    (
        "Detection",
        "FonteAlerta",
        "Recorded alert source.",
        "Channel coverage changes over time. A channel describes the alert and provides limited evidence about detection.",
    ),
    (
        "Emergency response",
        "DH1Intervencao DHResolucao DHConclusao Tempo1Intervencao TempoResolucao TempoRescaldo",
        "First intervention, resolution and conclusion timestamps with recorded response intervals in minutes.",
        "Timestamp coverage varies. Investigate the 120-minute ceiling, zeroes and disagreements with timestamp gaps.",
    ),
    (
        "Emergency response",
        "Dist_CBS_m NIncSimulDistrito NIncSimulDistrito_Estimado NIncSimul5000 NIncSimul5000_Estimado",
        "Straight-line distance to nearest station and district/5 km simultaneous-fire counts using reported or estimated end times.",
        "Distance is a proximity proxy. Simultaneity describes retrospective context, with possible imputation in estimated variants.",
    ),
    (
        "Emergency response",
        "NIncSimul500090 NIncSimul500090_Estimado",
        "Simultaneous fires within 5 km during the first 90 minutes, under reported or estimated end times.",
        "A local workload proxy for fire activity. It gives no direct information on dispatch or crew availability.",
    ),
    (
        "Fire duration",
        "DuracaoHoras DuracaoHorasEstimado DHFim DHFimEstimado",
        "Reported and estimated duration in hours and reported and estimated extinction timestamps.",
        "Reported extinction refers to the last team's departure. Estimated values may reflect corrections or imputation.",
    ),
    (
        "Quality flags",
        "Observacoes",
        "Source notes on estimated area, estimated end times and recorded anomalies.",
        "Keep local for diagnostics. Full imputation rules and record-level quality tiers are in separate release files.",
    ),
    (
        "Reignitions",
        "Reacendimento Reacendimento_IncendioPai OriginouReacendimento Reacendimentos",
        "Recorded reignition flag, parent-code field, indicator of causing a reignition and associated count.",
        "Flag missingness, parent linkage and the caused-a-reignition indicator have different meanings. Verify encoding before counting new fires.",
    ),
]


def select_analysis_columns(columns, metadata):
    listed_columns = [
        field for _, names, _, _ in ANALYSIS_SELECTION for field in names.split()
    ]
    assert len(listed_columns) == len(set(listed_columns))
    assert set(listed_columns) <= set(columns) & set(metadata.index)
    analysis_columns = [field for field in columns if field in listed_columns]
    selection_table = pd.DataFrame(
        ANALYSIS_SELECTION,
        columns=[
            "Analytical dimension",
            "Original FOGOS columns",
            "Purpose",
            "Limitations",
        ],
    )
    return analysis_columns, selection_table


@contextmanager
def stage_analysis_parquet(con, analysis_path, analysis_columns, start_year, end_year):
    """Reuse an existing file or publish a new file only after validation succeeds."""
    selected = ",\n    ".join(quoted(field) for field in analysis_columns)
    con.sql(f"""
        SELECT {selected}
        FROM fires
        WHERE Ano BETWEEN {start_year} AND {end_year}
    """).create_view("analysis_projection", replace=True)

    reused = analysis_path.is_file()
    workspace = (
        nullcontext()
        if reused
        else TemporaryDirectory(dir=analysis_path.parent, prefix="tmp-")
    )
    with workspace as folder:
        staged = analysis_path if reused else Path(folder) / analysis_path.name
        if not reused:
            con.table("analysis_projection").write_parquet(
                str(staged), compression="zstd"
            )
        con.read_parquet(str(staged)).create_view("analysis_stage", replace=True)
        try:
            yield staged, reused
        finally:
            con.execute("DROP VIEW analysis_stage")
        if not reused:
            staged.replace(analysis_path)
