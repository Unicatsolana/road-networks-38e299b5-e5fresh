# RoadNetworks e5fresh — laporan builder (BUILD-SAJA, tidak submit)

Slug `u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5`, paid3,
tutup 2026-12-20T01:00Z. Board server 19 Des 11:40 WIB: leader cpu_us 72.800,
cutoff3 80.700, rank4 81.100, rank200 109.100; entry kita absent 200 teratas.
Build di `~/workspace/makefun-road-e5fresh-build/` (main.py 5.727 byte,
README.md, LICENSE, NOTES.md), ditulis dari nol, entry lama tidak dibuka.
skill.md dibaca; RULES.txt + competition.yaml dibaca dua kali (bagian kunci).

## Scoring verbatim (RULES.txt)

"## How entries are scored: Fastest — make.fun wrote hidden tests from the brief and sealed them for this bounty alone. Each entry runs once per test case: it reads the case from /input/<id>.in and writes its answer to /output/<id>.out within the case's time cap. The dev phase runs the public examples; the final phase runs the hidden tests. An entry must pass every hidden test written from this brief; among those that do, the least CPU time over repeated timed runs, net of the null-entry control (a do-nothing entry timed beside them), wins, in one language, and a later entry passes an earlier entry only if faster at 95% confidence. Every entry is in one language with a repo of at most 1 MiB, to bound lookup tables. Each entrant's latest entry counts, or the one it picked before the deadline."

cpu_us = CPU user+system net null-entry; dev median 3 run 3 contoh publik;
final 14 hidden (30–80 ribu road/test, cap 0,75 dtk/test) trimmed mean.
Banding lokal hanya lawan baseline di mesin sama, tidak ke cpu_us board.

## Tipe + 3 penentu skor terbesar

Fastest Python (3.13 di grader; lokal 3.12, jadi hanya rasio lokal yang sah).
1. Cold import per case (heapq Python ~10ms/case compile ulang fs read-only).
2. Parse input (p1 133.325 int; split+map 22,0ms warm lokal).
3. Adjacency build + Dijkstra relax (dense parallel-road + bobot kecil
   menghukum heap biasa).

## Desain (satu perubahan struktur lawan plain)

Plain = split parse + `heapq` Python + tuple heap. e5fresh mengganti seluruh
jalur panas ke primitif C tanpa import Python:
- Parse bulk `_json.make_scanner` (C): bytes translate spasi/LF→koma, bungkus
  `[...]`, decode, scan. 11,3ms vs split+map 22,0ms di p1 (warm).
- Import hanya `os` (sudah terload) + `_json` (C); `_heapq` (C) lazy hanya
  bila jalur heap dipakai. Tanpa `heapq`/`json`/`re` Python.
- Adjacency list-of-lists tuple `(w, v)` dari slice stride C + zip.
- Dial bucket sirkular bila maxw ≤100 dan n·maxw ≤200.000 (gerbang sampel
  64 titik sebelum scan max penuh; guard n·maxw mencegah scan jarak kosong
  di chain bobot 100).
- Matrix dedupe bila m > 1,5·n² (dense kecil), Dijkstra O(n²) tanpa heap.
- BFS layer bila semua bobot sama >0 dan bukan jalur Dial (gerbang sampel
  4 titik sebelum min/max penuh).
- Heap entri packed int `(d<<13)|node` via `_heapq`; early-break saat semua
  node settled; count/sum via `dist.count`+`sum` C.
- Fast path m=0 dan s=n; tulis output lalu `os._exit(0)`.

## Varian ditolak (angka warm lokal, p1 kecuali disebut)

- split+map parse 22,0ms; eval list 204,9ms; nested-list JSON parse 17,1ms
  (total 37,6 vs flat 34,5ms); parse_int=float 45,2ms.
- Packed adjacency int 25,6ms vs tuple 23,1ms; parallel lists 27,2ms;
  index-loop tanpa slice 29,7ms; array('q') dist 25,0ms.
- Radix heap Python 39,0ms vs heap 23,3ms.
- Dedupe dict dense N=150/M=20k: 6,86ms vs heap 4,15ms (matrix 5,01ms);
  matrix menang N≤100 (N=50: 1,67 vs 3,71ms) → gerbang m>1,5n².
- Dial: menang grid/rand w≤100 (grid w100 21,2 vs heap 22,0ms; rand w100
  20,2 vs 23,2ms), kalah grid w1000 (35,2 vs 23,9ms) → ambang 100+guard.
- Skip self-loop per edge: 25,5 vs 23,4ms (branch lebih mahal dari append).

## Tes kebenaran

- 3 contoh publik persis byte-per-byte: ex1-brief, ex2-edges, p1-practice OK.
- Sintetis 30 map lawan brute-force Bellman-Ford terpisah: single node, tanpa
  road, self-loop, zero-length, parallel, dense dedupe (N=30 M=2000), Dial
  bobot 0–5, uniform 700.000, rantai N=5000 w=1.000.000 (jarak maks
  4.999.000.000 > 2³², sum 12.497.500.000.000), semua node hub, 20 map acak
  multi-regime (wmax 0/3/12/100/1.000.000). Semua cocok.

## Paired-cold (proses fresh per case, rotasi urutan, CPU anak utime+stime)

Baseline plain ditulis sendiri (split parse + heapq Python + tuple heap),
null = program kosong. 21 ronde/case, net = entry − null pasangan ronde sama.
Dua run penuh:

Run 1: ex1 net entry −852µs / baseline 1.067µs; ex2 4.157 / 8.831µs
(rasio 0,471); p1 43.003 / 70.658µs (rasio 0,609). Total net median
entry 46.308µs, baseline 80.556µs, rasio 0,575.
Run 2: ex1 −909 / 1.290µs; ex2 4.584 / 9.712µs (0,472); p1 43.367 / 71.894µs
(0,603). Total entry 47.042µs, baseline 82.896µs, rasio 0,567.
Min pasangan bersih p1: 39.687µs (run 1). Net ex1 negatif = derau di bawah
resolusi startup; tidak diklaim.

## Codex

Satu ronde read-only dicoba sesudah tes lokal: gagal infra —
`codex-code-mode-host` tidak ditemukan, Codex tidak bisa membaca main.py,
tidak ada saran. Keputusan: tolak (tidak ada yang bisa dipakai); desain
berdiri di angka bench sendiri.

## Verdict gerbang (jujur)

LOLOS sebagai probe, BUKAN bukti tembus. Alasan: entry sekarang absent 200
teratas (tidak ada posisi board yang hilang), rasio paired-cold 0,567–0,575
jauh di bawah target 0,755, net lokal 46,3–47,0ms lawan kandidat sebelumnya
63,070ms. Tapi kalibrasi lokal→board kandidat itu >1,66 (63,070ms lokal,
>109.100µs board); menerapkan faktor yang sama ke 46,3–47,0ms memberi
proyeksi ~80.100–81.400µs — mepet cutoff3 80.700, di atas leader 72.800.
Jadi submit ini uji board yang masuk akal, bukan klaim paid. Submit tidak
dilakukan (BUILD-SAJA sesuai tugas).
