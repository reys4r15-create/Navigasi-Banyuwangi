"""Jarak dan bentuk jalan asli dari OSRM (data OpenStreetMap), disimpan di data/road_cache.json."""
import json
import os
import urllib.request

from algorithms import haversine

CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "road_cache.json")
try:
    with open(CACHE_FILE, encoding="utf-8") as f:
        CACHE = json.load(f)
except (OSError, ValueError):
    CACHE = {}
_dirty = False
_offline = False


def road(a, b):
    """Kembalikan (jarak km, daftar [lat, lon]) mengikuti jalan dari a ke b.
    Jika OSRM tidak bisa dihubungi: garis lurus, jarak haversine x 1,3."""
    global _dirty, _offline
    key = f'{a["lat"]},{a["lon"]};{b["lat"]},{b["lon"]}'
    if key in CACHE:
        return CACHE[key]["km"], CACHE[key]["geom"]
    if not _offline:
        url = (f'https://router.project-osrm.org/route/v1/driving/{a["lon"]},{a["lat"]};{b["lon"]},{b["lat"]}'
               '?overview=full&geometries=geojson')
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sdaa-navigasi-banyuwangi/1.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                rt = json.load(r)["routes"][0]
            km = round(rt["distance"] / 1000, 3)
            geom = [[lat, lon] for lon, lat in rt["geometry"]["coordinates"]]
            CACHE[key] = {"km": km, "geom": geom}
            _dirty = True
            return km, geom
        except Exception as e:
            _offline = True
            print("OSRM tidak tersedia, memakai garis lurus:", e)
    return haversine(a, b) * 1.3, [[a["lat"], a["lon"]], [b["lat"], b["lon"]]]


def save_cache():
    global _dirty
    if _dirty:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(CACHE, f)
        _dirty = False
