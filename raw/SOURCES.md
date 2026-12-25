# Raw inputs (`raw/`)

All OpenStreetMap data were retrieved on **24 December 2026** (UTC 2026-12-24) from the
Overpass API (`https://overpass.openstreetmap.fr/api/interpreter`) and the OSM API v0.6
(`https://api.openstreetmap.org/api/0.6/`), with a browser-style user agent. Data
© OpenStreetMap contributors, available under the Open Database Licence (ODbL).

Reference point for all "around" queries: **39.6624809 N, 66.9878108 E** (centroid of the OSM
precinct polygon, relation 17141908).

| File | What it is | Elements | OSM base timestamp (`osm3s.timestamp_osm_base`) | Query (as run) |
|---|---|---|---|---|
| `osm_relation_17141908.xml` | OSM relation 17141908 (the Shah-i-Zinda precinct): all member nodes and ways | 38 nodes, 5 ways | — | `relation(17141908); out body; >; out skel qt;` |
| `osm_buildings.json` | Building footprints around the site | 671 elements (665 ways with geometry, 6 relations without geometry) | 2026-12-24T18:06:21Z | `[out:json][timeout:90];(way["building"](around:650,39.6624809,66.9878108);relation["building"](around:650,39.6624809,66.9878108););out geom;` (reconstructed from the extract; `around` radius confirmed by the element extent) |
| `osm_roads.json` | Roads, footways, steps and paths near the site (for the figure-ground and plan drawings) | 365 ways | 2026-12-24T18:06:21Z | `[out:json][timeout:90];way["highway"](around:650,39.6624809,66.9878108);out geom;` (reconstructed from the extract) |
| `osm_roads_wide.json` | Street network of north-eastern Samarkand for the context map (slide 4) | 4,715 ways; extent ≈ 39.619–39.702 N, 66.937–67.041 E | 2026-12-24T18:46:57Z | `[out:json][timeout:60];way["highway"](around:3300,39.6624809,66.9878108);out geom;` (exact query) |
| `osm_pois.json` | Named and unnamed points of interest around the site: tombs, ticket office, parking, toilets, bus station, viewpoints, shops, hotels, information, barriers, etc. | 62 elements | 2026-12-24T18:17:30Z | Overpass `nwr` around 500 m for `historic`, `tourism`, `amenity`, `shop`, `highway=bus_stop`, `barrier`, `building` of worship etc. (reconstructed: the tag classes present in the file) |
| `osrm_foot_routes.json` | Cached OSRM foot-routing responses for the 8 destinations on slide 4 (request URLs + full JSON responses) | 8 routes | routing snapshot 24.12.2026 | `GET https://routing.openstreetmap.de/routed-foot/route/v1/foot/{lon0},{lat0};{lon},{lat}?overview=false&alternatives=false&steps=false` — see `scripts/distances.py --fetch` |

Notes

- The JSON files are unmodified Overpass responses; the XML file is the unmodified OSM API response.
- `osm_buildings.json` contains 6 multipolygon relations without inline geometry; they are skipped by
  `scripts/coverage.py` and reported in its console output (665 footprints used).
- OSRM routing data © OpenStreetMap contributors (ODbL), routed on the OSRM demo server.
- The Overpass QL strings for `osm_buildings.json`, `osm_roads.json` and `osm_pois.json` were not saved
  verbatim at retrieval time; the strings above are reconstructed from the extracts and are
  functionally equivalent for re-downloading the same layers.
