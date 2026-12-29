# The Los Angeles River below Sepulveda Dam

| Feb 3 at 1:45 p.m. PST | Feb 5 at 1:45 p.m. PST |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1706996700000,-20481000,12257000,12000,wx"><img src="../gallery/weather-la-riverlow.webp" alt="River channel under Sepulveda Boulevard before the storm" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707169500000,-20481000,12257000,12000,wx"><img src="../gallery/weather-la-riverhigh.webp" alt="Brown runoff in the same channel during the rise" width="100%"></a> |

At 07:00 PST on February 4, 2024, [USGS station 11092450](https://waterdata.usgs.gov/monitoring-location/USGS-11092450/)
recorded 35 ft³/s and 0.91 ft of gauge height. Exactly one day later the
approved record peaked at 17,400 ft³/s and 13.54 ft. Water rose 3.85 m.
At the same view, more of the concrete wall disappears behind the current.

| UTC ms | Local time | Discharge | Gauge height |
|---|---|---:|---:|
| 1706996700000 | February 3, 13:45 | 27.2 ft³/s | 0.86 ft |
| 1707058800000 | February 4, 07:00 | 35 ft³/s | 0.91 ft |
| 1707145200000 | February 5, 07:00 | 17,400 ft³/s | 13.54 ft |
| 1707169500000 | February 5, 13:45 | 14,100 ft³/s | 11.84 ft |

## Replay

Use the public LA surveys and the optional `sepulveda.bin` together. With
the layer connected, compare these two dawn frames. Use the afternoon
times above for a brighter view. For both freeway and boulevard crossings
use `-20510000 12300000 2350`. Each capture replaces `la.ppm`.

```sh
./projector --la-view 1707058800000 -20481000 12257000 7000
./projector --la-view 1707145200000 -20481000 12257000 7000
```

The channel uses the [area map](BASIN.md). Call
`la_sepulveda(mut frame.base,v,light,ms,record)` immediately before
`la_regional_roads_lit` in each regional backdrop path. Supply the
checked byte slice or `[]`. This keeps roads, traffic and buildings
above the river. The shared ASCII conversion remains last.

## Gauge archive

The [generator](../../tools/weather/sepulveda.py) prints three bounded
[USGS Water Data](https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous)
queries. Keep all downloads and the numeric result outside Git. Build
into an unused filename, then place the checked result alongside the LA
surveys in the host's data directory.

```sh
work=$(mktemp -d)
python3 tools/weather/sepulveda.py --sources | while read -r name url
do
  curl -fsSL --retry 2 --max-time 60 "$url" -o "$work/$name" || exit 1
done
python3 tools/weather/sepulveda.py --build "$work" "$work/sepulveda.bin"
python3 tools/weather/sepulveda.py --verify "$work/sepulveda.bin"
blood test --release --guard -k 'LA Sepulveda'
```

USGS parameters 00060, 00065 and 63160 provide discharge, gauge height
and elevation. All 385 timestamps agree from February 3 at 08:00 UTC
through February 7 at 08:00 UTC. Each elevation is the gauge height plus
655.13 ft NAVD88. The generator requires complete approved values and the
exact digest. A missing or invalid file leaves the reference channel.
Each ten-second backdrop uses the latest reading at its start, without
looking forward. Beyond the last sampled backdrop the event disappears.

SPV1 has four little-endian words for magic, site number, start epoch
seconds and step seconds. In each following 32-bit word, bits 0–19 hold
tenths of ft³/s and bits 20–31 hold hundredths of a foot. The file is
1,556 bytes, CRC32C `5fe5d5c0`, SHA-256
`3d1e1d4a2caa559fc170f837a91c5fc0961f944b27f2dce55f0ee6ef629e1afe`.

## Location and limits

* The [USGS site](https://api.waterdata.usgs.gov/ogcapi/v1/collections/monitoring-locations/items/USGS-11092450?f=json)
  is mapped with five arcseconds of horizontal uncertainty. The reference
  section is about 18 m away on the [river axis](https://www.openstreetmap.org/way/156415041).
  The 32 m area grid has no water-class samples on the 400 m of channel
  centred there. The local model follows 62 sections from the
  [dam outlet](https://www.openstreetmap.org/way/918976910) to Kester Avenue.
* [USGS 3DEP B23](https://www.fisheries.noaa.gov/inport/item/80274/full-list)
  [returns](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  from October 15, 2023 UTC locate water, walls and road decks. Near the
  reference section the median water elevation was 199.93 m, with the
  upper bank about 5.06 m higher. The renderer offsets the surveyed surface
  along this reach by the elevation change at that one point. Water tint,
  foam, motion, deck details and the rest of the water profile are modeled.
  Gauge height is relative to the station datum. It gives neither local
  water depth nor inundation boundaries. No gate positions are inferred.
* [County canopy](https://image.gis.lacounty.gov/image/rest/services/LARIAC7/TREE_CANOPY_2024/ImageServer)
  in the 2023–24 survey and elevated lidar returns support 126 crown
  clusters. The locations represent foliage. Crown shape is approximate.
* [OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright),
  December 29, 2026 UTC. Ways 49436673, 161438052, 1086087843, 1086087844,
  430279780, 32890235 and 181549073 locate the ramps, I-405, footbridge,
  Sepulveda Boulevard and Kester Avenue. The [north](https://www.openstreetmap.org/way/1034990281)
  and [south](https://www.openstreetmap.org/way/13372776) ends of Noble Avenue
  stop about 21 m and 33 m from the river axis. Lidar shows water through
  the gap. The 2026 LRS1 survey connects them with tier 5 line 697331 in
  tile 555 from (−20032, 12096) to (−20032, 12142). The painter skips only
  that exact packed line. Retire `la_noble_gap` once the source is repaired
  and check `-20032000 12122000 10500` for two separate street ends.
