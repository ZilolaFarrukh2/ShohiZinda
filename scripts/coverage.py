#!/usr/bin/env python3
"""Building-footprint coverage of rings around the ensemble (slides 3? no — slides 5 and 13).

Input : raw/osm_buildings.json  (Overpass, building ways + relations, around 650 m, 24.12.2026)
Method: every building way with >= 3 vertices is projected to local metres; its area and
        AREA-WEIGHTED centroid are computed; the footprint is assigned to a ring by the
        distance of that centroid from the ensemble reference point; footprint areas are
        summed and divided by the ring (or band) area.
        Relations without geometry (6 multipolygons in the extract) are skipped and counted.
Output: outputs/coverage.csv              one row per zone
        outputs/building_assignments.csv  one row per footprint (provenance)
Run   : python3 coverage.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, load_json, poly_area_centroid, to_en, to_latlon, write_csv  # noqa: E402

ZONES = [(0, 250), (250, 500), (0, 500)]
BAND = {"0-250": (0, 250), "250-500": (250, 500), "0-500": (0, 500)}


def main():
    data = load_json("osm_buildings.json")
    els = data["elements"]
    footprints = []
    skipped_no_geom = 0
    for el in els:
        g = el.get("geometry") or []
        if el.get("type") != "way" or len(g) < 3:
            skipped_no_geom += 1
            continue
        pts = [to_en(p["lat"], p["lon"]) for p in g]
        A, cx, cy = poly_area_centroid(pts)
        if A <= 0:                                   # wrong winding for some polygons -> recompute reversed
            A, cx, cy = poly_area_centroid(pts[::-1])
        footprints.append(dict(id=el["id"], type=el.get("type", ""), area=abs(A), e=cx, n=cy,
                               d=math.hypot(cx, cy), tags=el.get("tags") or {}))

    def zone_of(d):
        for name, (lo, hi) in BAND.items():
            if lo < d <= hi or (lo == 0 and d <= hi):
                if name == "250-500" and d <= 250:
                    continue
                return name
        return ""

    rows = []
    assign = []
    for fp in footprints:
        z = zone_of(fp["d"])
        lat, lon = to_latlon(fp["e"], fp["n"])
        assign.append((fp["id"], fp["type"], round(fp["area"], 2), round(fp["e"], 2), round(fp["n"], 2),
                       round(fp["d"], 2), z, fp["tags"].get("building", ""), fp["tags"].get("name", ""),
                       round(lat, 7), round(lon, 7)))
    assign.sort(key=lambda r: r[5])
    write_csv(os.path.join(OUT, "building_assignments.csv"),
              ["osm_id", "osm_type", "footprint_m2", "centroid_east_m", "centroid_north_m", "distance_m",
               "zone", "building_tag", "name", "centroid_lat", "centroid_lon"], assign)

    for lo, hi in ZONES:
        ring_area = math.pi * (hi * hi - lo * lo)
        sel = [fp for fp in footprints if lo < fp["d"] <= hi or (lo == 0 and fp["d"] <= hi)]
        if (lo, hi) == (0, 500):
            sel = [fp for fp in footprints if fp["d"] <= 500]
        n = len(sel)
        fa = sum(fp["area"] for fp in sel)
        name = f"{lo}-{hi}"
        rows.append((name, lo, hi, round(ring_area), n, round(fa), round(100.0 * fa / ring_area, 2),
                     "area-weighted footprint centroid; OSM footprint area sum / ring area"))
        print(f"{name:>8s} m  ring {ring_area:9.0f} m2  buildings {n:3d}  footprint {fa:8.0f} m2  "
              f"coverage {100.0 * fa / ring_area:5.2f}%")

    write_csv(os.path.join(OUT, "coverage.csv"),
              ["zone_m", "inner_m", "outer_m", "ring_area_m2", "buildings", "footprint_m2", "coverage_pct",
               "method"], rows)
    print(f"\nfootprints used: {len(footprints)}  |  skipped (no polygon geometry / relations): {skipped_no_geom}")
    print("reference point 39.6624809 N, 66.9878108 E  |  OSM snapshot", data.get("osm3s", {}).get("timestamp_osm_base"))
    print("NOTE: OSM-mapped footprint coverage only; not field-surveyed. Rings are study areas, not legal boundaries.")


if __name__ == "__main__":
    main()
