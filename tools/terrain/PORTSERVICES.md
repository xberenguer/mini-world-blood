# Which shipping lines call here?

[The service picker](../../src/portservices.blood) chooses a plausible
carrier family for simulated cargo using a stable draw from 0 to 999,999.
It has two different sources. LA publishes scheduled routes with their
participating lines. The Long Beach sample lists individual ships. Neither
source measures the owners of boxes on deck. See [container paint](PORTPAINT.md)
for separate measurements of the yards and broader equipment assumptions.

## Los Angeles

Count each of the 24 rotations in the port's [December 1, 2026
register, pp. 1–2](https://kentico.portoflosangeles.org/getmedia/6092f0f7-9e77-4b80-9b65-f6c6b4b5f9e1/shipping-line-services-and-port-rotations-by-terminal)
once, including services with several code names. The port replaces this
file as the network changes. Its [terminal map](https://kentico.portoflosangeles.org/getmedia/b1277c2b-c88c-4c1e-aedb-113706d28543/2025-pola-container-terminals-map)
distinguishes the two West Basin facilities. The register groups them,
so IDs 1 and 2 share a single distribution.

| ID | Facility | Rotations | Participating lines by rotation |
| ---: | --- | ---: | --- |
| 1, 2 | West Basin | 5 | 2 Hede, 1 MSC, 1 ZIM, 1 Premier |
| 3 | TraPac | 4 | 3 Premier, 1 ZIM |
| 4 | Yusen | 3 | 1 ONE/Hapag-Lloyd, 1 Premier, 1 Premier with Wan Hai |
| 5 | Everport | 1 | 1 Ocean |
| 6 | Fenix, Pier 300 | 5 | 2 CMA CGM/APL, 1 Maersk/Hapag-Lloyd/CMA CGM, 2 Ocean |
| 7 | APM, Pier 400 | 6 | 4 Gemini, 1 Premier, 1 Ocean |

Each rotation receives equal weight. Shorter and longer ships therefore
count alike. [MSC identifies Pearl as a service](https://www.msc.com/en/newsroom/customer-advisories/2026/august/port-rotation-changes-asia-to-uswc-services).
Use the later port register for its location. Hede currently receives
unmarked equipment.

For Gemini (Maersk, Hapag-Lloyd), Premier (Yang Ming, ONE, HMM) and Ocean
(Evergreen, COSCO, CMA CGM, OOCL), use the directional carrier ratios in
[the FMC calculation](PORTPAINT.md#data-for-boxes-in-motion). Split the
combined COSCO family equally between COSCO and OOCL. On PS7 reserve one
quarter for Wan Hai before dividing the remainder among Premier members.
Split other joint services evenly across the lines named in their rows.
These within-service splits are estimates. Actual frequencies, shared
space, charter agreements and loading plans vary by voyage.

## Long Beach

The [port dashboard, October 13, 2025 at 4:44 pm, p. 2](https://fdra.org/wp-content/uploads/2025/10/Operations-Dashboard-Port-of-Long-Beach-10.13.25.pdf#page=2)
records 12 hulls at berth and 32 projected arrivals through November 12.
One ETA has no terminal and contributes to no pier. The picker gives one
draw to each of the other 43 entries. An ETA supplies an example of a
possible visitor only. Pier J has no observed hull in this snapshot.

| ID | Pier | Already alongside | Forecast only |
| ---: | --- | --- | --- |
| 8 | A | 1 Matson, 2 neutral | 3 Matson, 1 neutral |
| 9 | C | 1 Matson | 5 Matson |
| 10 | E | 1 OOCL, 1 COSCO, 1 neutral | 4 OOCL, 2 COSCO, 1 CMA CGM, 1 neutral |
| 11 | G | 1 Yang Ming, 1 neutral | 1 Yang Ming, 1 neutral |
| 12 | J | 0 | 6 CSCL, 2 COSCO, 1 Maersk |
| 13 | T | 3 MSC | 3 MSC |

Count visible name families separately, including the older CSCL mark.
Keep ambiguous or unsupported names neutral. For instance, [Pasha Hawaii
confirms its ship](https://www.pashahawaii.com/news-media/news/592/pasha-hawaii-celebrates-mv-janet-marie-inaugural-call-port-long-beach)
in the Pier A forecast, but the palette lacks that family. Use [Matson's
2025 fleet table, p. 18](https://investor.matson.com/static-files/f0581fd9-718b-4959-9600-2c503cdef60f#page=18)
for all ten Matson matches. A vessel name alone cannot resolve the
commercial operator of a particular voyage. No ship ID or manifest is
needed in the renderer.

## A local example at C62

Daniel K. Inouye arrived at C62 on October 12 at 5:05 am in that report.
The [Pacific Maritime Association's 2018 photograph, p. 43](https://www.pmanet.org/wp-content/uploads/2023/03/PMA_Annual_Report_2018.pdf#page=43)
shows the same ship leaving Long Beach with a tug near the stern.
[Matson's Aloha class](https://www.matson.com/aloha-class.html) lists
854 ft (260.30 m) and 408 reefer slots. [Maritime Optima](https://maritimeoptima.com/public/vessels/pages/imo%3A9719056/mmsi%3A369207000/DANIEL_K_INOUYE.html)
gives a rounded 35 m beam. The photograph and the call are seven years
apart. A white box could be dry equipment or refrigerated.

## Hull references

These published images establish broad paint families. Lighting, time
since repaint and individual vessels change the exact shades. An earlier
[COSCO example](https://www.pmanet.org/wp-content/uploads/2025/03/PMA_Annual_Report_2014.pdf#page=76)
even reverses the light and dark colours. Only original ASCII geometry
belongs in the scene.

| Family key | Example | Upper hull and lettering |
| ---: | --- | --- |
| 0 | [Yang Ming at Angels Gate](https://www.pmanet.org/wp-content/uploads/2024/09/2022-pma-annual-report.pdf#page=8) | Dark navy, white |
| 1 | [ONE](https://www.one-line.com/sites/oneglobal/files/2020-09/Pharma%20Brochure.pdf#page=4) | Magenta, white |
| 2 | [HMM](https://nebraskawheat.gov/wp-content/uploads/2020/07/Thank-yous-Transportation-Reports.pdf#page=44) | Dark blue, white |
| 3 | [Hapag-Lloyd](https://www.hapag-lloyd.com/content/dam/website/downloads/ir/HLAG_Charts_CEO_speech_AGM2024.pdf#page=1) | Black, white, orange funnel |
| 4 | [Evergreen](https://www.evergreen-shipping.us/news/PJD%20customer%20advisory%20JAN%2017%20-%20WEEK%2003.pdf#page=1) | Dark green, white |
| 5 | [COSCO Shipping](https://world.lines.coscoshipping.com/lines_resource/pdf/quality2021en.pdf#page=10) | Blue, white |
| 6 | [CMA CGM](https://www.cma-cgm.com/assets/public/pdf/CMA%20CGM%20Hungary%20Import%20conditions%202019.04.01%2001042019.pdf#page=1) | Navy, white |
| 7 | [ZIM](https://www.zim.com/assets/xtjbrmbj/container-guide.pdf#page=2) | Navy, white |
| 8 | [Wan Hai 377](https://www.jsea.or.jp/wp_2022/wp-content/uploads/2024/12/SEA-Japan-No.-428.pdf#page=4) | White, blue |
| 9 | [SM Line](https://www.inboundlogistics.com/wp-content/uploads/IL_Digital_December2019.pdf#page=61) | Black, white |
| 10 | [MSC](https://www.msc.com/-/media/files/msc-cargo/msc-solutions/digital-solutions/msc-digital-solutions.pdf?rev=bca0580899d946d6a208a2242b44bed1#page=2) | Black, white |
| 11 | [Maersk](https://www.maersk.com/~/media_sc9/maersk/local-information/files/asia-pacific/china/overview/maersk/8-1-how-to-check-schedule-updated-10-june-22.pdf#page=1) | Pale blue, black |
| 19 | [OOCL](https://www.oocl.com/usa/eng/localinformation/localnews/2024/Documents/Customer%20Newsletter%2020240412.pdf#page=1) and [LBCT](https://www.pmanet.org/wp-content/uploads/2023/03/PMA_Annual_Report_2014.pdf#page=16) | Pale grey, red |
| 20 | [APL in the LA port inventory](https://portoflosangeles.org/kmedia/getmedia/e9147367-eac0-4cc3-add7-6bfb6123f7e0/REPORT_Final_BAEI#page=66) | Navy, white |
| 23 | [China Shipping](https://www.mardep.gov.hk/filemanager/en/share/publications/pdf/reports/mai171228_f.pdf#page=5) | Green, white |
| 24 | [Matson](https://www.matson.com/media/Sustainability_Report.pdf#page=13) | Grey, blue, yellow funnel with a blue M |

## Checks

Run `blood test --release --guard -k 'Port service'` for all six LA
rotation groups, both Ocean directions, every assigned Long Beach sample
and the neutral fallback. Family 24 identifies Matson on a vessel.
It needs a separate equipment choice before indexing a box palette.
