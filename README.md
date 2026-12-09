# Navigasi Multi Tujuan - Banyuwangi

Proyek 2 Struktur Data dan Analisa Algoritma (EC234303). Satu kurir, satu titik jemput, beberapa titik antar.
Aplikasi menghitung rute dengan dua cara lalu membandingkannya.

## Fitur
- Pilih 1 titik jemput dan 1-5 titik antar langsung di peta (OpenStreetMap + Leaflet).
- **Sesuai Urutan**: titik antar dikunjungi sesuai urutan klik.
- **Otomatis (Greedy)**: dari posisi sekarang, selalu ke titik antar terdekat yang belum dikunjungi.
- **Bandingkan**: menampilkan kedua rute sekaligus beserta selisih jaraknya.
- Animasi: kurir berjalan menyusuri rute di peta; mode Bandingkan menjadi balapan dua kurir.
- Output: garis rute di peta, urutan kunjungan, jarak tiap ruas, dan jarak total.

## Struktur Data dan Algoritma
| Bagian | Implementasi |
|---|---|
| Graph | Adjacency list (`dict` of `dict`), tak berarah, berbobot (km). Tiap node terhubung ke 3 node terdekat; jika ada bagian terpisah, ditambahkan edge terpendek agar graph terhubung. |
| BFS | `reachable()` memeriksa apakah seluruh graph terhubung. |
| Dijkstra | `dijkstra()` dengan min-heap (`heapq`), menghasilkan jarak terpendek dan jalurnya. |
| Greedy | `route_greedy()`: tiap langkah memilih titik antar dengan jarak Dijkstra terkecil. |
| Sesuai Urutan | `route_in_order()`: jumlah jarak Dijkstra antar titik berurutan. |

Bobot edge = jarak jalan sebenarnya dari OSRM (data OpenStreetMap), disimpan di `data/road_cache.json`. Jika OSRM tidak tersedia dipakai garis lurus (haversine) x 1,3.
Greedy belum tentu menghasilkan rute total terpendek, karena hanya melihat titik terdekat pada setiap langkah.

## Cara menjalankan
```
pip install -r requirements.txt
python app.py
```
Buka http://127.0.0.1:5000

## Struktur
- `app.py` : server Flask dan API (`/api/graph`, `/api/route`)
- `roads.py` : mengambil jarak dan bentuk jalan dari OSRM
- `algorithms.py` : graph, BFS, Dijkstra, Sesuai Urutan, Greedy
- `data/nodes.json` : daftar landmark (nama, lat, lon)
- `static/index.html` : antarmuka peta

## Demo

![Tampilan aplikasi navigasi multi tujuan Banyuwangi](screenshot.png)

[Tonton video demo](https://github.com/reys4r15-create/Navigasi-Banyuwangi/raw/main/demo.mp4)
