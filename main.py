import os
import _json

INF = 1 << 62
TABLE = bytes.maketrans(b" \n", b",,")


class _Ctx:
    object_hook = None
    parse_int = int
    parse_float = float
    parse_constant = None
    strict = True
    object_pairs_hook = None
    memo = {}


def solve():
    env = os.environ
    in_dir = env.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = env.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()
    scan = _json.make_scanner(_Ctx())
    a = scan((b"[" + data.translate(TABLE) + b"0]").decode(), 0)[0]

    lines = []
    append_line = lines.append
    i = 1
    heappush = heappop = heapify = None
    for _ in range(a[0]):
        n = a[i]
        m = a[i + 1]
        s = a[i + 2]
        hubs = a[i + 3:i + 3 + s]
        i += 3 + s
        if m == 0:
            append_line(f"{s} 0")
            continue
        if s == n:
            i += 3 * m
            append_line(f"{n} 0")
            continue
        us = a[i:i + 3 * m:3]
        vs = a[i + 1:i + 3 * m:3]
        ws = a[i + 2:i + 3 * m:3]
        i += 3 * m

        # Dense small map: matrix dedupe beats relaxing every parallel road.
        if m > (3 * n * n) // 2:
            mat = [[INF] * n for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                row = mat[u]
                if w < row[v]:
                    row[v] = w
            dist = [INF] * n
            for h in hubs:
                dist[h] = 0
            done = bytearray(n)
            for _ in range(n):
                u = -1
                bd = INF
                for j, d in enumerate(dist):
                    if not done[j] and d < bd:
                        bd = d
                        u = j
                if u < 0:
                    break
                done[u] = 1
                for v, w in enumerate(mat[u]):
                    nd = bd + w
                    if nd < dist[v]:
                        dist[v] = nd
            un = dist.count(INF)
            append_line(f"{n - un} {sum(dist) - un * INF}")
            continue

        adj = [[] for _ in range(n)]
        for u, v, w in zip(us, vs, ws):
            adj[u].append((w, v))

        # Sample gate: only pay full min/max scans when a fast path is plausible.
        step = m // 64 or 1
        sample = ws[::step]
        mx = -1
        if max(sample) <= 100:
            mx = max(ws)
        uniform = -1
        if ws[0] == ws[-1] == ws[m // 2] == ws[m // 3]:
            lo = min(ws)
            if lo == max(ws):
                uniform = lo

        if uniform > 0 and not (0 <= mx <= 100 and n * mx <= 200000):
            # Every road same length: plain BFS layers.
            seen = bytearray(n)
            queue = []
            for h in hubs:
                seen[h] = 1
                queue.append(h)
            cnt = s
            tot = 0
            depth = 0
            head = 0
            layer_end = s
            while head < len(queue):
                if head == layer_end:
                    depth += 1
                    layer_end = len(queue)
                u = queue[head]
                head += 1
                for w, v in adj[u]:
                    if not seen[v]:
                        seen[v] = 1
                        queue.append(v)
                        cnt += 1
                        tot += depth * uniform + uniform
            append_line(f"{cnt} {tot}")
            continue

        dist = [INF] * n
        for h in hubs:
            dist[h] = 0

        if 0 <= mx <= 100 and n * mx <= 200000:
            # Dial bucket queue, circular over max weight + 1.
            c = mx + 1
            buckets = [[] for _ in range(c)]
            for h in hubs:
                buckets[0].append(h)
            rem = s
            d = 0
            idx = 0
            settled = 0
            while rem:
                b = buckets[idx]
                if not b:
                    d += 1
                    idx += 1
                    if idx == c:
                        idx = 0
                    continue
                u = b.pop()
                rem -= 1
                if dist[u] != d:
                    continue
                settled += 1
                if settled == n:
                    break
                for w, v in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        j = idx + w
                        if j >= c:
                            j -= c
                        buckets[j].append(v)
                        rem += 1
        else:
            if heappush is None:
                from _heapq import heappush, heappop, heapify
            heap = list(hubs)
            heapify(heap)
            settled = 0
            while heap:
                x = heappop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue
                settled += 1
                if settled == n:
                    break
                for w, v in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd << 13) | v)

        un = dist.count(INF)
        append_line(f"{n - un} {sum(dist) - un * INF}")

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fd = os.open(out_dir + "/" + out_name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    payload = ("\n".join(lines) + "\n").encode()
    while payload:
        written = os.write(fd, payload)
        payload = payload[written:]
    os.close(fd)
    os._exit(0)


solve()
