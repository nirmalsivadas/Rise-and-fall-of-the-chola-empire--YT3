# Chola atlas · Sources and method

## Geographical foundation

The project uses local copies of [Natural Earth ocean 1:10m](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-ocean/) v5.1.1, [rivers and lake centerlines 1:10m](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-rivers-lake-centerlines/) v5.0.0 and [shaded relief](https://www.naturalearthdata.com/downloads/10m-raster-data/10m-shaded-relief/) SR_LR v2.0.0. [Natural Earth terms](https://www.naturalearthdata.com/about/terms-of-use/) describe the datasets as public domain. Source archives were copied read-only from the local Indus project. This atlas uses no prior film artwork.

Coordinates are WGS 84, longitude then latitude. The following points identify localities at editorial scale. The evidence for events and governance remains the [Gate A bibliography](../../research/BIBLIOGRAPHY.md) and the [per-shot evidence notes](QGIS_SPECIFICATIONS.md).

| Location | Longitude, latitude | Verification |
|---|---|---|
| Thanjavur | 79.1382, 10.786 | [Town](https://mapcarta.com/Thanjavur) |
| Madurai | 78.1141, 9.9261 | [City](https://mapcarta.com/Madurai) |
| Takkolam | 79.73252, 13.01643 | [Locality](https://mapcarta.com/14856092) and [village](https://mapcarta.com/N4225380540). No battlefield coordinates inferred. |
| Anuradhapura | 80.411, 8.335 | [Town centre](https://en.wikipedia.org/wiki/Anuradhapura) and [UNESCO site](https://whc.unesco.org/en/list/200/) |
| Polonnaruwa | 81.00056, 7.91583 | [Historic city](https://whc.unesco.org/en/list/201/) and [site description](https://www.lankapradeepa.com/2020/10/polonnaruwa-ancient-city.html) |
| Barus | 98.39977, 2.01026 | [Town](https://mapcarta.com/14776614). The 1088 marker concerns merchant presence, not a precise inscription findspot. |

## What is and is not measured

QGIS MCP exported EPSG:4326 land masks and relief for the 15 working bookmarks and clipped the hydrography. Python composed the 2D plates with serif lettering, relief softening, texture, symbols and dates. Registration uses the exact visible boxes in work/frames.json and 3840 × 2160 world files. QGIS then loaded all plates and verified their extents. The base reflects modern geographic context. Ancient shorelines, mobile delta channels and exact military paths cannot be reconstructed from this dataset. No distance measurement is intended.

The QGIS project contains a mutually exclusive D2 plate group, the three source layers, town anchors and schematic campaign directions. Choose a plate, then zoom to that layer. Show source layers separately for inspection. The exported PNGs are flattened. Adjust keys, text positions and washes in atlas.py. The reference arrow vectors serve for checking direction, not tracing surveyed routes. Any revised output should receive a new version before import.
