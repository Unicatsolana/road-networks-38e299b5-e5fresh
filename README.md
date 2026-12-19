# Road Networks — fastest Python shortest paths

`main.py` reads the single case file from `MAKEFUN_INPUT_DIR` (fallback
`/input`) and writes one line per map — reachable node count and sum of
shortest distances from the hubs — to the matching `.out` file in
`MAKEFUN_OUTPUT_DIR` (fallback `/output`).

Design: `_json` C-scanner bulk parse, tuple adjacency, Dial bucket queue for
small weights, matrix dedupe for dense small maps, BFS for uniform weights,
packed-integer `_heapq` Dijkstra otherwise, `os._exit` after writing.
