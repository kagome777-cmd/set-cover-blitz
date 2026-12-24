# Set Cover Blitz — Minimum Subsets in Least CPU

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/kagome777-cmd/set-cover-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/kagome777-cmd/set-cover-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-22d3ee)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![Python](https://img.shields.io/badge/python-3.13%20stdlib%20only-blue)](main.py)
[![Exact](https://img.shields.io/badge/optimal-exact-brightgreen)](main.py)

Entry for the make.fun bounty [Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499) — $2.01, free entry, 3 paid places, deadline Dec 28 16:00 UTC.

`main.py` reads a batch of exact Set Cover instances from stdin and writes
the minimum number of subsets needed to cover all elements `{0..U-1}`
(or `-1` if impossible) to stdout, one integer per line. Line 1 is `T`
(1–64); each case starts with `U M` (U≤40, M≤64), then M lines
`k e1 … ek`. Exact optimal counts only; least CPU time wins.

Sample: `2 / 5 4 / 3 0 1 2 / 2 2 3 / 2 3 4 / 3 0 2 4 / 4 3 / 2 0 1 / 2 1 2 / 1 0`
→ `2 / -1`.

## How it is fast

- **Bitmask ints** — U≤40 fits one Python int; every set operation is one
  machine-word op.
- **Reductions first** — dedupe, dominance pruning (a set contained in
  another is dropped), essential-set forcing (an element covered by exactly
  one set must take it), then a split into disconnected components that are
  solved independently and summed.
- **Branch-and-bound** — DFS on the rarest uncovered element (MRV),
  candidates largest-coverage-first with dominated candidates dropped,
  unit propagation inside the search, transposition table.
- **Two lower bounds per node** — `ceil(remaining / max new coverage)`
  (early break, masks sorted by size desc), then a **packing bound**:
  elements pairwise sharing no set each need a distinct covering set,
  rarest-first blocking via a precomputed per-element block-mask.
- **Tight upper bound** — greedy with 2 seeds always, plus 10
  pseudo-random tie-break seeds when the root gap (UB − ceil LB) is ≥ 2.
- **Minimal startup** — only `import sys`; no other imports, no network,
  deterministic output (two runs byte-identical).

## Benchmarks (local, Python 3.12, median of interleaved runs, net of null)

64-case batches, U=40, M=64, T=64:

| batch | net time | per case |
|-------|----------|----------|
| random sets, size 8 | 3.44 s | ~54 ms |
| random sets, size 4 (hardest) | 3.86 s | ~60 ms |
| random sets, size 12 | 0.94 s | ~15 ms |
| planted exact cover + decoys | 0.70 s | ~11 ms |
| random sets, size 3 | 0.67 s | ~10 ms |
| random sizes 2–14 | 0.25 s | ~4 ms |

Correctness: official sample passes; 263 + 413 random small cases
(U≤20, M≤24) vs a brute-force reference: 0 failures, including empty /
duplicate sets, impossible instances, and all-singleton sets.

## Layout

- `main.py` — the entry (Python 3.13 stdlib only, deterministic).
- `LICENSE` — MIT.
- `.makefun/owner.json` — claim file naming the payout wallet.
