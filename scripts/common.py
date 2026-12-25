"""Shared helpers for the Shah-i-Zinda desk computations (OSM snapshot 24 Dec 2026).

Projection: local equirectangular about the ensemble reference point
(centroid of OSM precinct polygon, relation 17141908) — 39.6624809 N, 66.9878108 E.
At this latitude 1 deg lat = 110,540 m and 1 deg lon = 111,320 * cos(lat0) m
(difference from UTM 42N over 500 m is < 1%).
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
COMP = os.path.dirname(HERE)
RAW = os.path.join(COMP, "raw")
OUT = os.path.join(COMP, "outputs")

LAT0, LON0 = 39.6624809, 66.9878108          # ensemble reference point (precinct centroid)
M_PER_DEG_LAT = 110540.0
M_PER_DEG_LON = 111320.0 * math.cos(math.radians(LAT0))

DIRS16 = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


def to_en(lat, lon):
    """WGS84 -> local (east_m, north_m) about the reference point."""
    return (lon - LON0) * M_PER_DEG_LON, (lat - LAT0) * M_PER_DEG_LAT


def to_latlon(east, north):
    return LAT0 + north / M_PER_DEG_LAT, LON0 + east / M_PER_DEG_LON


def poly_area_centroid(pts):
    """Signed area (m2) and area-weighted centroid of a ring [(x, y), ...]."""
    A = cx = cy = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        c = x1 * y2 - x2 * y1
        A += c
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    A /= 2.0
    if abs(A) < 1e-9:
        return 0.0, sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    return A, cx / (6 * A), cy / (6 * A)


def haversine_m(lat1, lon1, lat2, lon2, R=6371000.0):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def compass(east, north):
    """16-point compass direction of a vector (bearing clockwise from north)."""
    brg = (math.degrees(math.atan2(east, north)) + 360.0) % 360.0
    return DIRS16[int(((brg + 11.25) % 360.0) // 22.5)]


def load_json(name):
    with open(os.path.join(RAW, name), encoding="utf-8") as f:
        return json.load(f)


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path
