# Computations — Shah-i-Zinda historic urban landscape desk study

Everything numeric in the deck that is tagged **COMPUTED** comes from this folder. The workflow is
plain Python 3 (standard library only) over a frozen OpenStreetMap snapshot of **24 December 2026**.

- Reference point (origin of all local coordinates): **39.6624809 N, 66.9878108 E** — centroid of the
  OSM precinct polygon (relation 17141908).
- Projection: local equirectangular in metres about the origin (`111,320·cos φ` m per degree longitude,
  110,540 m per degree latitude; difference from UTM 42N over 500 m is < 1 %).
- Licence: OpenStreetMap data and OSRM routing data © OpenStreetMap contributors, **ODbL**.
- These are desk computations, **not field measurements**; OSM may omit structures and node positions
  are approximate.

## Folder layout

```
computations/
├── README.md
├── raw/                         frozen inputs (see raw/SOURCES.md for queries and dates)
│   ├── osm_buildings.json       665 building footprints with geometry (671 elements)
│   ├── osm_roads.json           streets, footways, steps near the site
│   ├── osm_roads_wide.json      street network for the context map
│   ├── osm_pois.json            62 POIs around the site
│   ├── osm_relation_17141908.xml  precinct polygon (38 nodes, 5 ways)
│   ├── osrm_foot_routes.json    cached OSRM foot routes (8 destinations)
│   └── SOURCES.md
├── scripts/
│   ├── common.py                projection, ring area/centroid, haversine, compass helpers
│   ├── coverage.py              building-footprint coverage of rings        -> outputs/coverage.csv, building_assignments.csv
│   ├── precinct.py              precinct area / bbox / perimeter           -> outputs/precinct.json
│   ├── distances.py             direct vs OSRM on-foot distances           -> outputs/distances.csv
│   └── pois.py                  POI distances and categories               -> outputs/pois.csv
├── outputs/                     generated tables (committed, deterministic)
├── register/
│   └── mausoleum_register.csv   11 surviving mausoleums + non-mausoleum structures (sources/status columns)
└── (deck build scripts live outside this folder in ../build/)
```

## Reproduce

```bash
cd computations/scripts
python3 coverage.py        # ~1 s
python3 precinct.py        # ~0.2 s
python3 pois.py            # ~0.2 s
python3 distances.py       # offline from raw/osrm_foot_routes.json
python3 distances.py --fetch   # optional: re-query OSRM (network), rewrites the cache
```

No third-party packages are needed. `../build/make_maps.py` reads `raw/` and the `register/` CSV via
`common.py`-equivalent formulas to draw the three maps (context, figure-ground, plan) and the
mausoleum histogram/register on slides 3, 4, 5, 6, 7, 11.

## Key results (as used in the deck)

### 1. Building-footprint coverage (`outputs/coverage.csv`)

Method: each of the 665 footprint ways is projected, its area and **area-weighted centroid** computed,
the footprint assigned to a ring by the centroid's distance from the reference point; footprint areas
are summed and divided by the ring/band area.

| Zone | Zone area (m²) | Buildings | Footprint (m²) | Coverage |
|---|---:|---:|---:|---:|
| 0–250 m ring | 196,350 | 67 | 9,565 | **4.87 %** |
| 250–500 m band | 589,049 | 281 | 46,565 | **7.91 %** |
| 0–500 m ring | 785,398 | 348 | 56,130 | **7.15 %** |

> **Superseded first-pass figures:** an earlier pass that used the vertex-mean centroid gave
> 5.1 % (71 buildings, 10,058 m²), 7.9 % (282, 46,615 m²) and 7.2 % (353, 56,673 m²). The deck and map
> ink/grey split use the area-weighted values above (4.9 %, 7.9 %, 7.2 %). Do not mix the two sets.

Caveats: OSM-mapped coverage only; 6 multipolygon relations without geometry are skipped; rings are
study areas of the analysis, not legal protection boundaries.

### 2. Ensemble precinct (`outputs/precinct.json`)

| Quantity | Value |
|---|---|
| Main precinct ring (way 203544496) | **8,517 m² = 0.852 ha**, 31 vertices, perimeter ≈ 514 m |
| Bounding box of main ring | **≈ 190 m N–S × 80 m E–W** (190.2 × 79.7 m) |
| Two small outer rings (gate structures) | 41.0 m² and 21.9 m²; all outer rings = 8,580 m² |

This is the OSM precinct polygon; building footprints inside it are OSM outlines (38 structures in
the slide 6 frame), not measured survey drawings.

### 3. Direct vs on-foot distances (`outputs/distances.csv`)

Origin = reference point. Direct = haversine (R = 6,371,000 m). On foot = OSRM foot profile,
route distance, snapshot 24.12.2026. Minutes = on-foot metres ÷ 4.5 km/h. Direction = 16-point compass
of the destination as seen from the origin.

| Destination | Dir. | Direct (m) | On foot (m) | Detour | ≈ min |
|---|---:|---:|---:|---:|---:|
| Siab Bazaar | W | 623 | 889 | +42.6 % | 11.8 |
| Hazrat Khizr Mosque | WNW | 398 | 684 | +71.9 % | 9.1 |
| Bibi-Khanym Mosque | WSW | 770 | 1,115 | +44.8 % | 14.9 |
| Registan | SW | 1,358 | 1,844 | +35.7 % | 24.6 |
| Afrasiab — ancient site | N | 991 | 2,030 | **+104.9 %** | 27.1 |
| Afrasiab Museum | NNE | 904 | 1,209 | +33.7 % | 16.1 |
| Gur-e-Amir | SW | 2,258 | 3,038 | +34.5 % | 40.5 |
| Ulugh Beg Observatory | NE | 2,025 | 2,489 | +22.9 % | 33.2 |

Caveats: desk computation, not field-timed; the OSRM demo server's snapshot may differ from the
Overpass snapshot by minutes; destination coordinates are OSM nodes (Siab Bazaar: 39.6627889,
66.9805432).

### 4. POIs in the entrance zone (`outputs/pois.csv`)

62 OSM elements with name, category, local east/north, distance and direction. Used on slides 3 and 7:
ticket office 82 m S; viewpoint 106 m E and another 37 m S; gift shops 107 m SE and 111 m SE;
hammam ruins 109 m S; toilets 129 m SE; parking 124 m SE, 177 m SE and 244 m E; bus station 248 m E;
restaurant 232 m E; hotel 176 m SE; information 34 m SW; Siab Bazaar 623 m W (direct; see distances).

### 5. Mausoleum register (`register/mausoleum_register.csv`)

11 surviving mausoleums (10 dated + the undated Octahedron) and 5 non-mausoleum structures.
Histogram decades for the 10 dated mausoleums: 1330s 1 · 1340s 1 · 1360s 1 · 1370s 2 · 1380s 3 ·
1400s 1 · 1430s 1. Dates and attributions follow Wikipedia EN/RU summaries and **must be verified**
against Golombek & Wilber (1988) and the nomination dossier before final submission — see the
`source_status` column and the deck's verification register (slide 14).

## Where the deck uses these files

| Deck slide | Uses |
|---|---|
| 3 | register histogram; ticket office distance |
| 4 | `map_context` from `osm_roads_wide.json` + `osm_pois.json`; distance table from `distances.csv` |
| 5 | `map_figground` and the three coverage tiles from `coverage.csv` / `coverage.py` |
| 6 | `map_plan` from `osm_relation_17141908.xml` + `osm_buildings.json`; precinct numbers from `precinct.json` |
| 7 | `map_setting` from `osm_pois.json`, `osm_roads.json`, `osm_buildings.json`; POI distances from `pois.csv` |
| 11 | register table and histogram from `register/mausoleum_register.csv` |
| 13, 15 & appendix A1–A2 | synthesis numbers and the reference to this folder |

When citing the repository in the deck, use: *“Computation files, scripts and raw OSM extracts:
`computations/` in this repository (README.md, outputs/, scripts/).”*
