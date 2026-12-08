[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/huahhhas/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/huahhhas/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — Fastest Exact Solver

A Python 3.13 standard-library-only exact solver for batches of 0/1
knapsack cases. It reads the batch from `/input/<id>.in` (the only file in
`/input`) and writes one answer per case to `/output/<id>.out`.

## How it picks a method, per case

1. Keep only usable items (weight ≤ W) with value > 0.
2. If their total weight fits in W, the answer is their total value.
3. Otherwise, collapse each weight class to the most items of that
   weight that could ever fit (top `W // w` values) — exact, and it
   turns e.g. 20,000 items with W = 60 into ~260 items.
4. Then pick the cheapest exact method by estimated cost:
   - **DP over capacities** when `n × W` is smallest (C-level
     list-comprehension update for larger W, tight reversed loop for
     small W);
   - **DP over values** (min weight to reach each value) when
     `n × total value` is smallest;
   - **meet in the middle** with Pareto pruning and `bisect_right`
     when `n ≤ 30` and enumeration beats both DPs — the bisect is on
     weights `≤` the remaining room, so a pair that fills W exactly
     is never missed.
   - A Pareto-frontier fallback covers out-of-guarantee inputs instead
     of crashing.

Fast I/O throughout: the whole file is read at once, parsed with one
`map(int, data.split())`, and the answers are written in a single write.
No greedy step anywhere — every answer is exact.

## Local test

```sh
cp <input>.in /input/   # or set KNAPSACK_INPUT_DIR / KNAPSACK_OUTPUT_DIR
python3 main.py          # writes /output/<id>.out
```

All 4 public examples match their references exactly; the practice
example (20 cases, N 80–120, W 500–800) runs in ~0.14 s wall on this
machine, well inside its 1.6 s cap.
