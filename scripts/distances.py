#!/usr/bin/env python3
"""Direct (straight-line) vs walking (OSRM foot) distances from the ensemble (slide 4).

Input : raw/osrm_foot_routes.json (cached OSRM responses; run with --fetch to refresh)
Output: outputs/distances.csv
Run   : python3 distances.py            # offline, uses cache
        python3 distances.py --fetch    # re-queries OSRM and rewrites the cache

Origin      : ensemble reference point 39.6624809 N, 66.9878108 E.
Destinations: coordinates of the POI nodes / published site points (see DEST below).
Direct      : haversine on WGS84, R = 6,371,000 m.
On foot     : OSRM foot profile (routing.openstreetmap.de/routed-foot), route distance of the
              fastest walking route between the two points, OSM snapshot 24.12.2026.
Minutes     : on-foot metres / 4.5 km/h.
STATUS      : COMPUTED (desk computation; not field-timed).
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, RAW, LAT0, LON0, compass, haversine_m, to_en, write_csv  # noqa: E402

BASE = "https://routing.openstreetmap.de/routed-foot/route/v1/foot"
CACHE = os.path.join(RAW, "osrm_foot_routes.json")

# key, display name, lat, lon, coordinate source
DEST = [
    ("siab_bazaar", "Siab Bazaar", 39.6627889, 66.9805432, "Wikipedia / OSM Siab bazaar point"),
    ("hazrat_khizr", "Hazrat Khizr Mosque", 39.6634216, 66.9833227, "OSM node"),
    ("bibi_khanym", "Bibi-Khanym Mosque", 39.6605556, 66.9791667, "OSM node"),
    ("registan", "Registan", 39.6547222, 66.9755556, "OSM node"),
    ("afrasiab_site", "Afrasiab - ancient site", 39.6713889, 66.9877778, "OSM historic=ruins / Wikipedia"),
    ("afrasiab_museum", "Afrasiab Museum", 39.6694058, 66.9933439, "OSM node"),
    ("gur_emir", "Gur-e-Amir", 39.6483333, 66.9688889, "OSM node"),
    ("ulugh_beg_observatory", "Ulugh Beg Observatory", 39.675, 67.005, "OSM node"),
]


def fetch_all():
    cache = dict(retrieved_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), profile="foot",
                 base=BASE, origin=[round(LON0, 7), round(LAT0, 7)], routes={})
    for key, name, lat, lon, _src in DEST:
        url = f"{BASE}/{LON0:.7f},{LAT0:.7f};{lon:.7f},{lat:.7f}?overview=false&alternatives=false&steps=false"
        req = urllib.request.Request(url, headers={"User-Agent": "ZilolRestorationDeck/1.0 (student HUL analysis)"})
        with urllib.request.urlopen(req, timeout=40) as r:
            data = json.loads(r.read().decode("utf-8"))
        cache["routes"][key] = dict(url=url, response=data)
        rt = data["routes"][0]
        print(f"OSRM {name:26s} {rt['distance']:7.1f} m  {rt['duration']:6.1f} s  (code {data.get('code')})")
        time.sleep(1.2)
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f)
    return cache


def main():
    fetch = "--fetch" in sys.argv
    if fetch or not os.path.exists(CACHE):
        cache = fetch_all()
    else:
        with open(CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    rows = []
    for key, name, lat, lon, src in DEST:
        e, n = to_en(lat, lon)
        direct = haversine_m(LAT0, LON0, lat, lon)
        rt = cache["routes"][key]["response"]["routes"][0]
        foot = rt["distance"]
        detour = foot - direct
        pct = 100.0 * detour / direct
        mins = foot / 4500.0 * 60.0
        rows.append((key, name, f"{lat:.7f}", f"{lon:.7f}", round(e, 1), round(n, 1), compass(e, n),
                     round(direct), round(foot), round(detour), round(pct, 1), round(mins, 1),
                     round(rt["duration"], 1), "COMPUTED", src))
        print(f"{name:26s} {compass(e, n):>2s}  direct {direct:6.0f} m  foot {foot:6.0f} m  {pct:+5.1f}%  ~{mins:4.1f} min")
    write_csv(os.path.join(OUT, "distances.csv"),
              ["key", "destination", "lat", "lon", "east_m", "north_m", "direction", "direct_m", "foot_m",
               "detour_m", "detour_pct", "minutes_at_4_5kmh", "osrm_duration_s", "status", "coordinate_source"], rows)
    print(f"\nOSRM cache: {cache.get('retrieved_utc', 'n/a')}  |  {len(rows)} destinations  |  snapshot 24.12.2026")
    print("NOTE: desk computation, not field-timed; walking times are estimates at 4.5 km/h.")


if __name__ == "__main__":
    main()
