# Beyond Fire Counts

*An impact-driven strategy for wildfire prevention and preparedness in Portugal.*

## Organisation and decision

TerraGuard Analytics is a fictional wildfire-intelligence company providing
data-driven prevention and preparedness solutions to municipalities, civil
protection organisations and land-management organisations. Mei Chen, CEO,
will define the strategic priorities of the company's **2027 wildfire
prevention and preparedness programme**.

A programme based mainly on incident frequency can overlook the ignition
locations, environmental conditions and recorded ignition sources associated
with the greatest burned area. TerraGuard's objective is to focus its
solutions on high-impact events by deciding where to prioritise reviews,
which conditions its intelligence should flag, and which recorded cause
groups warrant prevention investigation.

## Big Idea

> Portugal's decline in recorded wildfire frequency masks the concentration of burned area in rare, high-impact events; TerraGuard must prioritise persistent high-impact locations, adverse environmental conditions and targeted prevention initiatives rather than incident volume alone.

## Agreed questions and their exploratory basis

| Question | Observed exploratory basis | Interpretation and proposed decision |
| --- | --- | --- |
| **Q1. Has the reduction in recorded fire frequency been accompanied by a reduction in burned area?** | Phase 1 showed that annual record counts and reported hectares can move in different directions, that a small tail accounts for most area, and that comparative results depend on the baseline and on 2017. Phase 3 uses the agreed equal decades, 2006–2015 and 2016–2025. | Track counts and impact together when setting preparedness priorities. Keep exceptional-year sensitivity visible. [EDA §2 and §4](./_01_EDA_findings.md) |
| **Q2. Which geographical priorities persist beyond exceptional fire years?** | Phase 1 found a large difference between Porto's recent event rank and its area rank. Phase 2.1 showed that Guarda remains near the top after removing 2017, while Coimbra and Castelo Branco fall in the ranking. | Use all-district ranks and the sensitivity to distinguish recurring review priorities from areas whose ranking is sensitive to one season. [EDA §3, §9.1 and §10.4](./_01_EDA_findings.md) |
| **Q3. Which combinations of weather and terrain are associated with a higher proportion of large fires?** | Phase 1 found that the share reaching 100 ha rose across daily FWI bands. Phase 2.1 found contrasts within those bands for slope and alert humidity, including in the two recent five-year intervals. | Add historically associated alert-weather and terrain contexts to preparedness intelligence. These are grouped outcomes among recorded events. [EDA §5 and §10.2](./_01_EDA_findings.md) |
| **Q4. Which recorded ignition causes warrant particular prevention attention under adverse fire-weather conditions?** | Phase 2.1 found a high within-group large-fire share for pasture management at high FWI and a larger absolute burden for the arson-related source group. Classification coverage varies with size, place and weather. | Investigate tailored prevention opportunities for the two groups and keep classification coverage and absolute burden in view. [EDA §8, §10.1 and §10.3](./_01_EDA_findings.md) |

The order establishes why counts alone are insufficient, identifies persistent
places, identifies conditions associated with larger recorded events, and
focuses prevention review.

## Scope and measures

| Item | Agreed definition |
| --- | --- |
| Observed comparison | Mainland Portugal, 2006–2015 historical decade and 2016–2025 recent decade. Each has ten calendar years. |
| Impact | Reported burned hectares per event and their aggregate. Estimated area is a producer-supplied sensitivity measure. Summed event hectares can include overlapping footprints. |
| Large and very large events | A recorded fire reaching at least 100 ha or at least 1,000 ha, respectively. These are project analytical cutoffs. |
| Environmental and cause comparisons | June–September, 2016–2025. Daily Fire Weather Index (FWI) below 30 versus 30 or more is an analytical split. The humidity and slope analyses use separate stratifications. |
| Geography | District of ignition. The complete ranking covers all 18 mainland districts. The 2017 omission is a separate sensitivity scenario. |
| Recorded causes | Source cause-group labels. A substantive group is filled and differs from the explicit Indeterminadas group. The selected pasture-management and arson-related groups illustrate two distinct prevention considerations. |
| Exposure and attribution | Observations are recorded fires. The dataset lacks location-day exposure and a design that identifies causal effects. [Dataset assessment](./_00_data_assessment.md) |

Operational response, station accessibility and concurrent fire activity remain
supporting evidence. Their definition and coverage questions would draw
attention away from the agreed prevention decision. Detailed fire-type and
size distributions, concentration curves and broader historical or environmental
investigations remain in the EDA. The concentration in very large fires and the
forest-type share can support a headline if they help explain the four findings.
This scope keeps one explanatory figure per agreed question.

## Historical benchmark and fictional ambition

The observed baseline is **986 large fires out of 110,444 recorded events**
in 2016–2025, or **0.893%**. The numerator uses reported area of at least
100 ha and the denominator includes every recorded fire in that decade.
The historical data are the primary observed benchmark.

**Fictional 2027–2031 planning assumption.** TerraGuard aims to support a
pooled large-fire share of **0.70% or less**. The pooled share divides the
sum of all large fires by the sum of all recorded events across the five years.
The threshold implies a **21.6% relative reduction** from the unrounded
historical baseline. It is an ambition for a programme outcome that TerraGuard
can influence through its solutions. Forecasts, target attainability,
regulatory standards and future actual performance are outside the evidence.

## Reader and communication

Mei Chen values actual-versus-plan or historical comparisons, reliable headline
numbers and the surprises behind them. Use concise text, generally one short
paragraph per finding. Her charcoal **#2B2B2B** and green **#2E8B57** guide
the marks and emphasis. She favours slopegraphs and single headline numbers.
Chart choice follows the question, with pie and stacked column charts avoided.

The next decision gate can select the headline indicators and native Power BI
implementations using the observed evidence and the labelled planning assumption.
[Explanatory figures and handoff](./_04_explanatory_visualisations.md)
