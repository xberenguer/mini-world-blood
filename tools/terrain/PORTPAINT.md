# Container paint in San Pedro Bay

## What the camera sees

The roof of a stationary stack comes from the colour mix at that part of
the real yard. A moving box keeps one paint reference through successive
vehicles, varying with the light. Neither view identifies actual freight.

The 63 [surveyed bands](PORTYARDS.md) at 13 terminals cover about 2.82 km².
The analyser reads the same [eight pinned one-metre windows](HARBORBUILDINGS.md)
of [2024 USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer).
It excludes the outer metre and dark or ambiguous observations. A candidate
must have similar neighbours along the container axis, which faces the
water at Pier 400. Neutral roofs also require a lateral contrast to screen
out pavement. Trucks, bright pavement and shadows can still bias the mix.

It finds 664,373 square metres of useful surface signal. Each band has
three local distributions, smoothed by the band's own colours when
coverage is sparse. Each bank draws stable shades from its nearest
distribution, including independent roofs for pairs of twenties. The
photographs stay outside Git. The seven thresholds per zone contain no
images, box numbers, vehicle details or operator attribution.

| Yard | Selected m² | Oxide | Green | Blue | Ochre |
| --- | ---: | ---: | ---: | ---: | ---: |
| Everport | 16,148 | 36.2% | 42.8% | 2.9% | 0.2% |
| Pier 400 | 206,641 | 54.1% | 12.3% | 4.9% | 6.2% |
| LB Pier A | 58,279 | 41.5% | 1.9% | 41.3% | 0.3% |
| LB Pier T | 47,616 | 41.1% | 0.4% | 2.4% | 27.7% |

The remaining samples are orange, magenta, white and silver. These are
shares of selected surface, not box counts. Pier C has only 1,088 m² of
classified signal. Its colours are less certain. An overhead view alone
cannot establish a company, a lease or the presence of cargo.

## Data for boxes in motion

The broader equipment model uses the [FMC 2025 transpacific chart](https://www.fmc.gov/wp-content/uploads/2026/04/FY-2025-Annual-Report.pdf#page=13)
with equal weight for each quarter. It splits the groups with the [Q1–Q3
2024 carrier chart](https://www.fmc.gov/wp-content/uploads/2025/04/FY-2024-Annual-Report.pdf#page=13).
Imports and exports have separate distributions. The [December 2026 LA
service register](https://kentico.portoflosangeles.org/getmedia/6092f0f7-9e77-4b80-9b65-f6c6b4b5f9e1/shipping-line-services-and-port-rotations-by-terminal)
helps place them. A service may carry multiple operators' boxes.
[Triton's 2025 filing](https://www.sec.gov/Archives/edgar/data/1660734/000166073426000005/trtn-20251231.htm)
estimates a 47% worldwide lessor share by TEU. Using that as an initial
equipment pool is an illustrative assumption. Leasing does not determine
paint. The affiliate, paint and wear splits are also model choices.

## Measured ship envelopes

| Example in the model | Length × beam in metres | Public reference |
| --- | ---: | --- |
| 402 | 366.93 × 42.8 | [Grete Maersk](https://www.hafen-hamburg.de/en/vessels/grete-maersk-26954/) |
| 404 | 366 × 48.2 | [Maersk Essen](https://www.hafen-hamburg.de/en/vessels/maersk-essen-4707/) |
| 406 | 366.47 × 48.2 | [Maersk Evora](https://www.hafen-hamburg.de/en/vessels/maersk-evora-24072/) |
| Pier E | 366.469 × 48.2 | [OOCL Poland](https://www.oocl.com/eng/ourservices/vessels/mclass13208/Pages/ooclpoland.aspx) |

The berth choices and clocks are illustrative. [PMA's 2017 report](https://www.pmanet.org/wp-content/uploads/2023/03/PMA_Annual_Report_2017.pdf#page=4)
places Essen at Pier 400. The [Long Beach dashboard dated October 13,
2025](https://fdra.org/wp-content/uploads/2025/10/Operations-Dashboard-Port-of-Long-Beach-10.13.25.pdf#page=2)
lists Poland as an expected LBCT call. A scheduled arrival is not a
confirmed arrival. Lengths refer to the historical profiles. The
[design contractor](https://deltamarin.com/app/uploads/pregenerate_pdf/grete-maersk.pdf)
lists Grete at 367.281 m, 0.351 m longer than Hamburg's port entry.
Pilot clearance follows beam, with 2.4 m between hulls at rendezvous.

## Reproduce

Use the local folder from [harbor buildings](HARBORBUILDINGS.md) for
the photographs and [traffic](PORTTRAFFIC.md) for the survey.

```sh
python3 -B tools/terrain/test_port_paint.py
python3 -B tools/terrain/port_paint.py "$photos"
python3 -B tools/terrain/check_port_classes.py "$work/harbor.json"
python3 -B tools/terrain/port_traffic.py "$work/harbor.json"
```

Use `--fetch` to fill missing public photos and `--write` to update the
threshold table after review. A changed source digest stops the build.
The route check samples full rectangular footprints along each approach
at quarter-second intervals, including the turn and sideways approach.
It checks the part inside the survey against the coast and the other
moored envelopes. The LA and Long Beach runs covered 16,323 and 21,683
positions respectively. Both had zero overlaps.
