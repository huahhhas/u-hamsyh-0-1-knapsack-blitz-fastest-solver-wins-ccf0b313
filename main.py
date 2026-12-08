#!/usr/bin/env python3
"""Exact 0/1 knapsack solver (Python 3.13 stdlib only).

Reads the batch from /input/<id>.in (the only file in /input) and writes
answers to /output/<id>.out. Standard input is closed and standard output
is not read, so all I/O is through those files.

Per case the solver:
  1. keeps only usable items (weight <= W) with value > 0;
  2. if their total weight fits, the answer is their total value;
  3. otherwise it caps each weight class to the most items of that weight
     that could ever fit (top W//w values) -- exact, and it collapses the
     huge-N / tiny-W cases;
  4. then picks the cheapest exact method by estimated cost:
     DP over capacities, DP over values, or meet-in-the-middle (n <= 30).

For local testing only, KNAPSACK_INPUT_DIR / KNAPSACK_OUTPUT_DIR override
/input and /output. The graded path is always /input and /output.
"""

import os
from bisect import bisect_right

_IN_DIR = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
_OUT_DIR = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")


def _dp_cap_loop(items, W):
    """DP over capacities, plain reversed loop. Best for small W."""
    dp = [0] * (W + 1)
    for w, v in items:
        d = dp
        for c in range(W, w - 1, -1):
            nv = d[c - w] + v
            if nv > d[c]:
                d[c] = nv
    return dp[W]


def _dp_cap_zip(items, W):
    """DP over capacities, list-comprehension update.

    The right-hand side is built entirely from the old dp (the slice
    dp[w:] is a copy, and the comprehension reads dp before the
    assignment lands), so this is the exact 0/1 recurrence, evaluated
    with C-level iteration. Best for larger W.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a > b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[W]


def _dp_val(items, W):
    """DP over values: dp[j] = min weight to reach exactly value j."""
    total_v = 0
    for _, v in items:
        total_v += v
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a < b + w else b + w for a, b in zip(dp[v:], dp)]
    d = dp
    for j in range(total_v, -1, -1):
        if d[j] <= W:
            return j
    return 0


def _mitm(items, W):
    """Meet in the middle (n <= 30), Pareto-pruned, bisect on weights."""
    half = len(items) // 2
    right = items[half:]
    rsubs = [(0, 0)]
    for w, v in right:
        rsubs += [(sw + w, sv + v) for sw, sv in rsubs if sw + w <= W]
    rsubs.sort()
    rw = []
    rv = []
    best = -1
    for w, v in rsubs:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    lsubs = [(0, 0)]
    for w, v in items[:half]:
        lsubs += [(sw + w, sv + v) for sw, sv in lsubs if sw + w <= W]
    ans = 0
    br = bisect_right
    for w, v in lsubs:
        i = br(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def _frontier(items, W):
    """Exact fallback: the list of (weight, value) pairs no other beats.

    Only used when no bounded method is feasible, which the bounty
    guarantees never happens; kept so an out-of-guarantee case degrades
    to a correct (if slower) answer instead of a MemoryError.
    """
    pairs = [(0, 0)]
    for w, v in items:
        if w > W or v == 0:
            continue
        new = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
        merged = sorted(pairs + new)
        pruned = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                best = pv
                pruned.append((pw, pv))
        pairs = pruned
    ans = 0
    for _, pv in pairs:
        if pv > ans:
            ans = pv
    return ans


def _cap_by_weight(items, W):
    """Per weight class keep only the top W//w values.

    In any feasible solution at most W//w items of weight w fit, and
    taking the most valuable ones of that weight never hurts, so this
    is exact. Collapses e.g. 20,000 items with W=60 down to ~260.
    """
    byw = {}
    for w, v in items:
        lst = byw.get(w)
        if lst is None:
            byw[w] = [v]
        else:
            lst.append(v)
    out = []
    ap = out.append
    for w, vals in byw.items():
        k = W // w
        if len(vals) > k:
            vals.sort(reverse=True)
            vals = vals[:k]
        for v in vals:
            ap((w, v))
    return out


def solve_case(items, W):
    """items: list of (weight, value) pairs. Returns max total value."""
    # (a) usable items only, value-0 items never change the answer.
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    # (b) everything fits.
    if total_w <= W:
        return total_v
    n = len(usable)
    # (c) weight-class cap: only when it can actually shrink the set.
    if n > 300 and W <= 1000000:
        usable = _cap_by_weight(usable, W)
        n = len(usable)
        total_v = 0
        for _, v in usable:
            total_v += v
    cost_cap = n * W
    cost_val = n * total_v
    if n <= 30:
        # Meet in the middle costs ~2^(n/2) subsets per half plus a
        # sort; use it when that estimate beats both DPs.
        mitm_cost = ((1 << (n // 2)) + (1 << (n - n // 2))) * 8
        if mitm_cost < cost_cap and mitm_cost < cost_val:
            return _mitm(usable, W)
    if cost_cap <= cost_val:
        if cost_cap > 5000000:
            # Out-of-guarantee case: neither DP fits in memory.
            return _frontier(usable, W)
        if W >= 256:
            return _dp_cap_zip(usable, W)
        return _dp_cap_loop(usable, W)
    if cost_val > 5000000:
        return _frontier(usable, W)
    return _dp_val(usable, W)


def main():
    names = sorted(f for f in os.listdir(_IN_DIR) if f.endswith(".in"))
    in_path = os.path.join(_IN_DIR, names[0])
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 0
    T = nums[0]
    p = 1
    answers = []
    ap = answers.append
    for _ in range(T):
        N = nums[p]
        W = nums[p + 1]
        p += 2
        if N:
            flat = nums[p:p + 2 * N]
            p += 2 * N
            items = list(zip(flat[0::2], flat[1::2]))
        else:
            items = []
        ap(solve_case(items, W))
    stem = names[0][:-3]
    os.makedirs(_OUT_DIR, exist_ok=True)
    out_path = os.path.join(_OUT_DIR, stem + ".out")
    with open(out_path, "wb") as f:
        f.write(("\n".join(map(str, answers)) + "\n").encode())


if __name__ == "__main__":
    main()
