"""Minimum spanning tree weight by Kruskal's algorithm.

Reads the single graph file in /input and writes the exact MST total
weight (or -1 when the graph is disconnected) to the matching file
in /output.

Speed notes (CPU time is the score, so the hot path is tuned):
- The edge lines are parsed by the json module's C scanner: turning
  spaces and newlines into commas makes the integers a JSON array,
  which parses noticeably faster than split() + int() per token.
  JSON integers are arbitrary precision, so weights up to 2^62 - 1
  stay exact.
- Each edge is packed into one int, (weight << 32) | (u << 16) | v
  (endpoints are below 50,000 < 2^16). Sorting a list of ints is
  much faster than sorting (weight, u, v) tuples, and the packed
  order is exactly weight order.
- When a sample of the weights spans a tiny range, counting sort
  into buckets beats comparison sort; otherwise edges.sort() runs.
- Union-find is inlined in the Kruskal loop with path halving and
  union by size, plus a fast reject when both endpoints already
  point at the same parent.
"""

import os
from json import loads as json_loads

# Maps the two separators in the input (space, newline) to commas.
_TO_COMMAS = bytes.maketrans(b" \n", b",,")


def solve(data):
    # Header first: trivial cases never parse the edge list.
    nl = data.find(b"\n")
    if nl < 0:
        head = data.split()
        n, m = int(head[0]), int(head[1])
        return 0 if n == 1 else -1
    head = data[:nl].split()
    n, m = int(head[0]), int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    # Parse the m edge lines as one JSON array of 3m integers. The
    # trailing dummy 0 absorbs the final comma; it lands in the u
    # slice as one extra element, which zip() then truncates away.
    body = data[nl + 1:].translate(_TO_COMMAS)
    suffix = b"0]" if data.endswith(b"\n") else b",0]"
    nums = json_loads(b"[" + body + suffix)
    us, vs, ws = nums[0::3], nums[1::3], nums[2::3]
    edges = [w << 32 | u << 16 | v for u, v, w in zip(us, vs, ws)]

    # Order edges by weight: counting sort if the weight range is
    # tiny (checked on a sample first so the common case pays only
    # for the sample), comparison sort otherwise.
    ordered = None
    if m > 4096:
        sample = ws[::max(1, m // 512)]
        if max(sample) - min(sample) < 64:
            lo, hi = min(ws), max(ws)
            if hi - lo < 64:
                buckets = [[] for _ in range(hi - lo + 1)]
                for e in edges:
                    buckets[(e >> 32) - lo].append(e)
                ordered = []
                for bucket in buckets:
                    ordered.extend(bucket)
    if ordered is None:
        edges.sort()
        ordered = edges

    # Kruskal with inline union-find (path halving, union by size).
    parent = list(range(n))
    size = [1] * n
    total = 0
    need = n - 1
    for e in ordered:
        u = (e >> 16) & 65535
        v = e & 65535
        ru = parent[u]
        rv = parent[v]
        if ru == rv:
            # Same parent (or a loop): already one component.
            continue
        if ru != u:
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            parent[u] = ru
        if rv != v:
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            parent[v] = rv
        if ru == rv:
            continue
        if size[ru] > size[rv]:
            ru, rv = rv, ru
        parent[ru] = rv
        size[rv] += size[ru]
        total += e >> 32
        need -= 1
        if need == 0:
            break
    return total if need == 0 else -1


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answer = solve(data)
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
