"""Algoritma: Graph (adjacency list), BFS, Dijkstra, rute Sesuai Urutan, rute Greedy."""
import heapq
import math
from collections import deque


def haversine(a, b):
    """Jarak garis lurus (km) antara dua titik lat/lon."""
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def reachable(adj, s):
    """BFS: himpunan node yang bisa dicapai dari s."""
    seen = {s}
    q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return seen


def build_graph(nodes, k=3, factor=1.3):
    """Graph tak berarah: tiap node dihubungkan ke k node terdekat.
    Bobot edge = jarak garis lurus x factor (perkiraan jarak jalan).
    Jika graph belum terhubung, tambahkan edge terpendek antar komponen."""
    n = len(nodes)
    d = lambda i, j: haversine(nodes[i], nodes[j]) * factor
    adj = {i: {} for i in range(n)}
    for i in range(n):
        for j in sorted((j for j in range(n) if j != i), key=lambda j: d(i, j))[:k]:
            adj[i][j] = adj[j][i] = d(i, j)
    while True:
        seen = reachable(adj, 0)
        if len(seen) == n:
            return adj
        _, i, j = min((d(i, j), i, j) for i in seen for j in range(n) if j not in seen)
        adj[i][j] = adj[j][i] = d(i, j)


def dijkstra(adj, src):
    """Jarak terpendek dari src ke semua node (priority queue / min-heap)."""
    dist = {src: 0.0}
    prev = {}
    pq = [(0.0, src)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > dist.get(u, math.inf):
            continue
        for v, w in adj[u].items():
            nd = du + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, prev


def path_to(prev, src, dst):
    p = [dst]
    while p[-1] != src:
        p.append(prev[p[-1]])
    return p[::-1]


def route_in_order(adj, start, stops):
    """Mode 1: kunjungi titik antar sesuai urutan klik pengguna."""
    legs, cur = [], start
    for s in stops:
        dist, prev = dijkstra(adj, cur)
        legs.append((cur, s, dist[s], path_to(prev, cur, s)))
        cur = s
    return legs


def route_greedy(adj, start, stops):
    """Mode 2: dari posisi sekarang, selalu ke titik antar terdekat yang belum dikunjungi."""
    legs, cur, left = [], start, list(stops)
    while left:
        dist, prev = dijkstra(adj, cur)
        nxt = min(left, key=lambda s: dist[s])
        legs.append((cur, nxt, dist[nxt], path_to(prev, cur, nxt)))
        left.remove(nxt)
        cur = nxt
    return legs
