[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/oy-builds/mst-blitz-20261211/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/oy-builds/mst-blitz-20261211/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

# Minimum Spanning Tree Blitz solver

Exact minimum spanning tree weight for one undirected weighted graph,
written for the make.fun "Minimum Spanning Tree Blitz: Fastest Solver
Wins" bounty.

`main.py` (Python 3.13, standard library only) reads the single graph
file in `/input`, computes the MST total weight with Kruskal's
algorithm, and writes the answer — the exact total, or `-1` when the
graph is disconnected — to the matching file in `/output`. Weights up
to 2^62 - 1 and totals past 2^63 are handled with exact integer
arithmetic throughout; loops and parallel edges are accepted.

## Approach

Kruskal's algorithm, tuned for CPU time:

- Edge lines are parsed with the `json` module's C scanner (spaces
  and newlines become commas, so the integers form a JSON array) —
  faster than `split()` plus `int()` per token, and still exact for
  62-bit weights.
- Each edge is packed into a single int, `(weight << 32) | (u << 16)
  | v`, so ordering edges by weight is one fast int sort.
- If a sample shows the weights span a tiny range (for example only
  1, 2 and 3), counting sort into buckets replaces comparison sort.
- Union-find is inlined in the Kruskal loop with path halving, union
  by size, an early exit once the tree is complete, and a fast
  reject for edges whose endpoints already share a parent.

Verified against all seven public examples (including the 17,600
vertex practice case) and fuzzed against a reference Kruskal on
thousands of small random graphs with loops, parallel edges, zero
weights and weights near 2^62.
