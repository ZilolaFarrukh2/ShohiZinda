#!/usr/bin/env python3
"""Precinct polygon statistics from OSM relation 17141908 (slide 6).

Input : raw/osm_relation_17141908.xml  (relation members: 5 ways built from 38 nodes)
Method: ways are closed and projected to local metres; signed ring area + centroid;
        the largest ring is the main precinct polygon, the small rings are gate structures.
Output: outputs/precinct.json
Run   : python3 precinct.py
"""
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import M_PER_DEG_LAT, M_PER_DEG_LON, OUT, RAW, poly_area_centroid, to_en  # noqa: E402


def main():
    root = ET.parse(os.path.join(RAW, "osm_relation_17141908.xml")).getroot()
    nodes = {n.get("id"): (float(n.get("lat")), float(n.get("lon"))) for n in root.findall("node")}
    rings = []
    for w in root.findall("way"):
        nds = [nodes[r.get("ref")] for r in w.findall("nd")]
        if len(nds) < 3:
            continue
        pts = [to_en(la, lo) for la, lo in nds]
        signed, cx, cy = poly_area_centroid(pts)
        if signed < 0:
            signed, cx, cy = poly_area_centroid(pts[::-1])
        lats = [p[0] for p in nds]
        lons = [p[1] for p in nds]
        perimeter = sum(math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) for i in range(len(pts)))
        rings.append(dict(way_id=w.get("id"), vertices=len(pts), area_m2=round(signed, 1),
                          centroid_east_m=round(cx, 1), centroid_north_m=round(cy, 1),
                          perimeter_m=round(perimeter, 1),
                          bbox_ns_m=round((max(lats) - min(lats)) * M_PER_DEG_LAT, 1),
                          bbox_ew_m=round((max(lons) - min(lons)) * M_PER_DEG_LON, 1),
                          lat_min=min(lats), lat_max=max(lats), lon_min=min(lons), lon_max=max(lons)))
    rings.sort(key=lambda r: r["area_m2"], reverse=True)
    main_ring = rings[0]
    out = dict(
        source="OpenStreetMap relation 17141908, retrieved 24.12.2026 (© OpenStreetMap contributors, ODbL)",
        reference_point=dict(lat=39.6624809, lon=66.9878108),
        projection="local equirectangular in metres about reference point",
        main_precinct=main_ring,
        other_outer_rings=rings[1:],
        total_outer_area_m2=round(sum(r["area_m2"] for r in rings), 1),
        note="OSM precinct outline of the ensemble; footprint outlines inside it are building ways, "
             "not a measured survey. '~0.85 ha' on the slides = main ring area (8,517 m2).",
    )
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "precinct.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    m = main_ring
    print(f"main precinct ring (way {m['way_id']}): {m['area_m2']:.1f} m2 = {m['area_m2'] / 10000:.3f} ha  "
          f"bbox N-S {m['bbox_ns_m']:.1f} m x E-W {m['bbox_ew_m']:.1f} m  vertices {m['vertices']}  "
          f"perimeter {m['perimeter_m']:.0f} m")
    for r in rings[1:]:
        print(f"  other ring (way {r['way_id']}): {r['area_m2']:.1f} m2")
    print(f"total outer area: {out['total_outer_area_m2']:.1f} m2")


if __name__ == "__main__":
    main()
