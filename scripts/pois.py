#!/usr/bin/env python3
"""POIs around the ensemble from OSM (slides 3, 7): coordinates, distance, direction, category.

Input : raw/osm_pois.json  (Overpass, nwr around the site: historic, tourism, amenity, shop,
        highway=bus_stop, barrier, ... ; retrieved 24.12.2026)
Output: outputs/pois.csv
Run   : python3 pois.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, compass, load_json, to_en, write_csv  # noqa: E402

CATS = [  # (tag key, tag value, category) — first match wins
    ("amenity", "ticket", "ticket office"),
    ("amenity", "parking", "parking"),
    ("amenity", "toilets", "toilets"),
    ("amenity", "bus_station", "bus station"),
    ("amenity", "restaurant", "restaurant"),
    ("amenity", "fuel", "fuel station"),
    ("amenity", "place_of_worship", "mosque / place of worship"),
    ("amenity", "shelter", "shelter"),
    ("amenity", "information", "information"),
    ("tourism", "viewpoint", "viewpoint"),
    ("tourism", "attraction", "attraction"),
    ("tourism", "hotel", "hotel"),
    ("tourism", "hostel", "hostel"),
    ("tourism", "guest_house", "guest house"),
    ("historic", "tomb", "tomb / mausoleum node"),
    ("historic", "memorial", "memorial"),
    ("historic", "archaeological_site", "archaeological site"),
    ("historic", "citywalls", "city wall trace"),
    ("historic", "monument", "monument"),
    ("highway", "bus_stop", "bus stop"),
    ("barrier", "gate", "gate / barrier"),
    ("barrier", "fence", "gate / barrier"),
    ("shop", "gift", "gift / souvenir shop"),
    ("shop", "clothes", "shop"),
    ("shop", "convenience", "shop"),
]


def classify(tags):
    name = (tags.get("name") or "").lower()
    if "hammom" in name or "hammam" in name:
        return "hammam ruins"
    for k, v, cat in CATS:
        if tags.get(k) == v:
            return cat
    for k in ("shop",):
        if tags.get(k):
            return "shop"
    if tags.get("historic"):
        return "historic=" + tags["historic"]
    if tags.get("tourism"):
        return "tourism=" + tags["tourism"]
    if tags.get("amenity"):
        return "amenity=" + tags["amenity"]
    if tags.get("barrier"):
        return "barrier=" + tags["barrier"]
    return "other"


def main():
    els = load_json("osm_pois.json")["elements"]
    rows = []
    for el in els:
        t = el.get("tags") or {}
        lat = el.get("lat") or (el.get("center") or {}).get("lat")
        lon = el.get("lon") or (el.get("center") or {}).get("lon")
        if lat is None or lon is None:
            continue
        e, n = to_en(lat, lon)
        d = (e * e + n * n) ** 0.5
        rows.append((el.get("type", ""), el.get("id", ""), t.get("name") or t.get("name:en") or "",
                     classify(t), f"{lat:.7f}", f"{lon:.7f}", round(e, 1), round(n, 1), round(d, 1),
                     compass(e, n), ";".join(f"{k}={v}" for k, v in t.items() if not k.startswith("name:"))))
    rows.sort(key=lambda r: r[8])
    write_csv(os.path.join(OUT, "pois.csv"),
              ["osm_type", "osm_id", "name", "category", "lat", "lon", "east_m", "north_m", "dist_m",
               "direction", "tags"], rows)
    print(f"{len(rows)} POIs written -> outputs/pois.csv")
    for r in rows:
        if r[8] <= 300 and r[3] not in ("tomb / mausoleum node", "gate / barrier"):
            print(f"  {r[8]:5.0f} m {r[9]:>2s}  {r[3]:26s} {r[2]}")


if __name__ == "__main__":
    main()
