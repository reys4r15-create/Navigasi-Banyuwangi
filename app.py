import json
import os

from flask import Flask, jsonify, request

from algorithms import build_graph, route_greedy, route_in_order
from roads import road, save_cache

BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, "data", "nodes.json"), encoding="utf-8") as f:
    NODES = json.load(f)
ADJ = build_graph(NODES)

# Bobot edge dan bentuk garis memakai jalan asli (OSRM), bukan garis lurus
GEOM = {}
for i in ADJ:
    for j in list(ADJ[i]):
        if i < j:
            km, g = road(NODES[i], NODES[j])
            ADJ[i][j] = ADJ[j][i] = km
            GEOM[(i, j)] = g
            GEOM[(j, i)] = g[::-1]
save_cache()


def road_path(p):
    out = []
    for u, v in zip(p, p[1:]):
        out += GEOM[(u, v)] if not out else GEOM[(u, v)][1:]
    return out

app = Flask(__name__, static_folder="static", static_url_path="")


def fmt(legs):
    return {
        "total": round(sum(l[2] for l in legs), 2),
        "urutan": [NODES[legs[0][0]]["name"]] + [NODES[l[1]]["name"] for l in legs],
        "legs": [
            {
                "dari": NODES[a]["name"],
                "ke": NODES[b]["name"],
                "km": round(km, 2),
                "lewat": [NODES[i]["name"] for i in p[1:-1]],
                "path": road_path(p),
            }
            for a, b, km, p in legs
        ],
    }


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/graph")
def graph():
    edges = sorted({(min(i, j), max(i, j)) for i in ADJ for j in ADJ[i]})
    return jsonify(nodes=NODES, edges=[[i, j, round(ADJ[i][j], 1), GEOM[(i, j)]] for i, j in edges])


@app.post("/api/route")
def route():
    data = request.get_json(silent=True) or {}
    start, stops, mode = data.get("start"), data.get("stops", []), data.get("mode", "both")
    valid = (
        isinstance(start, int)
        and 0 <= start < len(NODES)
        and 1 <= len(stops) <= 5
        and all(isinstance(s, int) and 0 <= s < len(NODES) for s in stops)
        and start not in stops
        and len(set(stops)) == len(stops)
    )
    if not valid:
        return jsonify(error="Pilih 1 titik jemput dan 1-5 titik antar yang berbeda."), 400
    res = {}
    if mode in ("order", "both"):
        res["order"] = fmt(route_in_order(ADJ, start, stops))
    if mode in ("greedy", "both"):
        res["greedy"] = fmt(route_greedy(ADJ, start, stops))
    return jsonify(res)


if __name__ == "__main__":
    app.run(debug=True)
